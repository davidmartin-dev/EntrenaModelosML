"""Proyectos de tipo «Números» (2.0, fase 1): filas, CSV, columnas, algoritmos, Pruebas y motor."""

import io
import json
import zipfile

from pathlib import Path

import numpy as np
import pytest

from entrenamodelosml import cola, medios
from entrenamodelosml.modulos import cargar_algoritmo, leer_manifiesto
from test_exportadores import _motor_py, _portable
from test_pruebas import _entrenar, _proyecto

ALGORITMOS = ["numeros_arbol", "numeros_vecinos", "numeros_bosque", "numeros_red"]


def _filas(semilla=3, por_clase=15):
    azar = np.random.default_rng(semilla)
    quieto = [[azar.normal(0, 0.2), azar.normal(0, 0.2), azar.normal(9.8, 0.2)] for _ in range(por_clase)]
    andando = [[azar.normal(2, 0.6), azar.normal(1, 0.6), azar.normal(9, 1)] for _ in range(por_clase)]
    return {"quieto": quieto, "andando": andando}


def _texto(filas):
    return "\n".join(";".join(f"{v:.4f}".replace(".", ",") for v in f) for f in filas)


@pytest.fixture
def numeros(app, docente):
    p = _proyecto(docente, "numeros", "Acelerometro")
    base = f"/api/proyectos/{p['id']}"
    for nombre, filas in _filas().items():
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        r = docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": "x;y;z\n" + _texto(filas)})
        assert r.status_code == 201 and r.json()["anadidas"] == 15, r.text
    return p, base


def test_normalizar_filas():
    r = medios.normalizar_filas("temperatura;luz\n21,5;300\n\n22;abc\n1 2\n1e3,-4.25\n")
    assert r.cabecera == ["temperatura", "luz"]
    assert [f.texto for f in r.filas] == ["21.5,300", "1,2", "1000,-4.25"]
    assert r.rechazadas == [("22;abc", "fila_no_valida")]
    assert medios.normalizar_filas("1,2,nan\n").rechazadas[0][1] == "fila_no_valida"


def test_filas_columnas_y_cuota(app, docente, numeros):
    p, base = numeros
    info = docente.get(f"{base}/clases").json()
    assert info["tipo"] == "numeros" and info["columnas"] == ["x", "y", "z"] and ".csv" in info["extensiones"]
    clase = info["clases"][0]["id"]
    # Una fila con otro número de columnas se rechaza; las repetidas cuentan como duplicadas.
    r = docente.post(f"{base}/clases/{clase}/frases", json={"texto": "1;2\n0,5;0,5;9,5\n0,5;0,5;9,5"}).json()
    assert r["anadidas"] == 1 and r["duplicadas"] == 1 and r["rechazadas"][0]["motivo"] == "error.columnas_distintas"
    # CSV subido como archivo (con coma decimal y punto y coma).
    archivo = ("archivos", ("medidas.csv", "0,1;0,2;9,9\n0,3;0,1;9,7\n".encode(), "text/csv"))
    assert docente.post(f"{base}/clases/{clase}/ejemplos", files=[archivo]).json()["anadidas"] == 2
    ejemplos = docente.get(f"{base}/clases/{clase}/ejemplos").json()
    assert ejemplos[0]["texto"] == "0.3,0.1,9.7" and ejemplos[0]["extension"] == ".csv"
    # Nombres de las columnas: se pueden cambiar, pero no su número mientras haya filas.
    assert docente.put(f"{base}/columnas", json={"nombres": ["eje X", "eje Y", "eje Z"]}).json()["columnas"][0] == "eje X"
    assert docente.put(f"{base}/columnas", json={"nombres": ["a", "b"]}).json()["detail"]["error"] == "error.columnas_fijas"
    assert docente.put(f"{base}/columnas", json={"nombres": ["a", "a", "b"]}).status_code == 422
    assert docente.get(base).json()["columnas"] == ["eje X", "eje Y", "eje Z"]


def test_exportar_e_importar_conserva_columnas(app, docente, numeros):
    p, base = numeros
    contenido = docente.get(f"{base}/exportar").content
    with zipfile.ZipFile(io.BytesIO(contenido)) as zf:
        assert json.loads(zf.read("proyecto.json"))["columnas"] == ["x", "y", "z"]
        assert sum(n.endswith(".csv") for n in zf.namelist()) == 30
    grupo = p["grupo_id"]
    r = docente.post(f"/api/grupos/{grupo}/proyectos/importar", data={"nombre": "Copia", "clave": "clave1234"},
                     files={"archivo": ("p.zip", contenido, "application/zip")}).json()
    assert r["anadidas"] == 30 and r["proyecto"]["tipo"] == "numeros" and r["proyecto"]["columnas"] == ["x", "y", "z"]


@pytest.mark.parametrize("modulo", ALGORITMOS)
def test_algoritmos_pruebas_y_motor(app, docente, numeros, modulo):
    p, base = numeros
    m = _entrenar(app, docente, base, modulo)
    assert m["metricas"]["exactitud"] >= 0.9
    if modulo == "numeros_arbol":
        arbol = m["metricas"]["arbol"]
        assert arbol["columna"] in ("x", "y", "z") and "si" in arbol and "no" in arbol
        assert m["metricas"]["importancias"][0]["importancia"] > 0
    # Pruebas: filas escritas y un CSV, con una fila de otro tamaño rechazada.
    filas = [[0.05, -0.1, 9.85], [2.2, 1.1, 8.7], [1.0, 0.5, 9.4]]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": _texto(filas[:2]) + "\n1;2"},
                     files=[("archivos", ("f.csv", _texto(filas[2:]).encode(), "text/csv"))]).json()
    assert [x["entrada"]["texto"] for x in r["resultados"]] == ["0.05,-0.1,9.85", "2.2,1.1,8.7", "1,0.5,9.4"]
    assert r["rechazadas"] == [{"nombre": "1,2", "error": "error.columnas_distintas"}]
    servidor = np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])
    assert [int(np.argmax(f)) for f in servidor[:2]] == [0, 1]
    # El motor de Python, con el modelo portable, da los mismos porcentajes.
    carpeta = Path(__file__).parent.parent / "entrenamodelosml/modulos/integrados" / modulo
    algoritmo = cargar_algoritmo(carpeta, leer_manifiesto(carpeta))
    portable = algoritmo.portable(cola.carpeta_modelo(app.state.config, p["id"], m["id"]))
    motor = _motor_py().Modelo(json.loads(json.dumps(portable)))
    local = np.array([motor.probabilidades(f) for f in ["0,05;-0,1;9,85", "2.2,1.1,8.7", [1.0, 0.5, 9.4]]])
    assert np.allclose(local, servidor, atol=1e-5)


def test_numeros_sin_algoritmos_de_otros_tipos(docente, numeros):
    _, base = numeros
    ids = {a["id"] for a in docente.get(f"{base}/algoritmos").json()["algoritmos"]}
    assert set(ALGORITMOS) <= ids and not any(i.startswith(("texto_", "imagen_", "audio_")) for i in ids)


def test_probar_un_csv_con_clase_cuenta_los_aciertos(app, docente, numeros):
    _, base = numeros
    m = _entrenar(app, docente, base, "numeros_arbol")
    a, b = m["clases"][0]["nombre"], m["clases"][1]["nombre"]
    lineas = ["x,y,z,clase"] + [f"0.05,-0.1,9.85,{a.upper()}"] * 30 + [f"0.05,-0.1,9.85,{b}", f"2.2,1.1,8.7,{b}", "1,2,3,otra", "1,2,x"]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"])},
                     files=[("archivos", ("f.csv", "\n".join(lineas).encode(), "text/csv"))]).json()
    # Admite más filas que las pruebas normales, reconoce la clase sin mirar mayúsculas y cuenta la que no existe como fallo.
    assert r["aciertos"] == {"total": 33, "aciertos": [31], "por_clase": [
        {"clase": a, "total": 30, "aciertos": [30]}, {"clase": b, "total": 2, "aciertos": [1]},
        {"clase": "otra", "total": 1, "aciertos": [0]}]}
    assert [x["predicciones"][0]["acierto"] for x in r["resultados"]].count(False) == 2 and not r["recortadas"]
    assert [x["error"] for x in r["rechazadas"]] == ["error.fila_no_valida"]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "1,2,3"}).json()
    assert r["aciertos"] is None and "acierto" not in r["resultados"][0]["predicciones"][0]
