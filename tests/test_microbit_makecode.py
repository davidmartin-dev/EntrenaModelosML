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


def test_opcion_de_la_palabra(app, admin, docente, instalado):  # noqa: F811
    base = instalado
    _importar(docente, base, _csv())
    m = _entrenar(app, docente, base, "numeros_microbit", {"modelo": "arbol", "validacion": "0"})
    assert _subir(admin, _zip("microbit_makecode")).status_code == 201
    url = f"{base}/modelos/{m['id']}/descargar/microbit"
    sin, con = (_fuentes(docente.get(url, params={"idioma": "en", "opciones": x}).content)
                for x in ("{}", '{"palabra": "musica"}'))
    assert not any("palabra" in x for x in sin) and "palabraML" not in sin["main.ts"]
    config = json.loads(con["pxt.json"])
    assert config["files"][-1] == "main.ts" and config["disablesVariants"] == ["mbdal"]
    assert {x for x in con if "palabra" in x} == {x.name for x in (CARPETA / "recursos/palabra").iterdir()}
    assert "{{" not in con["palabra.ts"] and "minimum confidence $seguridad" in con["palabra.ts"]
    assert "palabraML.alOir(70," in con["main.ts"] and con["main.ts"].startswith(sin["main.ts"])
    assert [x.get("type") for x in ET.fromstring(con["main.blocks"])].count("emml_al_oir") == 1


def _escucha(d: dict, x: np.ndarray) -> list[float]:
    """Las mismas cuentas que recursos/palabra/palabra.cpp, con numpy: una respuesta cada 4 tramas."""
    n, h, nb, nt, nc = (int(d[k]) for k in ("N", "H", "B", "T", "C"))
    filtro, i = np.zeros((nb, n // 2)), 0
    for b, (desde, hasta) in enumerate(zip(d["FILTRO_DESDE"].astype(int), d["FILTRO_HASTA"].astype(int))):
        filtro[b, desde:hasta] = d["FILTRO"][i:i + hasta - desde]
        i += hasta - desde
    ventana = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)
    tramas = np.array([x[j:j + n] for j in range(0, len(x) - n + 1, h)], float)
    potencia = np.abs(np.fft.rfft((tramas - tramas.mean(1, keepdims=True)) * ventana)[:, :n // 2]) ** 2
    bandas = np.log(potencia @ filtro.T + 1e-3)
    p0, pd = d["PESO0"].reshape(nc, 5, nb), d["PESOD"].reshape(3, nc, 7)
    pp, m = d["PESOP"].reshape(3, nc, nc), nt // 2
    salida = []
    for fin in range(4, len(bandas) + 1, 4):
        if fin < nt:
            continue
        v = np.maximum(bandas[fin - nt:fin], bandas[fin - nt:fin].max() - d["SUELO"])
        v = np.pad((v - v.mean(0)) / 2, ((2, 2), (0, 0)))
        a = np.array([[(p0[c] * v[2 * s:2 * s + 5]).sum() for s in range(m)] for c in range(nc)]) + d["SESGO0"][:, None]
        a = np.maximum(a, 0)
        for k in range(3):
            r = np.pad(a, ((0, 0), (3, 3)))
            b = np.stack([(pd[k] * r[:, t:t + 7]).sum(1) for t in range(m)], 1) + d["SESGOD"].reshape(3, nc)[k][:, None]
            a = a + np.maximum(pp[k] @ b + d["SESGOP"].reshape(3, nc)[k][:, None], 0)
        salida.append(1 / (1 + np.exp(-(d["PESOF"] @ np.concatenate([a.mean(1), a.max(1)]) + d["SESGOF"]))))
    return salida


@pytest.mark.skipif(shutil.which("g++") is None, reason="hace falta g++")
def test_las_cuentas_de_la_palabra_en_cpp(tmp_path):
    carpeta = CARPETA / "recursos/palabra"
    datos = (carpeta / "palabradatos.h").read_text(encoding="utf-8")
    numeros = {k: float(v.rstrip("f")) for k, v in re.findall(r"#define PAL_(\w+) (\S+)", datos)}
    numeros["SESGOF"] = float(re.search(r"SESGOF = (\S+)f;", datos)[1])
    for k, v in re.findall(r"(\w+)\[\d+\] = \{(.*?)\};", datos, re.S):
        numeros[k] = np.array([float(x.strip().rstrip("f")) for x in v.split(",") if x.strip()])
    (tmp_path / "prueba.cpp").write_text("""
#include "palabra.h"
#include "palabradatos.h"
#include <cstdio>
namespace palabraML { void ceder() {} }
int main() {
    static int16_t anillo[PAL_ANILLO];
    unsigned escritas = 0, leidas = 0;
    int tramas = 0, v;
    while (scanf("%d", &v) == 1) {
        anillo[escritas++ & (PAL_ANILLO - 1)] = v;
        if (escritas - leidas < PAL_N) continue;
        palabraML::trama(anillo, leidas);
        leidas += PAL_H;
        if (++tramas % 4 == 0 && palabraML::lista()) printf("%.7f\\n", palabraML::evaluar());
    }
}""", encoding="utf-8")
    subprocess.run(["g++", "-O1", f"-I{carpeta}", str(tmp_path / "prueba.cpp"), str(carpeta / "palabra.cpp"),
                    "-o", str(tmp_path / "prueba")], check=True, timeout=60)
    # Un sonido parecido a la voz: armónicos que suben y bajan, sílabas y ruido.
    t = np.arange(33000) / 11111
    fase = 2 * np.pi * np.cumsum(140 + 30 * np.sin(2 * np.pi * 1.7 * t)) / 11111
    x = sum(np.sin(k * fase) * np.exp(-((k * 140 - 900 - 700 * np.sin(5 * t)) / 600) ** 2) for k in range(1, 30))
    x = (900 * x * (np.sin(2 * np.pi * 3 * t) > -0.3) + np.random.default_rng(0).normal(0, 40, len(t))).astype(int)
    r = subprocess.run([str(tmp_path / "prueba")], input=" ".join(map(str, x)), capture_output=True, text=True, timeout=30, check=True)
    cpp, esperado = np.array(r.stdout.split(), float), np.array(_escucha(numeros, x))
    assert len(cpp) == len(esperado) > 15 and esperado.std() > 0
    assert np.allclose(cpp, esperado, atol=1e-3)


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
