"""Destino MicroPython (2.0, fase 4): el módulo generado da los mismos porcentajes que el servidor.

Las pruebas de paridad ejecutan el módulo con un MicroPython de verdad, compilado con floats de 32
bits como en ESP32 y Pico (variable EMML_MICROPYTHON con la ruta al ejecutable; sin él se usa el
Python del sistema, que también tiene que funcionar). La variante emlearn se comprueba con un
lector en Python del mismo .csv y, si hay EMML_EMLEARN_MPY (emlearn_trees.mpy compilado para x64),
con el módulo en C de emlearn-micropython dentro de ese MicroPython.
"""

import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest
from test_exportadores import FRASES_PRUEBA, _descargar, texto  # noqa: F401  (fixture)
from test_numeros import ALGORITMOS, numeros  # noqa: F401  (fixture)
from test_numeros_exportadores import FILAS, NOMBRE, _modelo, _servidor

PRUEBA = """
import sys
sys.path.insert(0, '.')
import json
import {nombre} as m
for linea in {entradas!r}:
    print(json.dumps(m.probabilidades(linea)))
"""


def _interpretes():
    lista = [sys.executable]
    mp = os.environ.get("EMML_MICROPYTHON") or shutil.which("micropython")
    if mp and Path(mp).exists():
        lista.append(mp)
    return lista


def _ejecutar(carpeta: Path, nombre: str, entradas: list) -> dict:
    (carpeta / "prueba_mp.py").write_text(PRUEBA.format(nombre=nombre, entradas=entradas))
    res = {}
    for interprete in _interpretes():
        s = subprocess.run([interprete, "prueba_mp.py"], cwd=carpeta, capture_output=True, text=True, timeout=120)
        assert s.returncode == 0, (interprete, s.stdout[-2000:], s.stderr[-3000:])
        res[interprete] = np.array([json.loads(linea) for linea in s.stdout.splitlines()])
    return res


def _extraer(r, tmp_path, carpeta="mp"):
    z = zipfile.ZipFile(io.BytesIO(r.content))
    z.extractall(tmp_path / carpeta)
    return z, tmp_path / carpeta / f"{NOMBRE}_micropython"


@pytest.mark.parametrize("modulo", ALGORITMOS)
def test_micropython_numeros_igual_que_el_servidor(app, docente, numeros, modulo, tmp_path):  # noqa: F811
    p, base, m = _modelo(app, docente, numeros, modulo)
    ref = _servidor(docente, base, m["id"])
    z, carpeta = _extraer(_descargar(docente, base, m["id"], "micropython"), tmp_path)
    assert sorted(n.split("/", 1)[1] for n in z.namelist()) == ["LEEME.md", f"{NOMBRE}.py", "main.py"]
    codigo = (carpeta / f"{NOMBRE}.py").read_text()
    assert "import numpy" not in codigo and "def predecir(entrada)" in codigo
    if modulo in ("numeros_arbol", "numeros_bosque"):
        assert "def _arbol1(x)" in codigo or "def _arbol_tabla" in codigo
    for interprete, salida in _ejecutar(carpeta, NOMBRE, FILAS).items():
        assert np.abs(salida - ref).max() < 1e-5, (interprete, salida, ref)
    # main.py: las columnas, el ejemplo del MPU6050 comentado y sin llaves de plantilla sin rellenar.
    main = (carpeta / "main.py").read_text()
    assert f"import {NOMBRE} as modelo" in main and "x, y, z" in main and "0x3B" in main and "{{" not in main
    compile(main, "main.py", "exec")
    leeme = (carpeta / "LEEME.md").read_text()
    assert "Thonny" in leeme and "Subir a /" in leeme and "## Resumen técnico del modelo" in leeme


def test_micropython_arbol_en_tablas(app, docente, numeros, tmp_path, monkeypatch):  # noqa: F811
    """Con muchas preguntas el bosque va en tablas (menos RAM al importar) y da lo mismo."""
    p, base, m = _modelo(app, docente, numeros, "numeros_bosque")
    ref = _servidor(docente, base, m["id"])
    monkeypatch.setenv("EMML_MP_MAX_PREGUNTAS", "0")
    z, carpeta = _extraer(_descargar(docente, base, m["id"], "micropython"), tmp_path)
    codigo = (carpeta / f"{NOMBRE}.py").read_text()
    assert "def _arbol_tabla" in codigo and "def _arbol1" not in codigo
    for interprete, salida in _ejecutar(carpeta, NOMBRE, FILAS).items():
        assert np.abs(salida - ref).max() < 1e-5, (interprete, salida, ref)


def _emlearn_python(csv: str, x: list[int]) -> list[float]:
    """Lo que hace emlearn_trees con el .csv: cada árbol vota la clase de su hoja."""
    nodos, raices, hojas, nc = [], [], [], 0
    for linea in csv.splitlines():
        t, *v = linea.split(",")
        if t == "c":
            nc = int(v[0])
        elif t == "l":
            hojas.append(int(v[0]))
        elif t == "r":
            raices.append(int(v[0]))
        elif t == "n":
            nodos.append((int(v[0]), float(v[1]), int(v[2]), int(v[3])))
    votos = [0.0] * nc
    for r in raices:
        j = r
        while True:
            f, u, i, d = nodos[j]
            siguiente = i if x[f] < u else d
            if siguiente < 0:
                votos[hojas[-1 - siguiente]] += 1
                break
            j += siguiente
    return [v / len(raices) for v in votos]


@pytest.mark.parametrize("modulo", ["numeros_arbol", "numeros_bosque"])
def test_micropython_emlearn(app, docente, numeros, modulo, tmp_path, monkeypatch):  # noqa: F811
    p, base, m = _modelo(app, docente, numeros, modulo)
    ref = _servidor(docente, base, m["id"])
    z, carpeta = _extraer(_descargar(docente, base, m["id"], "micropython", {"motor": "emlearn"}), tmp_path)
    csv = (carpeta / f"{NOMBRE}.csv").read_text()
    codigo = (carpeta / f"{NOMBRE}.py").read_text()
    assert "import emlearn_trees" in codigo and "emlearn" in (carpeta / "LEEME.md").read_text()
    # Los rasgos se escalan igual que en el módulo (normalizados × 1024, redondeados).
    sys.path.insert(0, str(carpeta))
    monkeypatch.chdir(carpeta)
    try:
        (carpeta / "emlearn_trees.py").write_text(
            "class _M:\n    def predict(self, x, y):\n        pass\n"
            "def new(*a):\n    return _M()\ndef load_model(m, f):\n    pass\n")
        mod = __import__(NOMBRE)
        for fila, p in zip(FILAS, ref):
            x = mod._rasgos(fila)
            xi = [max(-32768, min(32767, int(np.floor(v * 1024 + 0.5)))) for v in x]
            votos = _emlearn_python(csv, xi)
            assert int(np.argmax(votos)) == int(np.argmax(p)), (fila, votos, p)
    finally:
        sys.path.remove(str(carpeta))
        sys.modules.pop(NOMBRE, None)
    # Con el módulo en C de verdad (emlearn_trees.mpy compilado para x64, variable EMML_EMLEARN_MPY).
    mpy, mp = os.environ.get("EMML_EMLEARN_MPY"), os.environ.get("EMML_MICROPYTHON")
    if mpy and mp and Path(mpy).exists() and Path(mp).exists():
        (carpeta / "emlearn_trees.py").unlink()
        shutil.copy(mpy, carpeta / "emlearn_trees.mpy")
        (carpeta / "prueba_mp.py").write_text(PRUEBA.format(nombre=NOMBRE, entradas=FILAS))
        s = subprocess.run([mp, "prueba_mp.py"], cwd=carpeta, capture_output=True, text=True, timeout=60)
        assert s.returncode == 0, s.stderr[-2000:]
        votos = np.array([json.loads(linea) for linea in s.stdout.splitlines()])
        assert (votos.argmax(1) == ref.argmax(1)).all() and np.allclose(votos.sum(1), 1), (votos, ref)
    # Redes y vecinos no van con emlearn.
    _, _, red = _modelo(app, docente, numeros, "numeros_red")
    r = docente.get(f"{base}/modelos/{red['id']}/descargar/micropython", params={"opciones": '{"motor": "emlearn"}'})
    assert r.status_code in (400, 422, 500) and "emlearn" in r.text


@pytest.mark.parametrize("cual", [2, 3])
def test_micropython_texto_igual_que_el_servidor(app, docente, texto, cual, tmp_path):  # noqa: F811
    _, base, *modelos = texto
    m = modelos[cual - 2]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(FRASES_PRUEBA)}).json()
    ref = np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])
    z = zipfile.ZipFile(io.BytesIO(_descargar(docente, base, m["id"], "micropython").content))
    z.extractall(tmp_path)
    carpeta = tmp_path / "mis_frases_micropython"
    assert "frase" in (carpeta / "main.py").read_text().lower()
    for interprete, salida in _ejecutar(carpeta, "mis_frases", FRASES_PRUEBA).items():
        assert np.abs(salida - ref).max() < 1e-5, (interprete, salida, ref)
