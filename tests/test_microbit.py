"""micro:bit V2 (2.1, experimental): recetas de sensores, proyectos de MakeCode y CSV con columna «clase»."""

import json
import lzma
import re

import pytest

from entrenamodelosml import medios, microbit
from test_pruebas import _proyecto

TODOS = [x.id for x in microbit.SENSORES]
UNA_PLACA = [x.id for x in microbit.SENSORES if not x.solo_radio]


def _t(clave):
    return clave


@pytest.fixture
def base(app, docente):
    p = _proyecto(docente, "numeros", "Movimientos")
    return f"/api/proyectos/{p['id']}"


def _clases(docente, base):
    return {c["nombre"]: c["num_ejemplos"] for c in docente.get(f"{base}/clases").json()["clases"]}


def _importar(docente, base, texto, nombre="microbit.csv"):
    return docente.post(f"{base}/importar", files={"archivo": (nombre, texto.encode(), "text/csv")})


# --- CSV con columna «clase» -------------------------------------------------------------

def test_separar_por_clase():
    # Cabecera repetida, fila cortada por el principio, fila vacía y nombre entre comillas.
    r = medios.separar_por_clase('5,2\r\nclase,luz,logo\nquieto,1,0\n,,\nclase,luz,logo\n"a, b",2,1\nquieto,x,1\nquieto,3\n')
    assert r.cabecera == ["luz", "logo"]
    assert {k: [f.texto for f in v] for k, v in r.por_clase.items()} == {"quieto": ["1,0"], "a, b": ["2,1"]}
    assert [x for x, _ in r.rechazadas] == ["5,2", "quieto,x,1", "quieto,3"]
    # Hoja de cálculo en castellano, con la clase al final.
    r = medios.separar_por_clase("x;y;Clase\n1,5;2;Sí, claro\n")
    assert r.cabecera == ["x", "y"] and r.por_clase["Sí, claro"][0].texto == "1.5,2"
    assert medios.separar_por_clase("x;y\n1;2\n") is None
    assert medios.separar_por_clase("") is None
    # Si el proyecto ya tiene una columna de números con ese nombre, sigue siendo de números.
    assert medios.separar_por_clase("clase,x\n1,2\n", ["clase", "x"]) is None


def test_importar_csv_reparte_por_clases(docente, base):
    docente.post(f"{base}/clases", json={"nombre": "¡Dormír!"})
    docente.post(f"{base}/clases", json={"nombre": "睡"})
    r = _importar(docente, base, "clase,luz,logo\ndormir,1,0\n2,7,0\nAndando,2,0\nAndando,2,0\nandando,3,1\n")
    assert r.status_code == 201, r.text
    r = r.json()
    # La placa escribe «Dormir» y «2» (sin tildes, signos ni caracteres que no caben en su pantalla).
    assert r["anadidas"] == 4 and r["duplicadas"] == 1 and r["clases_creadas"] == ["Andando"]
    assert _clases(docente, base) == {"¡Dormír!": 1, "睡": 1, "Andando": 2}
    assert docente.get(base).json()["columnas"] == ["luz", "logo"]
    # Otro número de columnas: un solo error y ninguna clase nueva.
    r = _importar(docente, base, "clase,x\nOtra,1\n")
    assert r.status_code == 422 and r.json()["detail"]["error"] == "error.columnas_distintas"
    assert "Otra" not in _clases(docente, base)


def test_importar_csv_sin_clase_y_pegado(docente, base):
    r = _importar(docente, base, "x,y\n1,2\n")
    assert r.status_code == 422 and r.json()["detail"]["error"] == "error.csv_sin_clase"
    assert docente.get(base).json()["columnas"] in (None, [])
    # Pegar o subir el CSV dentro de una clase también reparte las filas.
    c = docente.post(f"{base}/clases", json={"nombre": "a"}).json()["id"]
    r = docente.post(f"{base}/clases/{c}/frases", json={"texto": "clase,x\na,1\nb,2"}).json()
    assert r["anadidas"] == 2 and r["clases_creadas"] == ["b"]
    archivo = ("archivos", ("m.csv", b"clase,x\nb,5\n", "text/csv"))
    assert docente.post(f"{base}/clases/{c}/ejemplos", files=[archivo]).json()["anadidas"] == 1
    assert _clases(docente, base) == {"a": 1, "b": 2}
    r = docente.post(f"{base}/clases/{c}/frases", json={"texto": "clase,x,y\na,1,2"}).json()
    assert r["anadidas"] == 0 and r["rechazadas"][0]["motivo"] == "error.columnas_distintas"


# --- Recetas y programas -----------------------------------------------------------------

def test_recetas():
    assert microbit.columnas(["logo", "luz"]) == ["luz", "logo"]      # el orden no depende de cómo se pidan
    todas = microbit.columnas(TODOS)
    assert len(todas) == len(set(todas)) <= microbit.MAX_COLUMNAS
    for ids in (TODOS, UNA_PLACA, ["luz"], ["acelerometro", "logo"]):
        assert microbit.sensores_de(microbit.columnas(ids)) == ids
    assert microbit.sensores_de(["x", "y"]) is None and microbit.sensores_de(None) is None
    for mal in ([], ["luz", "gps"]):
        with pytest.raises(microbit.ErrorReceta):
            microbit.ordenar(mal)


def test_etiquetas_de_clase():
    assert microbit.etiquetas(["Sueño", "sueno", "睡", "¿Qué, tal?", "Straße"]) == \
        ["Sueno", "sueno 2", "3", "Que tal", "Strasse"]


@pytest.mark.parametrize("sensor", TODOS)
def test_cada_sensor_mide_sus_columnas(sensor):
    """El código de la placa añade a la fila tantos números como columnas declara la receta."""
    codigo = microbit.codigo_medida([sensor])
    assert "//#" not in codigo and codigo.count("{") == codigo.count("}")
    por_bucle = 4 * len(re.findall(r"for \(let a of r[xyz]\) fila\.push\(a\)", codigo))
    sueltas = len(re.findall(r"^\s*fila\.push\(", codigo, re.M))
    assert por_bucle + sueltas == len(microbit.POR_ID[sensor].columnas)


@pytest.mark.parametrize("papel", microbit.PAPELES)
def test_proyecto_makecode(papel):
    nombre = "Medir «ñu»"
    ids = UNA_PLACA if papel == "registro" else TODOS
    archivos = microbit.proyecto(papel, ids, ['a"b', "Sí"], 7, nombre, _t)
    config = json.loads(archivos["pxt.json"])
    assert config["files"][-1] == "main.ts" and set(config["files"]) | {"pxt.json"} == set(archivos)
    assert ("datalogger" in config["dependencies"]) == (papel != "emisora")
    assert ("radio" in config["dependencies"]) == (papel != "registro")
    assert not any("{{" in x for x in archivos.values())
    datos = json.loads(lzma.decompress(microbit.empaquetar(archivos, nombre), format=lzma.FORMAT_ALONE))
    assert datos["meta"]["cloudId"] == "pxt/microbit" and datos["meta"]["name"] == nombre
    assert json.loads(datos["source"]) == archivos


def test_descargar_programas(docente, base):
    info = docente.get(f"{base}/microbit").json()
    assert [x["id"] for x in info["sensores"]] == TODOS and info["elegidos"] is None and 1 <= info["radio"] <= 255
    ruta = f"{base}/microbit/registro?sensores=luz,logo&idioma=en"
    assert docente.get(ruta).json()["detail"]["error"] == "error.microbit_sin_clases"
    for c in ("Quieto", "Sí"):
        docente.post(f"{base}/clases", json={"nombre": c})
    r = docente.get(ruta)
    assert r.status_code == 200 and 'filename="Record_Movimientos.mkcd"' in r.headers["content-disposition"]
    fuente = json.loads(json.loads(lzma.decompress(r.content, format=lzma.FORMAT_ALONE))["source"])
    assert '["clase", "luz", "logo"]' in fuente["registro.ts"]
    assert '["Quieto", "Si"]' in fuente["registro.ts"] and "record data" in fuente["programa.ts"]
    for mal, codigo in (("registro?sensores=", 422), ("registro?sensores=botones", 422), ("otra?sensores=luz", 404),
                        ("emisora?sensores=luz&radio=300", 422)):
        assert docente.get(f"{base}/microbit/{mal}").status_code == codigo, mal
    # Con filas ya registradas, se proponen los mismos sensores.
    _importar(docente, base, "clase,luz,logo\nQuieto,1,0\n")
    assert docente.get(f"{base}/microbit").json()["elegidos"] == ["luz", "logo"]


def test_solo_proyectos_de_numeros(docente):
    p = _proyecto(docente, "texto", "Frases")
    assert docente.get(f"/api/proyectos/{p['id']}/microbit").status_code == 409


def test_textos_en_todos_los_idiomas():
    from entrenamodelosml.textos import leer_textos

    textos = leer_textos(microbit.RECURSOS.parent)
    assert len(textos) == 9 and all(set(x) == set(textos["es"]) for x in textos.values())
