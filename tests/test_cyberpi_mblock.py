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


def _descargar_bloques(docente, base, m, idioma="es"):
    r = docente.get(f"{base}/modelos/{m['id']}/descargar/cyberpi",
                    params={"idioma": idioma, "opciones": json.dumps({"formato": "bloques"})})
    assert r.status_code == 200, r.text
    assert 'filename="cyberpi-mi_placa-bloques.zip"' in r.headers["content-disposition"]
    z = zipfile.ZipFile(io.BytesIO(r.content))
    return {n.split("/", 1)[1]: z.read(n) for n in z.namelist()}


def _info(mext: bytes) -> dict:
    js = zipfile.ZipFile(io.BytesIO(mext)).read("index.js").decode()
    return json.loads(js.split("var INFO = ", 1)[1].split(";\n  function Extension", 1)[0])


def _traducir(mext: bytes, mblock: bytes) -> str:
    """El Python que haría mBlock con los bloques del proyecto y el código de la extensión."""
    info = _info(mext)
    codigos = {f"{info['id']}.{b['opcode']}": b["codes"]["python"] for b in info["categories"][0]["blocks"]}
    placa = next(x for x in json.loads(zipfile.ZipFile(io.BytesIO(mblock)).read("project.json"))["targets"]
                 if x.get("deviceId") == "cyberpi")
    assert placa["loadedExtIds"] == [info["id"]] and placa["editorMode"] == "block"
    lib = []

    def pila(id_, sangria):
        s = []
        while id_:
            b = placa["blocks"][id_]
            if b["opcode"] == "control_forever":
                s += [f"{sangria}while True:", *pila(b["inputs"]["SUBSTACK"][1], sangria + "    ")]
            else:
                c = codigos[b["opcode"]]
                lib.append(c.get("sections", {}).get("lib", ""))
                s.append(sangria + re.sub(r"\{(\w+)\}", lambda m, b=b: json.dumps(b["inputs"][m.group(1)][1][1]), c["code"]))
            id_ = b["next"]
        return s

    inicio = next(b for b in placa["blocks"].values() if b["opcode"] == "cyberpi.cyberpi_when_launch")
    cuerpo = pila(inicio["next"], "    ")
    return "\n".join(["import event, cyberpi", *filter(None, lib), "@event.start", "def on_start():", *cuerpo]) + "\n"


@pytest.mark.parametrize("modulo", ALGORITMOS)
def test_los_bloques_deciden_como_el_servidor(app, docente, base, modulo, tmp_path):
    _importar(docente, base, _csv())
    for c, nombre in zip(docente.get(f"{base}/clases").json()["clases"], CLASES):
        docente.patch(f"{base}/clases/{c['id']}", json={"nombre": nombre})
    m = _entrenar(app, docente, base, modulo)
    archivos = _descargar_bloques(docente, base, m)
    assert set(archivos) == {"emml_modelo.mext", "modelo.txt", "ejemplo.mblock", "LEEME.md"}
    assert re.fullmatch(rb"EMML1[A-Za-z0-9+/]+=*", archivos["modelo.txt"])        # nada que mBlock tenga que escapar
    leeme = archivos["LEEME.md"].decode()
    assert "`Tapado`" in leeme and "`acel_x_media`" in leeme and "{" not in leeme
    codigo = _traducir(archivos["emml_modelo.mext"], archivos["ejemplo.mblock"])
    # Los demás bloques, después de cada medida.
    codigo = codigo.replace("        emml_mostrar()\n", """        emml_mostrar()
        p = emml_clase()
        assert emml_es(p) and emml_es(" " + p.lower()) and not emml_es("otra")
        assert emml_empieza(p) == (p != emml__anterior)
        assert emml_porcentaje("TAPADO") == round(100 * emml__probabilidades[emml_CLASES.index("Tapado")])
        assert emml_valor("distancia") == emml__fila[14] and emml_valor("nada") == 0
        assert emml_porcentaje('A\\u00f1il "a"') == emml_porcentaje("anil a")
        assert (emml_seguridad() < 60) == emml_es("?") == (p == "?")
""") + "def probabilidades(f):\n    return []\n"        # la que cambia `_ejecutar`
    codigo = codigo.replace("    p = emml_probabilidades(emml__fila)\n",
                            "    p = emml_probabilidades(emml__fila)\n    print('P', ' '.join('%.7f' % v for v in p))\n")
    mensajes, p, _ = _ejecutar(tmp_path, codigo)
    filas = [x[3].split(",", 1) for x in mensajes[1::2]]
    assert len(filas) == len(p) >= 10 and mensajes[0][3] == ",".join(["clase", *COLUMNAS])
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": "\n".join(f for _, f in filas)}).json()
    servidor = np.array([x["predicciones"][0]["probabilidades"] for x in r["resultados"]])
    assert np.abs(p - servidor).max() < 1e-4


def test_extension(app, docente, base):
    """Es la misma para todos los modelos y tiene lo que piden mBlock y su creador de extensiones."""
    _importar(docente, base, _csv(8))
    una = _descargar_bloques(docente, base, _entrenar(app, docente, base, "numeros_arbol"))["emml_modelo.mext"]
    otra = _descargar_bloques(docente, base, _entrenar(app, docente, base, "numeros_red"))["emml_modelo.mext"]
    leer = lambda x: {n: zipfile.ZipFile(io.BytesIO(x)).read(n) for n in zipfile.ZipFile(io.BytesIO(x)).namelist()}  # noqa: E731
    assert leer(una) == leer(otra)
    archivos, info = leer(una), _info(una)
    creador = json.loads(archivos["data.bak/block.json"])
    assert [b["opcode"] for b in creador] == [b["opcode"] for b in info["categories"][0]["blocks"]]
    for b, c in zip(info["categories"][0]["blocks"], creador):
        texto = info["translationMap"]["es"][b["opcode"]]
        assert re.findall(r"\[(\w+)\]", texto) == list(b["arguments"]) == [a["name"] for a in c.get("args", [])]
        assert set(re.findall(r"\{(\w+)\}", b["codes"]["python"]["code"])) == set(b["arguments"])
        assert "[" not in c["name"].replace("@[String]", "").replace("@[Number]", "")
    # mBlock trata las llaves y estas marcas como plantillas: no pueden salir en el código.
    lib = creador[0]["codes"]["python"]["lib"]
    assert not re.search(r"[{}`]|###|#\$\$|<%", lib) and "#" not in lib
    ast.parse(lib)
    globales = {n.name for n in ast.parse(lib).body if isinstance(n, ast.FunctionDef)}
    assert all(x.startswith("emml_") for x in globales)
    js = _descargar_bloques(docente, base, docente.get(f"{base}/modelos").json()[0], "de")["emml_modelo.mext"]
    assert _info(js)["translationMap"]["es"] == info["translationMap"]["es"]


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
            elif clave not in ("saber_mas", "descripcion", "bloques.leeme"):     # van en comentarios de una línea
                assert "\n" not in texto, (idioma, clave)


FICHAS = {"1": {"acelerometro": 1}, "2": {"distancia": 1, "luz": 1}, "3": {"luz": 1, "suelo": 1}, "4": {"camara": 1}}


@pytest.mark.parametrize("carpeta, idioma", [("docs/actividades/cyberpi", "es"), ("docs/en/activities/cyberpi", "en")])
@pytest.mark.parametrize("numero", FICHAS)
def test_programas_de_las_actividades(app, docente, base, tmp_path, carpeta, idioma, numero):
    """El Python de cada ficha funciona en el programa exportado, con sus clases, y los bloques existen."""
    ficha = next((RAIZ.parent / carpeta).glob(f"{numero}-*.md")).read_text(encoding="utf-8")
    clases = re.findall(r"^\| \*\*(.+?)\*\* \|", ficha, re.M)
    columnas = cyberpi.columnas(cyberpi.leer_receta(",".join(FICHAS[numero])))
    azar = np.random.default_rng(1)
    filas = [",".join([c, *(f"{v:.2f}" for v in azar.normal(30 * i, 3, len(columnas)))]) for i, c in enumerate(clases) for _ in range(6)]
    _importar(docente, base, "\n".join([",".join(["clase", *columnas]), *filas]))
    m = _entrenar(app, docente, base, "numeros_arbol")
    codigo = _programa(docente.get(f"{base}/modelos/{m['id']}/descargar/cyberpi"))
    propio = re.search(r"```python\n(.*?)```", ficha, re.S).group(1)
    a, b = codigo.index("def al_empezar"), codigo.index("# ======== ", codigo.index("def en_cada_medida"))
    codigo = codigo[:a] + propio + "\n\n" + codigo[b:]
    programa = ast.literal_eval(re.search(r"^CLASES = (.*)$", codigo, re.M).group(1))
    assert set(re.findall(r'clase == "(.+?)"', propio)) <= set(programa) and len(programa) == len(clases)
    codigo += "\n\ndef prueba():\n    for c in CLASES + ('?',):\n        al_empezar(c)\n" \
              "        en_cada_medida(c, 90, dict((x, 1.5) for x in COLUMNAS))\nprueba()\n"
    for nombre, texto in PLACA.items():
        (tmp_path / f"{nombre}.py").write_text(texto, encoding="utf-8")
    (tmp_path / "programa.py").write_text(codigo, encoding="utf-8")
    r = subprocess.run([sys.executable, "-c", "import programa"], cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    # Los bloques de la extensión que usa la ficha, con sus nombres exactos.
    textos = leer_textos(RAIZ / "cyberpi_mblock")[idioma]
    vacio = lambda x: re.sub(r"\[.*?\]", "[]", x).strip()  # noqa: E731
    bloques = {vacio(v) for k, v in textos.items() if k.startswith("bloque.")}
    pseudo = re.search(r"```text\n(.*?)```", ficha, re.S)
    if pseudo:
        lineas = [vacio(x) for x in pseudo.group(1).splitlines()]
        assert vacio(textos["bloque.usar"]) in lineas and textos["bloque.medir"] in lineas and textos["bloque.mostrar"] in lineas
        assert all(vacio(x) in bloques for x in re.findall(r"<(.+?)>", pseudo.group(1)))
    else:
        assert numero == "4"
