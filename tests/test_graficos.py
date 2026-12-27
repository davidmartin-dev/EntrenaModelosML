"""Gráficos de los modelos (ADR 0027): dibujos, recorrido de una fila, qué parte decide y dibujos guardados."""

import io
import re
import wave
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from PIL import Image

from entrenamodelosml import cola, copias
from entrenamodelosml.graficos import Textos, cache, lienzo, numeros as gn, otros
from entrenamodelosml.modulos.comun import numeros as comun, portable
from entrenamodelosml.prediccion import _version
from test_cola import FRASES
from test_numeros import numeros  # noqa: F401 (fixture)
from test_pruebas import _entrenar, _proyecto

ES = Textos("es")


def _svg(texto: str) -> ET.Element:
    raiz = ET.fromstring(texto)
    assert raiz.tag.endswith("svg") and raiz[0].tag.endswith("title") and raiz[1].tag.endswith("desc")
    assert "nan" not in re.sub(r">[^<]*<", "><", texto)
    return raiz


def _dibujo(cliente, base, mid, tipo, **opciones):
    r = cliente.get(f"{base}/modelos/{mid}/graficos/{tipo}.svg", params=opciones)
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("image/svg+xml")
    _svg(r.text)
    return r


# --- Números ------------------------------------------------------------------------------------

@pytest.mark.parametrize("modulo, tipos", [("numeros_arbol", ["arbol", "mapa"]), ("numeros_bosque", ["bosque", "mapa"]),
                                           ("numeros_red", ["red", "mapa"]), ("numeros_vecinos", ["mapa"])])
def test_dibujos_de_numeros(app, docente, numeros, modulo, tipos):  # noqa: F811
    _, base = numeros
    m = _entrenar(app, docente, base, modulo)
    info = docente.get(f"{base}/modelos/{m['id']}/graficos").json()
    assert info["tipos"] == tipos and info["columnas"] == ["x", "y", "z"] and len(info["ejes"]) == 2
    assert [e["clase"] for e in info["ejemplos"]] == ["quieto", "andando"]
    for tipo in tipos:
        _dibujo(docente, base, m["id"], tipo)
    fila = info["ejemplos"][1]["valores"]
    r = docente.post(f"{base}/modelos/{m['id']}/recorrido", json={"valores": fila}).json()
    texto = ",".join(map(str, fila))
    probada = docente.post(f"{base}/probar", data={"modelos": str(m["id"]), "texto": texto}).json()["resultados"][0]["predicciones"][0]
    assert r["clase"] == probada["clase"] == 1
    assert r["probabilidades"] == pytest.approx(probada["probabilidades"], abs=1e-4)
    con_fila = _dibujo(docente, base, m["id"], "mapa", fila=texto).text
    assert "g-nuevo" in con_fila
    if modulo == "numeros_vecinos":
        assert len(r["vecinos"]) == 3 and con_fila.count('class="g-corte"') == 3
    if modulo == "numeros_red":
        c = r["cuenta"]
        assert sum(x["producto"] for x in c["sumandos"]) + c["resto"] + c["sesgo"] == pytest.approx(c["total"], abs=0.01)
        assert {k for capa in r["neuronas"] for k in capa}


def test_recorrido_del_arbol_senala_nodos_del_dibujo(app, docente, numeros):  # noqa: F811
    _, base = numeros
    m = _entrenar(app, docente, base, "numeros_arbol")
    dibujo = _dibujo(docente, base, m["id"], "arbol", niveles=5).text
    assert "15" in dibujo and "quieto" in dibujo and "andando" in dibujo
    for fila in ([0, 0, 9.8], [2, 1, 9]):
        r = docente.post(f"{base}/modelos/{m['id']}/recorrido", json={"valores": fila}).json()
        assert len(r["pasos"]) == len(r["caminos"][0]) - 1
        for i in r["caminos"][0]:
            assert f'data-nodo="{i}"' in dibujo
        for paso in r["pasos"]:
            assert (paso["valor"] <= paso["limite"]) == paso["si"]
    r = docente.post(f"{base}/modelos/{m['id']}/recorrido", json={"valores": [1, 2]})
    assert r.status_code == 422 and r.json()["detail"]["error"] == "error.columnas_distintas"
    assert docente.get(f"{base}/modelos/{m['id']}/graficos/red.svg").status_code == 404
    assert docente.get(f"{base}/modelos/{m['id']}/graficos/palabras.svg").status_code == 404


def _modelo(clase, parametros, X, y, clases, columnas):
    from pathlib import Path

    from entrenamodelosml.modulos import cargar_algoritmo, leer_manifiesto
    ruta = Path(comun.__file__).parents[1] / "integrados" / clase
    a = cargar_algoritmo(ruta, leer_manifiesto(ruta))
    media, escala = a.escalado(X)
    Xn = comun.normalizar(X, media, escala)
    c = a.crear(parametros, len(clases)).fit(Xn, y)
    info = {"algoritmo": clase, "clases": clases, "columnas": columnas, "clases_vistas": [int(v) for v in c.classes_], "parametros": parametros}
    info.update(a.guardar_extra(c, Xn, y))
    p = portable.modelo("numeros", clase, clases, comun.rasgos_vector(columnas, media, escala), a.cabeza(info, c), red=a.red(info, c))
    return gn.ModeloNumeros(p)


def _datos(n=120, columnas=6, clases=10):
    azar = np.random.default_rng(5)
    y = np.arange(n) % clases
    return azar.normal(0, 0.6, (n, columnas)) + azar.normal(0, 3, (clases, columnas))[y], y


PARAMETROS = {"numeros_arbol": {"profundidad": 12, "minimo_hoja": 1}, "numeros_bosque": {"arboles": 20, "profundidad": 8},
              "numeros_red": {"neuronas": 24, "capas": 2, "iteraciones": 80, "regularizacion": 1e-4}, "numeros_vecinos": {"vecinos": 4}}


@pytest.mark.parametrize("modulo", PARAMETROS)
def test_cuentas_por_lotes_iguales_al_motor_y_muchas_clases(modulo):
    X, y = _datos()
    clases = [f"Clase <{i}> & «larga de verdad»" for i in range(10)]
    m = _modelo(modulo, PARAMETROS[modulo], X, y, clases, [f"col {i}" for i in range(6)])
    prueba = np.random.default_rng(1).normal(0, 3, (200, 6))
    assert m.clases_de(prueba).tolist() == [int(np.argmax(m.motor.probabilidades(x.tolist()))) for x in prueba]
    datos = gn.Datos(X, y)
    for tipo in gn.disponibles(m):
        _svg(getattr(gn, tipo)(m, datos, ES))
        _svg(getattr(gn, tipo)(m, gn.Datos(np.zeros((0, 6)), np.zeros(0, int)), ES))   # sin filas en el proyecto
    if modulo in ("numeros_arbol", "numeros_bosque"):
        for niveles in gn.NIVELES:
            _svg(gn.arbol(m, datos, ES, niveles, detalle=True))
    # Con más clases que colores, las últimas comparten el gris y la leyenda lo dice.
    assert "otras clases" in gn.mapa(m, datos, ES)


def test_la_zona_de_cada_fila_es_la_respuesta_del_modelo():
    """Con más de dos medidas, el mapa no puede contradecir las filas que pinta."""
    X, y = _datos(60, 8, 3)
    m = _modelo("numeros_vecinos", {"vecinos": 3}, X, y, ["a", "b", "c"], [f"c{i}" for i in range(8)])
    fila = X[7]
    cx, cy = gn.elegir_ejes(m, gn.Datos(X, y))
    puntos = np.tile(fila, (1, 1))
    completa = gn._rellenar(puntos, np.vstack([X, fila]), np.r_[np.ones(60), 10], cx, cy, np.ptp(X[:, cx]), np.ptp(X[:, cy]))
    assert m.clases_de(completa)[0] == m.clases_de(fila[None])[0]


def test_cada_clase_tiene_su_forma_y_los_numeros_su_idioma():
    assert len({lienzo.forma(k, 0, 0, 5) for k in range(9)}) >= 8
    assert ES.numero(1234.5) == "1234" and ES.numero(0.5) == "0,5" and Textos("en").numero(0.5) == "0.5"
    assert ES.numero(-0.0) == "0" and ES.numero(1e-9) == "0" and ES.numero(0.00012) == "0,00012"
    assert Textos("xx").idioma == "es"


# --- Dibujos guardados ----------------------------------------------------------------------------

def test_se_guardan_mientras_no_cambian_modelo_opciones_ni_filas(app, docente, numeros):  # noqa: F811
    p, base = numeros
    m = _entrenar(app, docente, base, "numeros_arbol")
    carpeta = cola.carpeta_modelo(app.state.config, p["id"], m["id"])
    antes = _version(carpeta)
    uno = _dibujo(docente, base, m["id"], "arbol")
    assert uno.headers["x-grafico-guardado"] == "no"
    dos = _dibujo(docente, base, m["id"], "arbol")
    assert dos.headers["x-grafico-guardado"] == "si" and dos.text == uno.text
    # Los dibujos no hacen que el modelo parezca cambiado (se volvería a cargar) ni van en las copias.
    assert _version(carpeta) == antes
    assert not [r for _, r in copias._archivos(app.state.config) if "graficos" in r.parts]
    r = docente.get(f"{base}/modelos/{m['id']}/graficos/arbol.svg", headers={"If-None-Match": uno.headers["etag"]})
    assert r.status_code == 304 and not r.content
    for opciones in ({"niveles": 2}, {"idioma": "en"}, {"detalle": "true"}):
        assert _dibujo(docente, base, m["id"], "arbol", **opciones).headers["x-grafico-guardado"] == "no"
    # Al borrar una fila de las que están pintadas, el dibujo se rehace.
    clase = docente.get(f"{base}/clases").json()["clases"][0]["id"]
    ejemplo = docente.get(f"{base}/clases/{clase}/ejemplos").json()[0]["id"]
    assert docente.post(f"{base}/ejemplos/papelera", json={"ids": [ejemplo]}).status_code in (200, 204)
    assert _dibujo(docente, base, m["id"], "arbol").headers["x-grafico-guardado"] == "no"
    # La fila de quien prueba no se guarda.
    guardados = len(list((carpeta / "graficos").iterdir()))
    _dibujo(docente, base, m["id"], "mapa", fila="1,2,3")
    assert len(list((carpeta / "graficos").iterdir())) == guardados
    # Las filas añadidas después de entrenar no se pintan.
    texto = _dibujo(docente, base, m["id"], "arbol").text
    docente.post(f"{base}/clases/{clase}/frases", json={"texto": "50;50;50"})
    assert _dibujo(docente, base, m["id"], "arbol").text == texto
    docente.delete(f"{base}/modelos/{m['id']}")
    assert not carpeta.exists()


def test_limite_de_dibujos_guardados(tmp_path):
    for i in range(cache.MAX_ARCHIVOS + 5):
        cache.obtener(tmp_path, "mapa", {"i": i}, lambda: "<svg/>")
    assert len(list((tmp_path / "graficos").glob("*.svg"))) == cache.MAX_ARCHIVOS
    assert cache.obtener(tmp_path / "borrado", "mapa", {}, lambda: "<svg/>")[2] is False
    assert not (tmp_path / "borrado").exists()


# --- Texto, sonido e imagen --------------------------------------------------------------------------

def test_palabras_y_frase(app, docente):
    p = _proyecto(docente, "texto", "Frases")
    base = f"/api/proyectos/{p['id']}"
    for nombre, frases in FRASES.items():
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": frases})
    for modulo in ("texto_naive_bayes", "texto_regresion"):
        m = _entrenar(app, docente, base, modulo)
        assert docente.get(f"{base}/modelos/{m['id']}/graficos").json()["tipos"] == ["palabras"]
        dibujo = _dibujo(docente, base, m["id"], "palabras").text
        assert "hola" in dibujo and "adios" in dibujo
        r = docente.post(f"{base}/modelos/{m['id']}/explicar", data={"texto": "hola <b>amiga</b>"}).json()
        assert r["clase"] == 0 and len(r["caidas"]) == 2 and r["caidas"][0] > 0.05
        _svg(r["svg"])
    r = docente.post(f"{base}/modelos/{m['id']}/explicar", data={"texto": "  "})
    assert r.status_code == 422 and r.json()["detail"]["error"] == "error.pruebas_sin_entradas"
    assert docente.post(f"{base}/modelos/{m['id']}/recorrido", json={"valores": [1]}).status_code == 409


def _tono(frecuencia: int) -> bytes:
    """Medio segundo de silencio y medio de un tono, en .wav."""
    b = io.BytesIO()
    x = np.sin(2 * np.pi * frecuencia * np.arange(16000) / 16000) * (np.arange(16000) >= 8000)
    with wave.open(b, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes((x * 12000).astype("<i2").tobytes())
    return b.getvalue()


def test_sonidos(app, docente):
    p = _proyecto(docente, "audio", "Ruidos")
    base = f"/api/proyectos/{p['id']}"
    for nombre, tono in (("grave", 200), ("agudo", 3000)):
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        archivos = [("archivos", (f"{i}.wav", _tono(tono + 10 * i), "audio/wav")) for i in range(6)]
        assert docente.post(f"{base}/clases/{c['id']}/ejemplos", files=archivos).json()["anadidas"] == 6
    m = _entrenar(app, docente, base, "audio_mfcc")
    assert docente.get(f"{base}/modelos/{m['id']}/graficos").json()["tipos"] == ["sonidos"]
    assert "grabaciones: 6" in _dibujo(docente, base, m["id"], "sonidos").text
    archivo = {"archivo": ("x.wav", _tono(3000), "audio/wav")}
    r = docente.post(f"{base}/modelos/{m['id']}/explicar", files=archivo).json()
    assert r["clase"] == 1 and len(r["caidas"]) == otros.MOMENTOS
    _svg(r["svg"])
    r = docente.post(f"{base}/modelos/{m['id']}/explicar", files=archivo, data={"fragmento": 7})
    assert r.status_code == 422
    assert not list((app.state.config.datos / "tmp").glob("explicar-*"))


def test_partes_de_la_foto():
    """Un modelo que solo mira la esquina superior izquierda debe señalar esa casilla y ninguna más."""
    img = Image.new("RGB", (300, 200), "white")
    img.paste((255, 0, 0), (50, 0, 78, 28))   # esquina del cuadrado central

    def predecir(imagenes):
        rojo = [np.asarray(i)[:32, :32].astype(float)[..., 0].mean() - np.asarray(i)[:32, :32].astype(float)[..., 1].mean() for i in imagenes]
        return [[1 - min(r / 200, 1), min(r / 200, 1)] for r in rojo]

    r = otros.explicar_imagen(img, ["no", "rojo"], predecir, ES)
    assert r["clase"] == 1 and len(r["caidas"]) == otros.CASILLAS ** 2
    assert int(np.argmax(r["caidas"])) == 0 and max(r["caidas"][1:]) == 0
    raiz = _svg(r["svg"])
    assert [e.get("fill-opacity") for e in raiz.iter() if e.get("class") == "g-velo"] == ["0.00"] + ["0.80"] * (otros.CASILLAS ** 2 - 1)
    # La foto no viaja en el dibujo.
    assert "<image" not in r["svg"]


def test_un_proyecto_no_ve_los_dibujos_de_otro(app, docente, numeros, nuevo_cliente):  # noqa: F811
    _, base = numeros
    m = _entrenar(app, docente, base, "numeros_arbol")
    otro = _proyecto(docente, "numeros", "Otro")
    assert docente.get(f"/api/proyectos/{otro['id']}/modelos/{m['id']}/graficos/arbol.svg").status_code == 404
    c = nuevo_cliente()
    assert c.get(f"{base}/modelos/{m['id']}/graficos/arbol.svg").status_code == 401
    assert c.post(f"{base}/modelos/{m['id']}/explicar", data={"texto": "x"}).status_code == 401
