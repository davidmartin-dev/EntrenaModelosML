"""CyberPi (2.1, experimental): recetas de sensores, programa de mBlock y página que lee los datos por el cable."""

import ast
import io
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from entrenamodelosml import cyberpi, medios
from entrenamodelosml.textos import leer_textos
from test_pruebas import _proyecto

RAIZ = Path(__file__).resolve().parent.parent
T = cyberpi.traductor("es")

# Placa simulada: el sensor de distancia 2 no está conectado (da 0) y falta `humiture.get_temp`, como en la placa real.
SIMULADA = {
    "cyberpi": '''
teclas = []
suelta = [False]
class controller:
    @staticmethod
    def is_press(k):
        if suelta[0]:
            suelta[0] = False
        elif teclas and teclas[0] == k:
            teclas.pop(0)
            suelta[0] = True
            return True
        return False
class console:
    println = clear = set_font = staticmethod(lambda *a: None)
n = [0]
def get_acc(eje):
    n[0] += 1
    return 9.81 if eje == "z" else (1.0 if n[0] % 6 < 3 else -1.0)
def get_loudness():
    return 12
''',
    "mbuild": '''
class ranging_sensor:
    get = staticmethod(lambda i: 184.126 if i == 1 else 0)
class humiture_sensor:
    get_temperature = staticmethod(lambda u, i: 21.0)
    get_relative_humidity = staticmethod(lambda i: 42)
class mq2:
    is_detect = staticmethod(lambda nivel, i: True)
''',
    "event": "def start(f):\n    global inicio\n    inicio = f\n",
    "time": '''
ms = [0]
def ticks_ms():
    return ms[0]
def ticks_us():
    return ms[0] * 1000 + 7
def ticks_diff(a, b):
    return a - b
def sleep(s):
    ms[0] += int(round(s * 1000))
''',
}


@pytest.fixture
def base(app, docente):
    p = _proyecto(docente, "numeros", "Movimientos")
    return f"/api/proyectos/{p['id']}"


def test_columnas_distintas_y_receta_deducida():
    todas = [c for s in cyberpi.SENSORES for c in s.columnas]
    assert len(todas) == len(set(todas))
    for s in cyberpi.SENSORES:
        for n in {1, cyberpi.MAX_IGUALES if s.repetible else 1}:
            receta = cyberpi.leer_receta(f"{s.id}:{n}")
            assert cyberpi.receta_de(cyberpi.columnas(receta)) == receta
    receta = cyberpi.leer_receta("luz,distancia:2,acelerometro")      # el orden no depende de cómo se pidan
    assert cyberpi.columnas(receta)[-3:] == ["distancia", "distancia_2", "luz"]
    assert cyberpi.receta_de(["x", "y"]) is None and cyberpi.receta_de(None) is None


@pytest.mark.parametrize("mal", ["", "gps", "luz:0", "luz:5", "luz:x", "acelerometro:2"])
def test_recetas_no_validas(mal):
    with pytest.raises(cyberpi.ErrorReceta):
        cyberpi.leer_receta(mal)


def test_demasiadas_columnas():
    with pytest.raises(cyberpi.ErrorReceta, match="cyberpi_columnas"):
        cyberpi.leer_receta(",".join(f"{s.id}:4" if s.repetible else s.id for s in cyberpi.SENSORES))


@pytest.mark.parametrize("sensor", [s.id for s in cyberpi.SENSORES])
def test_programa_de_cada_sensor(sensor):
    codigo = cyberpi.programa({sensor: 1}, ['a"b', "Sí"], T)
    ast.parse(codigo)
    assert "{{" not in codigo and len(codigo) < 60_000      # la placa se bloquea con programas de unos 120 KB
    assert ("import cyberpi, mbuild" in codigo) == (cyberpi.POR_ID[sensor].grupo in ("modulos", "camara"))
    assert ("mbot2" in codigo.split("SENALES")[0]) == (sensor == "ruedas")


def _simular(tmp_path, receta, teclas):
    for nombre, codigo in SIMULADA.items():
        (tmp_path / f"{nombre}.py").write_text(codigo, encoding="utf-8")
    (tmp_path / "programa.py").write_text(cyberpi.programa(receta, ["Quieta", "Añil"], T), encoding="utf-8")
    (tmp_path / "prueba.py").write_text(
        "import sys\nsys.path.insert(0, sys.argv[1])\n"
        # En CPython, `time` está integrado y no se busca en la carpeta.
        "if sys.implementation.name == 'cpython':\n    import types\n    sys.modules['time'] = m = types.ModuleType('time')\n"
        "    exec(open(sys.argv[1] + '/time.py').read(), m.__dict__)\nimport cyberpi, event\n"
        f"cyberpi.teclas.extend({teclas!r})\nimport programa\n"
        "original = programa.tecla\n"
        "def tecla(t):\n    if not cyberpi.teclas:\n        raise SystemExit\n    return original(t)\n"
        "programa.tecla = tecla\nevent.inicio()\n", encoding="utf-8")
    ejecutable = [sys.executable, "-S"]
    if os.environ.get("EMML_MICROPYTHON"):
        ejecutable = [os.environ["EMML_MICROPYTHON"]]
    r = subprocess.run([*ejecutable, str(tmp_path / "prueba.py"), str(tmp_path)], capture_output=True, text=True, timeout=30)
    assert "ERROR" not in r.stdout and not r.stderr, r.stdout[-500:] + r.stderr
    return [x.split("|") for x in r.stdout.splitlines() if x.startswith("EMML|")]


def test_registro_en_una_placa_simulada(tmp_path):
    receta = cyberpi.leer_receta("acelerometro,volumen_placa,distancia:2,aire,gas")
    # Dos páginas de sensores, 10 filas de la primera clase, 10 de la segunda y reenvío de todo.
    lineas = _simular(tmp_path, receta, ["a", "a", "b", "down", "b", "right"])
    assert len({x[1] for x in lineas}) == 1
    fin = [i for i, x in enumerate(lineas) if x[2] == "FIN"]
    assert [lineas[i][3] for i in fin] == ["10", "20", "20"]
    reenvio = lineas[fin[1] + 1:fin[2]]
    assert [int(x[2]) for x in reenvio] == list(range(21))
    csv = medios.separar_por_clase("\n".join(x[3] for x in reenvio) + "\n")
    assert csv.cabecera == cyberpi.columnas(receta) and not csv.rechazadas
    assert {k: len(v) for k, v in csv.por_clase.items()} == {"Quieta": 10, "Anil": 10}
    fila = dict(zip(csv.cabecera, map(float, csv.por_clase["Quieta"][0].texto.split(","))))
    assert fila["acel_z_media"] == 9.81 and fila["acel_z_var"] == 0
    assert fila["acel_x_min"] == -1 and fila["acel_x_max"] == 1
    assert fila["acel_fuerza_media"] == 9.91
    assert (fila["distancia"], fila["distancia_2"]) == (184.13, 0)
    assert (fila["aire_temp"], fila["aire_humedad"], fila["gas"], fila["volumen_media"]) == (21, 42, 1, 12)


def test_un_sensor_que_falla_no_deja_grabar(tmp_path):
    assert _simular(tmp_path, {"distancia": 1, "luz": 1}, ["a"]) == []


def test_proyecto_de_mblock():
    codigo = cyberpi.programa({"luz": 1}, ["¿Sí?"], T)
    z = zipfile.ZipFile(io.BytesIO(cyberpi.proyecto(codigo)))
    estado = json.loads(z.read("mscratch.json"))["spritesState"]
    placa = next(x for x in estado.values() if x["deviceId"] == "cyberpi")
    assert placa["editorMode"] == "python" and placa["codes"]["python"] == codigo
    dibujos = {c["md5ext"] for o in json.loads(z.read("project.json"))["targets"] for c in o["costumes"]}
    assert dibujos | {"project.json", "mscratch.json", "mblock5"} == set(z.namelist())


def test_descargas(docente, base):
    info = docente.get(f"{base}/cyberpi").json()
    assert [x["id"] for x in info["sensores"]] == [s.id for s in cyberpi.SENSORES] and info["elegidos"] is None
    ruta = f"{base}/cyberpi/programa?sensores=luz,distancia:2&idioma=en"
    assert docente.get(ruta).json()["detail"]["error"] == "error.microbit_sin_clases"
    for c in ("Quieto", "Sí"):
        docente.post(f"{base}/clases", json={"nombre": c})
    r = docente.get(ruta)
    assert r.status_code == 200 and 'filename="Record_Movimientos.mblock"' in r.headers["content-disposition"]
    codigo = json.loads(zipfile.ZipFile(io.BytesIO(r.content)).read("mscratch.json"))["spritesState"]["emml-cyberpi"]["codes"]["python"]
    assert "CLASES = ('Quieto', 'Si')" in codigo and "'clase,distancia,distancia_2,luz'" in codigo and '"SENSORS"' in codigo
    r = docente.get(f"{base}/cyberpi/lector?idioma=en")
    assert r.status_code == 200 and 'lang="en"' in r.text and "Save CSV" in r.text
    for mal, codigo in (("programa?sensores=", 422), ("programa?sensores=luz:9", 422), ("otra", 404)):
        assert docente.get(f"{base}/cyberpi/{mal}").status_code == codigo, mal
    assert 'lang="es"' in docente.get(f"{base}/cyberpi/lector?idioma=%22%3E%3Cb").text
    # Con filas ya registradas, se proponen los mismos sensores.
    docente.post(f"{base}/importar", files={"archivo": ("c.csv", b"clase,distancia,distancia_2,luz\nQuieto,1.5,2,3\n", "text/csv")})
    assert docente.get(f"{base}/cyberpi").json()["elegidos"] == {"distancia": 2, "luz": 1}


def test_textos_en_todos_los_idiomas():
    textos = leer_textos(cyberpi.RECURSOS.parent)
    assert len(textos) == 9 and all(set(x) == set(textos["es"]) for x in textos.values())
    for idioma in textos:
        t = cyberpi.traductor(idioma)
        assert "{{" not in cyberpi.lector(idioma, t) and "cyberpi.lector_" not in cyberpi.lector(idioma, t)
        for clave in textos["es"]:
            if clave.startswith("cyberpi.pantalla_"):       # unos 21 caracteres por línea en la pantalla
                assert len(cyberpi.etiqueta_pantalla(t(clave))) <= 21, (idioma, clave)


def test_nombres_de_los_sensores_en_la_web():
    es = json.loads((RAIZ / "locales/es.json").read_text(encoding="utf-8"))
    for s in cyberpi.SENSORES:
        assert f"cyberpi.sensor.{s.id}" in es and f"cyberpi.grupo.{s.grupo}" in es
    assert str(cyberpi.MAX_COLUMNAS) in es["error.cyberpi_columnas"] and str(cyberpi.MAX_IGUALES) in es["cyberpi.cantidad"]
