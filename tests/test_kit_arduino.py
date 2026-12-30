"""Módulos del kit de Arduino (2.1, experimental): «Árbol para el kit de Arduino» y el programa con el modelo."""

import io
import os
import re
import shutil
import subprocess
import zipfile

import numpy as np
import pytest
from test_administracion import _subir
from test_experimentales import RAIZ, _zip
from test_kits import AQUI
from test_numeros import ALGORITMOS
from test_pruebas import _entrenar, _proyecto

from entrenamodelosml import cola, exportadores
from entrenamodelosml.exportadores.api import ErrorExportacion, Exportacion
from entrenamodelosml.kits import arduino as kit
from entrenamodelosml.modulos import cargar_algoritmo, leer_manifiesto
from entrenamodelosml.modulos.api import ErrorModulo
from entrenamodelosml.modulos.comun import numeros, portable

SENSORES = ["acelerometro", "luz"]
COLUMNAS = kit.columnas(SENSORES)
CLASES = ("Quieto", 'Añil "a"', "3")


def _csv(por_clase=24, decimales=True):
    """Filas parecidas a las de la placa simulada cuando varía: cuánto se agita y cuánta luz hay."""
    azar = np.random.default_rng(3)
    s = [",".join(["clase", *COLUMNAS])]
    for c in range(3):
        for _ in range(por_clase):
            f, luz = max(0, azar.normal([1, 6, 12][c], 1.5)), np.clip(azar.normal(512, 250), 0, 1023)
            fila = [0, f, -f, f, 0, 0, 0, 0, 9.81, 0, 9.81, 9.81, (9.81 ** 2 + f * f) ** .5, 0, luz, 0]
            s.append(",".join([f"c{c}", *(f"{v:.2f}" if i < 14 and decimales else f"{v:.1f}" for i, v in enumerate(fila))]))
    return "\n".join(s)


@pytest.fixture
def base(app, admin, docente):
    for m in ("numeros_kit_arduino", "kit_arduino"):
        r = _subir(admin, _zip(m))
        assert r.status_code == 201, r.text
    assert cola.procesar_pendientes(app.state.config) == 1
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "numeros_kit_arduino")
    assert m["experimental"] and m["habilitado"] and m["prueba"] == "correcto", m["prueba_mensaje"]
    p = _proyecto(docente, "numeros", "Mi placa")
    return f"/api/proyectos/{p['id']}"


def _importar(docente, base, texto):
    r = docente.post(f"{base}/importar", files={"archivo": ("m.csv", texto.encode(), "text/csv")})
    assert r.status_code == 201, r.text


def _placa(zip_, carpeta):
    """Compila el programa del .zip para la placa simulada."""
    if not shutil.which("g++"):
        pytest.skip("hace falta g++")
    zip_.extractall(carpeta)
    ino = next(carpeta.glob("*/*.ino"))
    assert ino.stem == ino.parent.name
    r = subprocess.run(["g++", "-std=gnu++17", "-O1", "-Wall", "-Wno-unused-function", "-Wno-unused-variable", "-Wno-format-truncation",
                        f"-I{AQUI / 'placa_r4'}", f"-I{ino.parent}", f'-DPROGRAMA="{ino}"', str(AQUI / "placa_r4/main.cpp"),
                        "-o", str(carpeta / "placa")], capture_output=True, text=True)
    assert r.returncode == 0 and "warning" not in r.stderr, r.stderr[-3000:]
    return carpeta / "placa"


def _ejecutar(placa, *guion):
    r = subprocess.run([str(placa), *map(str, guion)], capture_output=True, text=True, timeout=30,
                       env={**os.environ, "VARIA": "1", "FLASH": "/nada"})
    assert "ERROR" not in r.stdout and r.returncode == 0, r.stdout[-800:]
    return [x.rstrip("\r") for x in r.stdout.splitlines()]


@pytest.mark.parametrize("modulo", ["numeros_kit_arduino", "kit_bosque", *ALGORITMOS])
def test_la_placa_decide_como_el_servidor(app, docente, base, modulo, tmp_path):
    _importar(docente, base, _csv())
    for c, nombre in zip(docente.get(f"{base}/clases").json()["clases"], CLASES):
        assert docente.patch(f"{base}/clases/{c['id']}", json={"nombre": nombre}).status_code == 200
    m = _entrenar(app, docente, base, "numeros_kit_arduino", {"modelo": "bosque"}) if modulo == "kit_bosque" else \
        _entrenar(app, docente, base, modulo)
    d = {x["destino"]: x for x in docente.get(f"{base}/modelos/{m['id']}/descargas").json()["destinos"]}["kit_arduino"]
    assert d["experimental"] and d["extension"] == "zip" and d["tiene_instrucciones"]
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/kit_arduino?idioma=en")
    assert r.status_code == 200 and 'filename="arduino-kit-mi_placa.zip"' in r.headers["content-disposition"], r.text
    z = zipfile.ZipFile(io.BytesIO(r.content))
    textos = {n.rpartition("/")[2]: z.read(n).decode() for n in z.namelist()}
    assert set(textos) == {"kit_mi_placa.ino", "reconocer.h", "sensores.h", "modelo.h", "emml.h", "emml_nucleo.h", "medida.h",
                           "pantalla.h", "conexiones.html", "lector.html"}
    assert not any(re.search(r"\{\{[a-z]", x) for x in textos.values())
    assert "CLASE_QUIETO, CLASE_ANIL_A, CLASE_3" in textos["kit_mi_placa.ino"] and 'lang="en"' in textos["conexiones.html"]
    lineas = _ejecutar(_placa(z, tmp_path), 30000, "orden=?", 46000, "acel=0", 49000, "fin=")
    mensajes = [x.split("|") for x in lineas if x.startswith("EMML|")]
    # Las clases y las columnas, al empezar y al pedirlas.
    assert [x[2] for x in mensajes if x[1] == "K"] == ["Quieto,Anil a,3"] * 2
    assert {x[2] for x in mensajes if x[1] == "COL"} == {",".join(["clase", *COLUMNAS])}
    bloques = [x for x in mensajes if re.fullmatch("[0-9A-F]+", x[1])]
    p = np.array([[float(v) for v in x[2].split(",")] for x in mensajes if x[1] == "P"])
    assert [x[2] for x in bloques] == ["0", "1", "FIN"] * len(p) and len({x[1] for x in bloques}) == len(p) > 35
    filas = [x[3].split(",", 1) for x in bloques[1::3]]
    servidor = np.array([x["predicciones"][0]["probabilidades"] for i in range(0, len(filas), 20) for x in docente.post(
        f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(f for _, f in filas[i:i + 20])}).json()["resultados"]])
    assert np.abs(p - servidor).max() < 2e-4
    clases = ["Quieto", "Anil a", "3"]
    assert [c for c, _ in filas] == [clases[i] for i in servidor.argmax(1)] and len({c for c, _ in filas}) >= 2
    # Lo que se ve y lo que hacen el led y el zumbador: solo cuando cambia la clase.
    estados = [dict(y.split("=") for y in x[2].split(";")) for x in mensajes if x[1] == "H"]
    esperadas = [i if v >= 0.595 else -1 for i, v in zip(servidor.argmax(1), servidor.max(1))]
    assert [int(e["clase"]) for e in estados[:len(p)]] == esperadas
    assert estados[-1]["falta"] == "acelerometro" and estados[-1]["clase"] == "-1"
    cambios = [b for a, b in zip([-1, *esperadas], esperadas) if a != b]
    assert sum(x == "PIN 5 1" for x in lineas) == sum(c > 0 for c in cambios)
    assert [x for x in lineas if x.startswith("PIN 3")] == [f"PIN 3 {int(c > 0)}" for c in [*cambios, -1][:len(cambios) + (esperadas[-1] >= 0)]]
    pantalla = [x for x in lineas if x.startswith("OLED")]
    assert "Quieto" in pantalla[0] and "%" in pantalla[0] and "MISSING acelerometro" in pantalla[-1]


def _exportar(columnas, m, tmp_path, opciones=None):
    man = exportadores.leer_manifiesto(RAIZ / "kit_arduino")
    tmp_path.mkdir(exist_ok=True)
    return zipfile.ZipFile(exportadores.cargar(RAIZ / "kit_arduino", man).exportar(
        Exportacion(m, tmp_path, "kit_arduino", "Prueba \\", opciones or {}, "es", exportadores.traductor(man, "es"), tmp_path)))


def _modelo(arboles, profundidad, clases=3):
    """Un modelo del kit entrenado con números al azar, en las unidades enteras de la placa."""
    modulo = cargar_algoritmo(RAIZ / "numeros_kit_arduino", leer_manifiesto(RAIZ / "numeros_kit_arduino"))
    modulo._columnas = COLUMNAS
    azar = np.random.default_rng(1)
    X = azar.integers(-900, 900, (500, len(COLUMNAS)))
    y = np.where(azar.random(500) < 0.3, azar.integers(0, clases, 500), (X[:, 0] > 0).astype(int) + (X[:, 3] > 300))
    media, escala = modulo.escalado(X)
    Xn = numeros.normalizar(X * escala.astype(np.float64), media, escala)
    c = modulo.crear({"modelo": "bosque" if arboles > 1 else "arbol", "profundidad": profundidad, "arboles": arboles}, clases)
    c.fit(Xn, y)
    antes = c.apply(Xn)
    modulo.ajustar(c)
    assert (c.apply(Xn) == antes).all()
    info = {"clases": [f"c{i}" for i in range(clases)], "clases_vistas": list(map(int, c.classes_)), "media": media, "escala": escala}
    return modulo, c, info, portable.modelo("numeros", "x", info["clases"], numeros.rasgos_vector(COLUMNAS, media, escala), modulo.cabeza(info, c))


def test_los_limites_y_los_empates_salen_igual(tmp_path):
    """Filas justo en cada límite, y un bosque de pocos árboles para que haya empates."""
    if not shutil.which("g++"):
        pytest.skip("hace falta g++")
    modulo, c, info, m = _modelo(4, 12)
    azar = np.random.default_rng(2)
    filas = []
    for t in (e.tree_ for e in c.estimators_):
        for i in np.flatnonzero(t.children_left >= 0):
            for extra in (0, 1):
                f = azar.integers(-900, 900, len(COLUMNAS))
                f[t.feature[i]] = int(np.floor(t.threshold[i])) + extra
                filas.append(f)
    escala = np.array([e for s in SENSORES for _, e in kit.POR_ID[s].columnas])
    textos = [[f"{v / e:.{len(str(e)) - 1}f}" for v, e in zip(f, escala)] for f in filas]
    p = modulo.probabilidades(info, c, numeros.normalizar(np.array(textos, np.float64), info["media"], info["escala"]))
    orden = np.sort(p, axis=1)
    assert (orden[:, -1] == orden[:, -2]).sum() > 3
    carpeta = tmp_path / "z"
    _exportar(COLUMNAS, m, tmp_path).extractall(carpeta)
    (carpeta / "main.cpp").write_text('#include <cstdio>\n#include <cstdint>\n#include "sensores.h"\n#include "emml.h"\nint main() {\n'
                                      "  int v; float x[N_COLUMNAS], p[N_CLASES];\n"
                                      "  for (int c = 0; scanf(\"%d\", &v) == 1;) { x[c] = (float)(int16_t)v / ESCALA[c]; if (++c == N_COLUMNAS)"
                                      " { c = 0; printf(\"%d\\n\", emml::clasificarNumeros(x, p)); } }\n}\n")
    (carpeta / "Arduino.h").write_text("")
    subprocess.run(["g++", "-std=gnu++17", "-w", f"-I{carpeta}", f"-I{carpeta}/kit_prueba", str(carpeta / "main.cpp"), "-o", str(carpeta / "m")],
                   check=True)
    r = subprocess.run([str(carpeta / "m")], input="\n".join(str(v) for f in filas for v in f), capture_output=True, text=True, check=True)
    assert list(map(int, r.stdout.split())) == p.argmax(1).tolist()


def test_tamano_medido_con_el_compilador():
    """Bytes que ocupa el programa con cada modelo (núcleo 1.6.0): árboles, preguntas, números de las hojas → bytes."""
    for (n, q, v), real in {(1, 14, 42): 87004, (5, 64, 171): 88804, (10, 303, 384): 95028, (10, 341, 1200): 99420,
                            (20, 1138, 988): 116716, (30, 1645, 717): 127148}.items():
        assert abs(86517 + kit.bytes_estimados(n, q, v) - real) < 200


def test_lo_que_no_cabe(tmp_path):
    with pytest.raises(ErrorModulo, match="no cabe"):
        _modelo(150, 12)
    _, _, _, m = _modelo(8, 5)
    m["cabeza"]["arboles"] *= 60
    with pytest.raises(ErrorExportacion, match="caben 120 KB"):
        _exportar(COLUMNAS, m, tmp_path)
    m["cabeza"]["arboles"] = m["cabeza"]["arboles"][:8]
    m["rasgos"]["columnas"] = ["x", *COLUMNAS[1:]]
    with pytest.raises(ErrorExportacion, match="no son las que mide"):
        _exportar(COLUMNAS, m, tmp_path)


def test_sin_pantalla_y_nombre_con_barra(tmp_path):
    z = _exportar(COLUMNAS, _modelo(1, 4)[3], tmp_path / "a", {"pantalla": "no"})
    ino = z.read("kit_prueba/kit_prueba.ino").decode()
    assert "SSD1306" not in ino and "\\" not in ino.split("#include")[0]
    lineas = _ejecutar(_placa(z, tmp_path), 9000, "fin=")
    assert any(x.startswith("EMML|P|") for x in lineas) and not any(x.startswith("OLED") for x in lineas)


def test_constantes_de_las_clases():
    modulo = exportadores.cargar(RAIZ / "kit_arduino", exportadores.leer_manifiesto(RAIZ / "kit_arduino"))
    f = type(modulo).exportar.__globals__["constantes"]
    assert f(["Quieto", "3", "a b", "a-b", "_"]) == ["CLASE_QUIETO", "CLASE_3", "CLASE_A_B", "CLASE_A_B_2", "CLASE_X"]


# --- El algoritmo ----------------------------------------------------------------------------

def _fallo(app, docente, base):
    t = docente.post(f"{base}/entrenar", json={"modulo_id": "numeros_kit_arduino", "parametros": {}}).json()
    cola.procesar_pendientes(app.state.config)
    t = docente.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "fallido"
    return t["mensaje"]


def test_entrena_y_avisa(app, docente, base):
    lineas = _csv().split("\n")
    _importar(docente, base, "\n".join(lineas[:-18]))
    m = _entrenar(app, docente, base, "numeros_kit_arduino", {"modelo": "arbol", "validacion": "20"})
    assert m["metricas"]["exactitud"] >= 0.8
    avisos = [a["texto"] for a in m["metricas"]["avisos_modulo"]]
    assert avisos[0].startswith("Cabe en la Arduino UNO R4 WiFi") and "c2 (6)" in " ".join(avisos)

    # Los límites del dibujo son valores que la placa puede medir.
    def limites(nodo):
        return [nodo["umbral"], *limites(nodo["si"]), *limites(nodo["no"])] if "umbral" in nodo else []
    assert limites(m["metricas"]["arbol"]) and all(round(v, 2) == v for v in limites(m["metricas"]["arbol"]))
    en = next(x for x in docente.get(f"{base}/modelos?idioma=en").json() if x["id"] == m["id"])
    assert "{" not in "".join(a["texto"] for a in en["metricas"]["avisos_modulo"])


@pytest.mark.parametrize("cambio, dice", [({0: "0.123"}, "2 decimales en «eje_x_media»"), ({0: "99"}, "99"), ({14: "5.25"}, "1 decimales")])
def test_rechaza_lo_que_la_placa_no_puede_medir(app, docente, base, cambio, dice):
    lineas = _csv(6).split("\n")
    fila = lineas[1].split(",")[1:]
    for i, v in cambio.items():
        fila[i] = v
    _importar(docente, base, "\n".join([*lineas, "c0," + ",".join(fila)]))
    assert dice in _fallo(app, docente, base)


def test_rechaza_otras_columnas(app, docente, base):
    _importar(docente, base, "clase,peso,alto\n" + "\n".join(f"{'ab'[i % 2]},{i},{i * 2}" for i in range(20)))
    assert "kit de Arduino" in _fallo(app, docente, base)
