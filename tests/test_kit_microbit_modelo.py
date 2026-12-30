"""Módulos del kit de micro:bit (2.1, experimental): «Árbol para el kit de micro:bit» y el proyecto con el modelo."""

import io
import itertools
import json
import lzma
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import pytest
from test_administracion import _subir
from test_experimentales import RAIZ, _zip
from test_kit_microbit import AQUI, CON_TIPOS, IDS, NODE
from test_pruebas import _entrenar, _proyecto

from entrenamodelosml import cola, exportadores, microbit
from entrenamodelosml.exportadores.api import ErrorExportacion, Exportacion
from entrenamodelosml.kits import microbit as kit
from entrenamodelosml.modulos import cargar_algoritmo, leer_manifiesto
from entrenamodelosml.modulos.api import ErrorModulo
from entrenamodelosml.modulos.comun import numeros, portable

CARPETA = RAIZ / "kit_microbit"
RECETA = "luz,tierra,reed"
COLUMNAS = kit.columnas(*kit.leer_receta(RECETA))
CLASES = ("Seca", 'Añil "a" 100%', "3")


def _csv(por_clase=24):
    azar = np.random.default_rng(3)
    s = [",".join(["clase", *COLUMNAS])]
    for c in range(3):
        for _ in range(por_clase):
            tierra = int(np.clip(azar.normal([200, 500, 800][c], 60), 0, 1023))
            s.append(f"c{c},90,{tierra},{azar.integers(0, 9)},{azar.integers(0, 2) * 100},0")
    return "\n".join(s)


@pytest.fixture
def base(app, admin, docente):
    for m in ("numeros_kit_microbit", "kit_microbit"):
        r = _subir(admin, _zip(m))
        assert r.status_code == 201, r.text
    assert cola.procesar_pendientes(app.state.config) == 1
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "numeros_kit_microbit")
    assert m["experimental"] and m["habilitado"] and m["prueba"] == "correcto", m["prueba_mensaje"]
    return f"/api/proyectos/{_proyecto(docente, 'numeros', 'Mi maceta')['id']}"


def _importar(docente, base, texto):
    r = docente.post(f"{base}/importar", files={"archivo": ("m.csv", texto.encode(), "text/csv")})
    assert r.status_code == 201, r.text


def _fuentes(z: zipfile.ZipFile) -> dict:
    mkcd = next(x for x in z.namelist() if x.endswith(".mkcd"))
    return json.loads(json.loads(lzma.decompress(z.read(mkcd)))["source"])


def _ejecutar(carpeta, fuentes, guion):
    if not CON_TIPOS:
        pytest.skip("hace falta Node 22.13 o posterior")
    (carpeta / "p.json").write_text(json.dumps(fuentes), encoding="utf-8")
    (carpeta / "g.json").write_text(json.dumps(guion), encoding="utf-8")
    r = subprocess.run([NODE, "--no-warnings", str(AQUI / "placa_microbit/placa.mjs"), *(str(carpeta / x) for x in ("p.json", "flash.json", "g.json"))],
                       capture_output=True, text=True, encoding="utf-8", timeout=30, env=os.environ)
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-800:] + r.stderr[-800:]
    return r.stdout.splitlines()


@pytest.mark.parametrize("tipo", ["arbol", "bosque"])
def test_la_placa_decide_como_el_servidor(app, docente, base, tipo, tmp_path):
    _importar(docente, base, _csv())
    for c, nombre in zip(docente.get(f"{base}/clases").json()["clases"], CLASES):
        assert docente.patch(f"{base}/clases/{c['id']}", json={"nombre": nombre}).status_code == 200
    m = _entrenar(app, docente, base, "numeros_kit_microbit", {"modelo": tipo})
    d = {x["destino"]: x for x in docente.get(f"{base}/modelos/{m['id']}/descargas").json()["destinos"]}
    assert "microbit" not in d
    d = d["kit_microbit"]
    assert d["experimental"] and d["extension"] == "zip" and d["tiene_instrucciones"]
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/kit_microbit?idioma=en")
    assert r.status_code == 200 and 'filename="microbit-kit-mi_maceta.zip"' in r.headers["content-disposition"], r.text
    z = zipfile.ZipFile(io.BytesIO(r.content))
    assert set(z.namelist()) == {"kit_mi_maceta.mkcd", "lector.html", "conexiones.html"}
    f = _fuentes(z)
    assert not any("{{" in x or "//#" in x for x in f.values()) and "{{" not in z.read("conexiones.html").decode()
    # El mismo código de medida que al registrar.
    registro = kit.proyecto(*kit.leer_receta(RECETA), list(CLASES), "x", lambda c: c)
    assert f["medida.ts"] == registro["medida.ts"] and f["kit.ts"] == registro["kit.ts"]
    config = json.loads(f["pxt.json"])
    assert config["files"] == [x for x in f if x != "pxt.json"] and config["files"][-1] == "main.ts"
    # Los bloques y el JavaScript son el mismo programa.
    en_bloques = [x.text for x in ET.fromstring(f["main.blocks"]).iter() if x.get("name") in ("clase", "luz")]
    assert en_bloques == re.findall(r"\(((?:ClaseML|LuzML)\.\w+)", f["main.ts"]) and len(en_bloques) == 8

    azar = np.random.default_rng(5)
    guion = [[1000 * i + 500, "analogico", ["P0", int(azar.integers(0, 1024))]] for i in range(1, 50)]
    guion += [[20100, "digital", ["P16", 1]], [30200, "orden", "?"], [50000, "fin", 0]]
    lineas = _ejecutar(tmp_path, f, sorted(guion, key=lambda x: x[0]))
    mensajes = [x.split("|") for x in lineas if x.startswith("EMML|")]
    etiquetas = microbit.etiquetas(CLASES)
    assert [x[2] for x in mensajes if x[1] == "K"] == [",".join(etiquetas)] * 2
    assert {x[2] for x in mensajes if x[1] == "COL"} == {",".join(["clase", *COLUMNAS])}
    bloques = [x for x in mensajes if x[1].isdigit()]
    p = np.array([[float(v) for v in x[2].split(",")] for x in mensajes if x[1] == "P"])
    assert [x[2] for x in bloques] == ["0", "1", "FIN"] * len(p) and len({x[1] for x in bloques}) == len(p) > 35
    filas = [x[3].split(",", 1) for x in bloques[1::3]]
    servidor = np.array([x["predicciones"][0]["probabilidades"] for i in range(0, len(filas), 20) for x in docente.post(
        f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(x for _, x in filas[i:i + 20])}).json()["resultados"]])
    assert np.abs(p - servidor).max() < 2e-4
    assert [c for c, _ in filas] == [etiquetas[i] for i in servidor.argmax(1)] and len({c for c, _ in filas}) == 3
    # Con pocos votos, «no lo sé». La pantalla y el semáforo cambian solo con la clase.
    esperadas = [i if int(v * 100 + 1e-6) >= 60 else -1 for i, v in zip(servidor.argmax(1), servidor.max(1))]
    estados = [dict(y.split("=") for y in x[2].split(";")) for x in mensajes if x[1] == "H"]
    assert [int(e["clase"]) for e in estados] == esperadas and {e["placa"] + e["modelo"] for e in estados} == {"mb1"}
    cambios = [b for a, b in zip([None, *esperadas], esperadas) if a != b]
    assert [x[9:] for x in lineas if x.startswith("PANTALLA")] == [str(c + 1) if c >= 0 else "?" for c in cambios]
    pines = kit.salidas(["tierra", "reed"])["semaforo"]
    luces = [x for x in lineas if x.startswith("PIN")]
    assert luces == [f"PIN {pin} {int(i == c)}" for c in cambios for i, pin in enumerate(pines)]


# --- Salidas ------------------------------------------------------------------------------------

def test_las_salidas_no_pisan_a_los_sensores():
    vistas = set()
    for n in range(4):
        for elegidos in itertools.combinations(IDS, n):
            try:
                ocupados = {p for x in kit.pines(list(elegidos)).values() for p in x}
            except kit.ErrorReceta:
                continue
            salidas = kit.salidas(list(elegidos))
            pines = [p for x in salidas.values() for p in x]
            assert len(pines) == len(set(pines)) and not ocupados & set(pines)
            assert set(pines) <= {*kit.ANALOGICOS, *kit.DIGITALES} and all(len(salidas[x]) == len(kit.CABLES_SALIDAS[x]) for x in salidas)
            vistas.add(tuple(salidas))
    assert ("semaforo", "zumbador", "tira") in vistas and ("semaforo", "zumbador") in vistas
    # Sin sensores del kit, los mismos pines que en su manual.
    assert kit.salidas([]) == {"semaforo": ("P14", "P15", "P16"), "zumbador": ("P0",), "tira": ("P13",)}
    assert kit.salidas(["joystick", "tierra", "reed", "barrera", "tactil", "hall", "final"]) == {}


def _modelo(receta, arboles=10, profundidad=4, clases=("Uno", "Dos", "Tres")):
    """Un modelo del kit entrenado con números al azar, todos posibles en la placa."""
    modulo = cargar_algoritmo(RAIZ / "numeros_kit_microbit", leer_manifiesto(RAIZ / "numeros_kit_microbit"))
    columnas = kit.columnas(*kit.leer_receta(receta))
    azar = np.random.default_rng(1)
    X = np.stack([azar.integers(kit.rango(c)[0], kit.rango(c)[1] + 1, 400) for c in columnas], 1)
    y = np.where(azar.random(400) < 0.2, azar.integers(0, 3, 400), np.argsort(np.argsort(X[:, 0])) * 3 // 400)
    media, escala = modulo.escalado(X)
    Xn = numeros.normalizar(X.astype(float), media, escala)
    c = modulo.crear({"modelo": "bosque" if arboles > 1 else "arbol", "profundidad": profundidad, "arboles": arboles}, 3)
    c.fit(Xn, y)
    antes = c.apply(Xn)
    modulo.ajustar(c)
    assert (c.apply(Xn) == antes).all()
    info = {"clases": list(clases), "clases_vistas": list(map(int, c.classes_)), "media": media, "escala": escala}
    return modulo, c, info, portable.modelo("numeros", "x", list(clases), numeros.rasgos_vector(columnas, media, escala), modulo.cabeza(info, c))


def _exportar(m, carpeta, idioma="es", nombre="Prueba"):
    man = exportadores.leer_manifiesto(CARPETA)
    carpeta.mkdir(exist_ok=True)
    return zipfile.ZipFile(exportadores.cargar(CARPETA, man).exportar(
        Exportacion(m, carpeta, "kit_microbit", nombre, {}, idioma, exportadores.traductor(man, idioma), carpeta)))


def test_probar_las_salidas(tmp_path):
    f = _fuentes(_exportar(_modelo("ldr")[3], tmp_path))
    lineas = _ejecutar(tmp_path, f, [[2500, "boton", "A"], [15000, "fin", 0]])
    assert "SONIDO P1" in lineas and lineas.count("PITIDO") == 2     # P0 es de un sensor: el sonido sale por P1
    assert [x for x in lineas if x.startswith("TIRA")] == ["TIRA P13 90 0,40,0 30", "TIRA P13 90 40,0,0 30", "TIRA P13 90 0,0,40 30", "TIRA P13 90 0,0,0 0"]
    i2c = [x for x in lineas if x.startswith("I2C")]
    assert i2c[:4] == ["I2C 64 0,16", "I2C 64 254,121", "I2C 64 0,32", "I2C 64 0,160"]
    # S8 es el canal 8 del circuito: 0,6 ms, 1,5 ms y 2,4 ms.
    assert i2c[4:] == [f"I2C 64 38,0,0,{v & 255},{v >> 8}" for v in (122, 307, 491, 307)]


def test_sin_pines_libres_no_hay_bloques_de_esas_salidas(tmp_path):
    z = _exportar(_modelo("joystick,tierra,reed,barrera,tactil,hall,final")[3], tmp_path)
    f = _fuentes(z)
    assert "semaforo" not in f["main.ts"] + f["main.blocks"] + f["salidas.ts"] and "sendWS2812" not in f["salidas.ts"]
    assert "setAudioPinEnabled(false)" in f["salidas.ts"] and "moverServo" in f["salidas.ts"]
    assert "S8" in z.read("conexiones.html").decode()
    assert any(x.startswith("EMML|P|") for x in _ejecutar(tmp_path, f, [[4000, "fin", 0]]))


def test_los_limites_y_los_empates_salen_igual(tmp_path):
    """Filas justo en cada límite, y un bosque de pocos árboles para que haya empates."""
    if shutil.which("node") is None:
        pytest.skip("hace falta Node")
    modulo, c, info, m = _modelo("tierra,eco,reed", 2, 8)
    azar, columnas, filas = np.random.default_rng(2), m["rasgos"]["columnas"], []
    for t in (e.tree_ for e in c.estimators_):
        for i in np.flatnonzero(t.children_left >= 0):
            for extra in (0, 1):
                f = [int(azar.integers(kit.rango(x)[0], kit.rango(x)[1] + 1)) for x in columnas]
                f[t.feature[i]] = int(t.threshold[i]) + extra
                filas.append(f)
    p = modulo.probabilidades(info, c, np.array(filas))
    orden = np.sort(p, axis=1)
    assert (orden[:, -1] == orden[:, -2]).sum() > 3
    js = re.sub(r": (number|string)(\[\])?", "", _fuentes(_exportar(m, tmp_path))["modelo.ts"]).replace("export function", "function")
    js = js.replace("namespace modeloML {", "const votos = (() => {").rstrip()[:-1] + "return votos })()\n"
    js += f"console.log(JSON.stringify({json.dumps(filas)}.map(votos)))"
    votos = np.array(json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30, check=True).stdout))
    assert votos.argmax(1).tolist() == p.argmax(1).tolist() and np.allclose(votos / votos.sum(1, keepdims=True), p)


def test_rechaza_otros_modelos_y_lo_que_no_cabe(tmp_path):
    with pytest.raises(ErrorModulo, match="no cabe"):
        _modelo("tierra,eco", 200, 8)
    m = _modelo("ldr", 2)[3]
    m["rasgos"]["columnas"] = ["x", "ldr_var"]
    with pytest.raises(ErrorExportacion, match="no son las que mide"):
        _exportar(m, tmp_path)
    m["rasgos"]["columnas"] = ["ldr_media", "ldr_var"]
    m["rasgos"]["escala"] = portable.tabla(np.full(2, 0.5, np.float32))
    with pytest.raises(ErrorExportacion, match="números enteros"):
        _exportar(m, tmp_path)


def test_textos_de_los_bloques_en_todos_los_idiomas(tmp_path):
    """MakeCode interpreta estos caracteres dentro de //% block="...": romperían los bloques."""
    idiomas = sorted((CARPETA / "locales").glob("*.json"))
    assert len(idiomas) == 9
    m = _modelo("ldr", 1)[3]
    for f in idiomas:
        for clave, texto in json.loads(f.read_text(encoding="utf-8")).items():
            if clave.startswith(("bloque.", "luz.", "color.")) or clave in ("categoria", "categoria_salidas", "no_lo_se"):
                assert not re.search(r'["\\|%$*`\[\]]', texto), (f.stem, clave)
            if clave.startswith(("ayuda.", "enum")):
                assert "*/" not in texto, (f.stem, clave)
        z = _exportar(m, tmp_path / f.stem, f.stem)
        assert f'lang="{f.stem}"' in z.read("conexiones.html").decode() and "kits." not in z.read("conexiones.html").decode()
        # En cada bloque está el hueco de cada uno de sus datos.
        for bloque, datos in re.findall(r'block="([^"]+)" blockId=\w+[^\n]*\n(?:    //%[^\n]*\n)*    export function \w+\(([^)]*)\)', _fuentes(z)["salidas.ts"] + _fuentes(z)["bloques.ts"]):
            for dato in re.findall(r"(\w+): ", datos):
                assert dato in ("hacer", "duracion") or f"${dato}" in bloque, (f.stem, bloque)


# --- El algoritmo ----------------------------------------------------------------------------

def _fallo(app, docente, base):
    t = docente.post(f"{base}/entrenar", json={"modulo_id": "numeros_kit_microbit", "parametros": {}}).json()
    cola.procesar_pendientes(app.state.config)
    t = docente.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "fallido"
    return t["mensaje"]


def test_entrena_y_avisa(app, docente, base):
    _importar(docente, base, "\n".join(_csv().split("\n")[:-18]))
    m = _entrenar(app, docente, base, "numeros_kit_microbit", {"modelo": "arbol", "validacion": "20"})
    assert m["metricas"]["exactitud"] >= 0.8
    avisos = [a["texto"] for a in m["metricas"]["avisos_modulo"]]
    assert avisos[0].startswith("Cabe en la micro:bit V2") and "c2 (6)" in " ".join(avisos)


@pytest.mark.parametrize("fila, dice", [("90,1200,0,0,0", "1200"), ("90,5.5,0,0,0", "números enteros"), ("90,5,0,150,0", "de 0 a 100")])
def test_rechaza_lo_que_la_placa_no_puede_medir(app, docente, base, fila, dice):
    _importar(docente, base, _csv(6) + f"\nc0,{fila}")
    assert dice in _fallo(app, docente, base)


def test_rechaza_otras_columnas(app, docente, base):
    _importar(docente, base, "clase,peso,alto\n" + "\n".join(f"{'ab'[i % 2]},{i},{i * 2}" for i in range(20)))
    assert "kit de micro:bit" in _fallo(app, docente, base)
