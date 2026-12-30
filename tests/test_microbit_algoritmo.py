"""«Árbol para micro:bit V2» (2.1, experimental): números enteros, límites, avisos y paridad con la placa."""

import json
import re
import shutil
import subprocess

import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier
from test_administracion import _subir
from test_exportadores import _descargar, _motor_py, _portable
from test_experimentales import RAIZ, _zip
from test_pruebas import _entrenar, _proyecto

from entrenamodelosml import cola, microbit
from entrenamodelosml.microbit import modelo as placa
from entrenamodelosml.modulos import cargar_algoritmo, leer_manifiesto

SENSORES = ["acelerometro", "luz"]


def _csv(por_clase=24, luz=(0, 0, 0), clases=("Quieto", "Agitar", "Girar"), ruido=30):
    """Filas parecidas a las de una placa: quieta, agitada y girando despacio."""
    azar = np.random.default_rng(5)
    s = ["clase," + ",".join(microbit.columnas(SENSORES))]
    for c, nombre in enumerate(clases):
        for _ in range(por_clase):
            var = [3, 400, 90][c]
            fila = []
            for eje in range(3):
                media = int(azar.normal([0, 0, -1000][eje], ruido if c != 2 else 500))
                v = max(0, int(azar.normal(var, var / 4)))
                fila += [media, v, media - 2 * v, media + 2 * v]
            fila += [int(azar.normal(1020 + 80 * (c == 1), 10)), max(0, int(azar.normal(var / 2, 5))), luz[c] + int(azar.integers(0, 5)) * bool(luz[c])]
            s.append(nombre + "," + ",".join(str(int(np.clip(v, *microbit.rango(k)))) for v, k in zip(fila, microbit.columnas(SENSORES))))
    return "\n".join(s)


@pytest.fixture
def instalado(app, admin, docente):
    r = _subir(admin, _zip("numeros_microbit"))
    assert r.status_code == 201, r.text
    assert cola.procesar_pendientes(app.state.config) == 1
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "numeros_microbit")
    assert m["experimental"] and m["habilitado"] and m["prueba"] == "correcto", m["prueba_mensaje"]
    p = _proyecto(docente, "numeros", "Gestos")
    return f"/api/proyectos/{p['id']}"


def _importar(docente, base, texto):
    r = docente.post(f"{base}/importar", files={"archivo": ("m.csv", texto.encode(), "text/csv")})
    assert r.status_code == 201, r.text
    return r.json()


def _fallo(app, docente, base):
    t = docente.post(f"{base}/entrenar", json={"modulo_id": "numeros_microbit", "parametros": {}}).json()
    cola.procesar_pendientes(app.state.config)
    t = docente.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "fallido"
    return t["mensaje"]


def _claves(m):
    return [a["texto"] for a in m["metricas"]["avisos_modulo"]]


@pytest.mark.parametrize("tipo", ["arbol", "bosque"])
def test_entrena_avisa_y_es_igual_en_la_placa(app, docente, instalado, tipo):
    base = instalado
    _importar(docente, base, _csv())
    m = _entrenar(app, docente, base, "numeros_microbit", {"modelo": tipo, "validacion": "20"})
    assert m["metricas"]["exactitud"] >= 0.8 and not m["metricas"]["sin_validacion"]
    # Avisos en el idioma de quien mira.
    assert _claves(m)[0].startswith("Cabe en la micro:bit V2") and any("luz" in x for x in _claves(m)[1:])
    en = next(x for x in docente.get(f"{base}/modelos?idioma=en").json() if x["id"] == m["id"])
    assert _claves(en)[0].startswith("It fits on the micro:bit V2") and "{" not in "".join(_claves(en))
    assert ("arbol" in m["metricas"]) == (tipo == "arbol")
    # El modelo exportado solo tiene umbrales enteros y da los mismos votos que el servidor.
    _descargar(docente, base, m["id"], "python")
    portable = _portable(app, base, m["id"])
    motor = _motor_py().Modelo(portable)
    filas = [e["texto"] for c in docente.get(f"{base}/clases").json()["clases"]
             for e in docente.get(f"{base}/clases/{c['id']}/ejemplos").json()][::4]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(filas)}).json()
    servidor = np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])
    assert np.allclose(servidor * 100 * (1 if tipo == "arbol" else 10), np.round(servidor * 100 * (1 if tipo == "arbol" else 10)), atol=1e-6)
    exportado = np.array([motor.probabilidades([float(v) for v in f.split(",")]) for f in filas])
    assert np.abs(servidor - exportado).max() < 1e-5


def test_avisos_de_las_filas(app, docente, instalado):
    # Cada clase grabada con una luz distinta y pocas filas en una.
    texto = _csv(por_clase=24, luz=(20, 120, 220), ruido=400)
    lineas = texto.split("\n")
    _importar(docente, instalado, "\n".join(lineas[:-18]))
    m = _entrenar(app, docente, instalado, "numeros_microbit", {"modelo": "bosque", "validacion": "0"})
    avisos = " ".join(_claves(m))
    assert "se apoya en luz" in avisos and "Girar (6)" in avisos and "más del triple" in avisos


def test_rechaza_lo_que_la_placa_no_puede_medir(app, docente, instalado):
    base = instalado
    texto = _csv(por_clase=6)
    _importar(docente, base, texto + "\nGirar," + ",".join(["9000"] + ["1"] * 14))
    assert "9000" in _fallo(app, docente, base) and "media_x" in _fallo(app, docente, base)
    malo = next(e for c in docente.get(f"{base}/clases").json()["clases"] for e in
                docente.get(f"{base}/clases/{c['id']}/ejemplos").json() if e["texto"].startswith("9000"))
    docente.post(f"{base}/ejemplos/papelera", json={"ids": [malo["id"]]})
    _importar(docente, base, "clase," + ",".join(microbit.columnas(SENSORES)) + "\nGirar," + ",".join(["1.5"] + ["1"] * 14))
    assert "1.5" in _fallo(app, docente, base)


def test_rechaza_otras_columnas_y_clases_con_pocas_filas(app, docente, instalado):
    base = instalado
    _importar(docente, base, _csv(por_clase=4))
    assert "Quieto, Agitar, Girar" in _fallo(app, docente, base)
    otros = _proyecto(docente, "numeros", "Otros")
    base = f"/api/proyectos/{otros['id']}"
    _importar(docente, base, "clase,peso,alto\n" + "\n".join(f"{'ab'[i % 2]},{i},{i * 2}" for i in range(20)))
    assert "micro:bit" in _fallo(app, docente, base)


# --- Números enteros y tamaño ------------------------------------------------------------

def _bosque(n, profundidad, clases=3, semilla=0):
    azar = np.random.default_rng(semilla)
    X = azar.integers(-1000, 1000, (300, 6))
    y = np.where(azar.random(300) < 0.2, azar.integers(0, clases, 300), (X[:, 0] > 0).astype(int) + (X[:, 1] > 300))
    c = RandomForestClassifier(n, max_depth=profundidad, random_state=1).fit(X, y)
    modulo = cargar_algoritmo(RAIZ / "numeros_microbit", leer_manifiesto(RAIZ / "numeros_microbit"))
    return modulo, c, X


def test_repartir_votos():
    assert placa.repartir([1, 1, 1]) == [34, 33, 33] and placa.repartir([0, 7]) == [0, 100]
    for v in np.random.default_rng(1).random((200, 5)):
        votos = placa.repartir(v)
        assert sum(votos) == placa.VOTOS and placa.repartir([x / 100 for x in votos]) == votos


def test_redondear_no_cambia_las_preguntas_y_limita_el_tamano():
    from entrenamodelosml.modulos.api import ErrorModulo

    modulo, c, X = _bosque(8, 5)
    hojas = c.apply(X)
    modulo.ajustar(c)
    assert (c.apply(X) == hojas).all() and all((e.tree_.threshold == np.floor(e.tree_.threshold)).all() for e in c.estimators_)
    modulo, c, _ = _bosque(150, 12)
    with pytest.raises(ErrorModulo, match="no cabe"):
        modulo.ajustar(c)


def test_tamano_medido_con_el_compilador():
    """Bytes que añadió cada modelo al compilarlo con pxt-microbit 9.1.3: (árboles, preguntas, sumas) → bytes."""
    for (n, q, s), real in {(1, 7, 14): 776, (5, 24, 52): 2844, (10, 194, 397): 22036, (10, 188, 893): 42852,
                            (20, 694, 1471): 80664, (30, 1011, 2189): 119388}.items():
        estimado = placa.BYTES_ARBOL * n + placa.BYTES_PREGUNTA * q + placa.BYTES_SUMA * s
        assert abs(estimado - real) < 0.02 * real + 10


@pytest.mark.skipif(shutil.which("node") is None, reason="necesita node")
def test_codigo_de_la_placa_da_los_mismos_votos():
    modulo, c, X = _bosque(6, 4)
    modulo.ajustar(c)
    arboles = [placa.ArbolEntero(t.children_left.tolist(), t.children_right.tolist(), np.maximum(t.feature, 0).tolist(),
                                 [int(u) for u in t.threshold], [placa.repartir(v) for v in t.value[:, 0, :]])
               for t in (e.tree_ for e in c.estimators_)]
    ts = placa.codigo(arboles, ["a", "b", "c"], list("uvwxyz"))
    js = re.sub(r": (number|string)(\[\])?", "", ts).replace("namespace modeloML {", "const modeloML = (() => {") \
        .replace("export function", "function")
    js = js.rstrip()[:-1] + "return { clases, votos } })()\n"
    js += f"console.log(JSON.stringify({json.dumps(X[:60].tolist())}.map(modeloML.votos)))"
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30, check=True)
    assert json.loads(r.stdout) == [placa.votar(arboles, f) for f in X[:60].tolist()]
