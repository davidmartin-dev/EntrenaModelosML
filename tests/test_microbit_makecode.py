"""«micro:bit V2 (MakeCode)» (2.1, experimental): el proyecto .mkcd lleva la misma medida y el mismo modelo."""

import json
import lzma
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from test_administracion import _subir
from test_experimentales import RAIZ, _zip
from test_microbit_algoritmo import SENSORES, _csv, _importar, instalado  # noqa: F401
from test_pruebas import _entrenar

from entrenamodelosml import exportadores, microbit

CLASES = ("Quieto", 'Sí, "agitar" 100%', "猫")
CARPETA = RAIZ / "microbit_makecode"


def _fuentes(contenido: bytes) -> dict:
    datos = json.loads(lzma.decompress(contenido, format=lzma.FORMAT_ALONE))
    assert datos["meta"]["cloudId"] == "pxt/microbit"
    return json.loads(datos["source"])


def _destinos(cliente, base, m):
    return {d["destino"]: d for d in cliente.get(f"{base}/modelos/{m['id']}/descargas").json()["destinos"]}


@pytest.mark.parametrize("tipo", ["arbol", "bosque"])
def test_descargar_el_proyecto(app, admin, docente, instalado, tipo):  # noqa: F811
    base = instalado
    _importar(docente, base, _csv(clases=("Quieto", "Agitar", "Girar")))
    for c, nombre in zip(docente.get(f"{base}/clases").json()["clases"], CLASES):
        assert docente.patch(f"{base}/clases/{c['id']}", json={"nombre": nombre}).status_code == 200
    m = _entrenar(app, docente, base, "numeros_microbit", {"modelo": tipo, "validacion": "20"})
    assert "microbit" not in _destinos(docente, base, m)
    r = _subir(admin, _zip("microbit_makecode"))
    assert r.status_code == 201, r.text
    d = _destinos(docente, base, m)["microbit"]
    assert d["experimental"] and d["extension"] == "mkcd" and d["tiene_instrucciones"]
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/microbit?idioma=en")
    assert r.status_code == 200 and 'filename="microbit-gestos.mkcd"' in r.headers["content-disposition"]
    f = _fuentes(r.content)
    config = json.loads(f["pxt.json"])
    assert config["files"] == [x for x in f if x != "pxt.json"] and config["files"][-1] == "main.ts"
    assert f["medida.ts"] == microbit.codigo_medida(SENSORES)
    assert not any("{{" in x for x in f.values())
    # Las clases, en el idioma pedido y con textos que no rompen el comentario de MakeCode.
    assert re.findall(r'^    //% block="([^"]*)"\n    (\w+)', f["bloques.ts"], re.M) == [
        ("Quieto", "Quieto"), ("Sí, 'agitar' 100", "SiAgitar100"), ("猫", "Clase3"), ("I don't know", "NoLoSe")]
    # Los bloques y el JavaScript son el mismo programa.
    en_bloques = [x.text for x in ET.fromstring(f["main.blocks"]).iter() if x.get("name") == "clase"]
    assert en_bloques == re.findall(r"alEmpezar\((ClaseML\.\w+)", f["main.ts"]) and len(en_bloques) == 4
    if shutil.which("node") is None:
        return
    filas = [e["texto"] for c in docente.get(f"{base}/clases").json()["clases"]
             for e in docente.get(f"{base}/clases/{c['id']}/ejemplos").json()][::4]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(filas)}).json()
    servidor = np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])
    js = re.sub(r": (number|string)(\[\])?", "", f["modelo.ts"]).replace("export function", "function")
    js = js.replace("namespace modeloML {", "const votos = (() => {").rstrip()[:-1] + "return votos })()\n"
    js += f"console.log(JSON.stringify({json.dumps([[int(v) for v in x.split(',')] for x in filas])}.map(votos)))"
    votos = np.array(json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30, check=True).stdout))
    assert np.allclose(votos / votos.sum(1, keepdims=True), servidor, atol=1e-6)


def test_rechaza_modelos_de_otros_algoritmos(app, docente, instalado, tmp_path):  # noqa: F811
    from test_exportadores import _descargar, _portable

    from entrenamodelosml.exportadores.api import ErrorExportacion, Exportacion

    base = instalado
    _importar(docente, base, _csv())
    m = _entrenar(app, docente, base, "numeros_bosque", {"validacion": "0"})
    assert "microbit" not in _destinos(docente, base, m)
    _descargar(docente, base, m["id"], "python")
    modelo = _portable(app, base, m["id"])
    man = exportadores.leer_manifiesto(CARPETA)
    exp = exportadores.cargar(CARPETA, man)

    def exportar():
        return exp.exportar(Exportacion(modelo=modelo, carpeta_modelo=tmp_path, destino="microbit", nombre="x", opciones={},
                                        idioma="es", t=exportadores.traductor(man, "es"), salida=tmp_path))
    with pytest.raises(ErrorExportacion, match="números enteros"):
        exportar()
    modelo["rasgos"]["columnas"][0] = "otra"
    with pytest.raises(ErrorExportacion, match="Registrar con micro:bit"):
        exportar()


def test_nombres_de_clase_distintos_en_el_programa():
    ids = exportadores.cargar(CARPETA, exportadores.leer_manifiesto(CARPETA)).exportar.__globals__["identificadores"]
    assert ids(["boca abajo", "Boca-abajo", "3 palmas", "_", "No lo se"]) == \
        ["BocaAbajo", "BocaAbajo_2", "Clase3Palmas", "Clase4", "NoLoSe_5"]


def test_textos_de_los_bloques_en_todos_los_idiomas():
    """MakeCode interpreta estos caracteres dentro de //% block="...": romperían los bloques."""
    for f in (CARPETA / "locales").glob("*.json"):
        for clave, texto in json.loads(f.read_text(encoding="utf-8")).items():
            if clave.startswith("bloque.") or clave in ("categoria", "no_lo_se"):
                assert not re.search(r'["\\|%$*`\[\]]', texto), (f.stem, clave)
            if clave.startswith("ayuda.") or clave == "enum":
                assert "*/" not in texto, (f.stem, clave)


@pytest.mark.parametrize("carpeta", ["docs/actividades/microbit", "docs/en/activities/microbit"])
def test_las_actividades_usan_sus_clases_y_bloques_que_existen(carpeta):
    exportador = exportadores.cargar(CARPETA, exportadores.leer_manifiesto(CARPETA))
    ids = exportador.exportar.__globals__["identificadores"]
    bloques = set(re.findall(r"export function (\w+)", exportador.recurso("bloques.ts").read_text(encoding="utf-8")))
    fichas = sorted((RAIZ.parent / carpeta).glob("[1-5]-*.md"))
    assert len(fichas) == 5
    for f in fichas:
        md = f.read_text(encoding="utf-8")
        tabla = md.split("\n## ")[1]
        clases = set(ids(microbit.etiquetas(re.findall(r"^\| \*\*(.+?)\*\* \|", tabla, re.M))))
        programas = "".join(re.findall(r"```javascript.*?```", md, re.S))
        assert clases == set(re.findall(r"ClaseML\.(\w+)", programas)) - {"NoLoSe"}, f.name
        assert set(re.findall(r"miModelo\.(\w+)", programas)) <= bloques, f.name
