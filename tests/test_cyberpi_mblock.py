"""«CyberPi (mBlock)» (2.1, experimental): el programa mide, decide como el servidor y cabe en la placa."""

import ast
import io
import json
import os
import re
import subprocess
import sys
import zipfile

import numpy as np
import pytest
from test_administracion import _subir
from test_cyberpi import SIMULADA
from test_experimentales import RAIZ, _zip
from test_numeros import ALGORITMOS
from test_pruebas import _entrenar, _proyecto

from entrenamodelosml import cyberpi, exportadores
from entrenamodelosml.textos import leer_textos

RECETA = {"acelerometro": 1, "distancia": 2, "luz": 1}
COLUMNAS = cyberpi.columnas(RECETA)
CLASES = ("Tapado", 'Añil "a"', "猫")

# Cada segundo cambian los sensores y la prueba acaba a los 12.
PLACA = SIMULADA | {
    "cyberpi": SIMULADA["cyberpi"] + '''
import time
def get_acc(eje):
    s = time.ms[0] // 1000
    n[0] += 1
    return (9.81 if eje == "z" else 0) + (s % 3) * (1.37 if n[0] % 7 < 3 else -0.91)
luces = []
class led:
    on = staticmethod(lambda r, g, b: luces.append((r, g, b)))
''',
    "mbuild": '''
import time
class ranging_sensor:
    @staticmethod
    def get(i):
        s = time.ms[0] // 1000
        if s > 12:
            raise SystemExit
        return (s * 37.413) % 200 if i == 1 else 0
class light_sensor:
    get = staticmethod(lambda i: (time.ms[0] // 1000 * 23.57) % 100)
''',
}


def _csv(por_clase=20, ruido=1.0):
    azar = np.random.default_rng(3)
    s = [",".join(["clase", *COLUMNAS])]
    for c in range(3):
        for _ in range(por_clase):
            fila = azar.normal([c] * (len(COLUMNAS) - 3) + [20 + 70 * c, 0, 90 - 35 * c], ruido * np.array([1] * 14 + [25, 0, 12]))
            s.append(",".join([f"c{c}", *(f"{v:.2f}" for v in fila)]))
    return "\n".join(s)


@pytest.fixture
def base(app, admin, docente):
    r = _subir(admin, _zip("cyberpi_mblock"))
    assert r.status_code == 201, r.text
    p = _proyecto(docente, "numeros", "Mi placa")
    return f"/api/proyectos/{p['id']}"


def _importar(docente, base, texto):
    r = docente.post(f"{base}/importar", files={"archivo": ("m.csv", texto.encode(), "text/csv")})
    assert r.status_code == 201, r.text


def _programa(r) -> str:
    assert r.status_code == 200, r.text
    estado = json.loads(zipfile.ZipFile(io.BytesIO(r.content)).read("mscratch.json"))
    return estado["spritesState"]["emml-cyberpi"]["codes"]["python"]


def _ejecutar(tmp_path, codigo):
    """Los mensajes del programa en una placa simulada y las luces que ha encendido."""
    for nombre, texto in PLACA.items():
        (tmp_path / f"{nombre}.py").write_text(texto, encoding="utf-8")
    (tmp_path / "programa.py").write_text(codigo, encoding="utf-8")
    (tmp_path / "prueba.py").write_text(
        "import sys\nsys.path.insert(0, sys.argv[1])\n"
        "if sys.implementation.name == 'cpython':\n    import types\n    sys.modules['time'] = m = types.ModuleType('time')\n"
        "    exec(open(sys.argv[1] + '/time.py').read(), m.__dict__)\nimport cyberpi, event, programa\n"
        "original = programa.probabilidades\n"
        "def probabilidades(fila):\n    p = original(fila)\n    print('P', ' '.join('%.7f' % v for v in p))\n    return p\n"
        "programa.probabilidades = probabilidades\n"
        "try:\n    event.inicio()\nexcept SystemExit:\n    print('LUCES', cyberpi.luces)\n", encoding="utf-8")
    ejecutable = [os.environ["EMML_MICROPYTHON"]] if os.environ.get("EMML_MICROPYTHON") else [sys.executable, "-S"]
    r = subprocess.run([*ejecutable, str(tmp_path / "prueba.py"), str(tmp_path)], capture_output=True, text=True, timeout=60)
    assert "ERROR" not in r.stdout and not r.stderr, r.stdout[-1500:] + r.stderr
    lineas = r.stdout.splitlines()
    return [x.split("|") for x in lineas if x.startswith("EMML|")], \
        np.array([[float(v) for v in x.split()[1:]] for x in lineas if x.startswith("P ")]), ast.literal_eval(lineas[-1][6:])


@pytest.mark.parametrize("modulo", ALGORITMOS)
def test_la_placa_decide_como_el_servidor(app, docente, base, modulo, tmp_path):
    _importar(docente, base, _csv())
    for c, nombre in zip(docente.get(f"{base}/clases").json()["clases"], CLASES):
        assert docente.patch(f"{base}/clases/{c['id']}", json={"nombre": nombre}).status_code == 200
    m = _entrenar(app, docente, base, modulo)
    d = {x["destino"]: x for x in docente.get(f"{base}/modelos/{m['id']}/descargas").json()["destinos"]}["cyberpi"]
    assert d["experimental"] and d["extension"] == "mblock" and d["tiene_instrucciones"]
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/cyberpi?idioma=en")
    assert 'filename="cyberpi-mi_placa.mblock"' in r.headers["content-disposition"]
    codigo = _programa(r)
    ast.parse(codigo)
    assert "{{" not in codigo and cyberpi.codigo_medida(RECETA).rstrip() in codigo
    assert codigo.index("def al_empezar") < codigo.index("def medir")
    mensajes, p, luces = _ejecutar(tmp_path, codigo)
    # Cada fila es un bloque con su cabecera: el lector puede conectarse tarde.
    assert [x[2] for x in mensajes] == ["0", "1"] * len(p) and len({x[1] for x in mensajes}) == len(p) >= 10
    assert {x[3] for x in mensajes[::2]} == {",".join(["clase", *COLUMNAS])}
    filas = [x[3].split(",", 1) for x in mensajes[1::2]]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(f for _, f in filas)}).json()
    servidor = np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])
    assert np.abs(p - servidor).max() < 1e-4
    clases = ast.literal_eval(re.search(r"^CLASES = (.*)$", codigo, re.M).group(1))
    assert sorted(clases) == ["3", "Anil a", "Tapado"] and [c for c, _ in filas] == [clases[i] for i in p.argmax(1)]
    seguras = [i if v >= 0.595 else -1 for i, v in zip(p.argmax(1), p.max(1))]
    assert len(luces) == 1 + sum(a != b for a, b in zip(seguras, seguras[1:]))


def test_columnas_de_otro_origen(app, docente, base):
    _importar(docente, base, "clase,x,y\n" + "\n".join(f"{c},{i + 5 * (c == 'b')},{i}" for c in "ab" for i in range(6)))
    m = _entrenar(app, docente, base, "numeros_arbol")
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/cyberpi")
    assert r.status_code == 422 and "CyberPi" in r.text


def test_tamano(app, docente, base, tmp_path):
    """Un bosque de los mayores que se entrenan en clase cabe; demasiadas filas de «Vecinos», no."""
    _importar(docente, base, _csv(150, 6.0))
    m = _entrenar(app, docente, base, "numeros_bosque")
    codigo = _programa(docente.get(f"{base}/modelos/{m['id']}/descargar/cyberpi"))
    assert codigo.count("\n") < 400 and len(codigo.encode()) <= 60 * 1024
    _ejecutar(tmp_path, codigo)
    _importar(docente, base, _csv(200, 7.0))
    m = _entrenar(app, docente, base, "numeros_vecinos")
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/cyberpi")
    assert r.status_code == 422 and "60 KB" in r.text


def test_empates_en_los_limites():
    """Una medida justo en el límite de una pregunta va por el mismo lado que en el servidor."""
    from entrenamodelosml.modulos.comun.numeros import normalizar

    exportador = exportadores.cargar(RAIZ / "cyberpi_mblock", exportadores.leer_manifiesto(RAIZ / "cyberpi_mblock"))
    clase = sys.modules[type(exportador).__module__].ModuloCompacto
    azar = np.random.default_rng(1)
    media, escala = azar.normal(0, 300, 40).astype(np.float32), azar.uniform(0.01, 200, 40).astype(np.float32)
    modulo = object.__new__(clase)
    modulo.m = {"rasgos": {"media": media, "escala": escala}}
    rasgo = azar.integers(0, 40, 3000)
    n = azar.integers(-30000, 30000, 3000)
    umbral = normalizar(n / 100, media[rasgo], escala[rasgo])
    limite = modulo.centesimas(rasgo, umbral)
    for d in range(-3, 4):
        servidor = normalizar((n + d) / 100, media[rasgo], escala[rasgo]) <= umbral
        assert (((n + d) <= limite) == servidor).all()


def test_textos_de_la_pantalla():
    m = exportadores.leer_manifiesto(RAIZ / "cyberpi_mblock")
    assert m["experimental"] and m["destinos"] == ["cyberpi"]
    for idioma, textos in leer_textos(RAIZ / "cyberpi_mblock").items():
        for clave, texto in textos.items():
            if clave.startswith("pantalla_"):       # unos 21 caracteres por línea en la pantalla
                assert len(cyberpi.etiqueta_pantalla(texto)) <= 21, (idioma, clave)
            elif clave not in ("saber_mas", "descripcion"):     # van en comentarios de una línea
                assert "\n" not in texto, (idioma, clave)
