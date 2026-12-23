"""Sección de Pruebas (fase 5): probar uno o dos modelos con texto, archivos y grabaciones."""

import importlib.util
import time

import pytest

from entrenamodelosml import cola
from entrenamodelosml.modelos import Modulo
from entrenamodelosml.prediccion import ErrorPrediccion, Predictor
from test_cola import FRASES
from test_ejemplos import png, sonido


def _proyecto(docente, tipo, nombre="P"):
    g = docente.post("/api/grupos", json={"nombre": f"G {nombre}"}).json()
    return docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": nombre, "clave": "clave1234", "tipo": tipo}).json()


def _entrenar(app, cliente, base, modulo, parametros=None):
    t = cliente.post(f"{base}/entrenar", json={"modulo_id": modulo, "parametros": parametros or {"validacion": "0"}}).json()
    cola.procesar_pendientes(app.state.config)
    estado = cliente.get(f"/api/trabajos/{t['id']}").json()
    assert estado["estado"] == "terminado", estado["mensaje"]
    return next(m for m in cliente.get(f"{base}/modelos").json() if m["trabajo_id"] == t["id"])


@pytest.fixture
def texto(app, docente):
    p = _proyecto(docente, "texto", "Frases")
    base = f"/api/proyectos/{p['id']}"
    for nombre, frases in FRASES.items():
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": frases})
    nb = _entrenar(app, docente, base, "texto_naive_bayes")
    rl = _entrenar(app, docente, base, "texto_regresion")
    return p, base, nb, rl


def test_lista_de_modelos_para_probar(docente, texto):
    _, base, nb, rl = texto
    r = docente.get(f"{base}/pruebas").json()
    assert [m["id"] for m in r["modelos"]] == [rl["id"], nb["id"]]  # el más reciente primero
    assert all(m["disponible"] and m["clases"] == ["saludos", "despedidas"] for m in r["modelos"])
    assert r["max_modelos"] == 2 and ".txt" in r["extensiones"]


def test_probar_texto_escrito_y_comparar_dos_modelos(docente, texto):
    _, base, nb, rl = texto
    r = docente.post(f"{base}/probar", data={"modelos": f"{nb['id']},{rl['id']}", "texto": "hola buenos días\n\nhasta luego"})
    assert r.status_code == 200, r.text
    datos = r.json()
    assert [m["id"] for m in datos["modelos"]] == [nb["id"], rl["id"]]
    assert all("error" not in m and m["milisegundos"] >= 0 for m in datos["modelos"])
    assert [x["entrada"]["texto"] for x in datos["resultados"]] == ["hola buenos días", "hasta luego"]
    for resultado, esperada in zip(datos["resultados"], [0, 1]):
        assert len(resultado["predicciones"]) == 2
        for pred in resultado["predicciones"]:
            assert pred["clase"] == esperada
            assert abs(sum(pred["probabilidades"]) - 1) < 1e-6


def test_probar_archivo_de_texto_y_alumnado(app, nuevo_cliente, texto):
    p, base, nb, _ = texto
    alumno = nuevo_cliente()
    assert alumno.post("/api/sesion/proyecto", json={"nombre": p["nombre"], "clave": "clave1234"}).status_code == 200
    archivos = [("archivos", ("frases.txt", "adiós\nhola qué tal\n".encode(), "text/plain")),
                ("archivos", ("foto.png", png(), "image/png"))]
    r = alumno.post(f"{base}/probar", data={"modelos": str(nb["id"])}, files=archivos).json()
    assert [(x["entrada"]["texto"], x["entrada"]["archivo"]) for x in r["resultados"]] == [("adiós", 0), ("hola qué tal", 0)]
    assert [x["predicciones"][0]["clase"] for x in r["resultados"]] == [1, 0]
    assert r["rechazadas"] == [{"nombre": "foto.png", "error": "error.tipo_de_archivo"}]
    # Probar no añade ejemplos al proyecto ni deja archivos temporales.
    assert sum(c["num_ejemplos"] for c in alumno.get(f"{base}/clases").json()["clases"]) == 12
    assert not list((app.state.config.datos / "tmp").iterdir())


def test_errores_al_probar(app, docente, texto):
    p, base, nb, rl = texto
    assert docente.post(f"{base}/probar", data={"modelos": str(nb["id"])}).json()["detail"]["error"] == "error.pruebas_sin_entradas"
    r = docente.post(f"{base}/probar", data={"modelos": f"{nb['id']},{rl['id']},999", "texto": "hola"})
    assert r.status_code == 422 and r.json()["detail"]["error"] == "error.pruebas_numero_modelos"
    assert docente.post(f"{base}/probar", data={"modelos": "999", "texto": "hola"}).status_code == 404
    assert docente.post(f"{base}/probar", data={"modelos": "a,b", "texto": "hola"}).status_code == 422
    # Un modelo de otro proyecto no se puede usar.
    otro = _proyecto(docente, "texto", "Otro")
    assert docente.post(f"/api/proyectos/{otro['id']}/probar", data={"modelos": str(nb["id"]), "texto": "hola"}).status_code == 404
    # Límite de entradas por prueba.
    app.state.config.pruebas_max_entradas = 3
    r = docente.post(f"{base}/probar", data={"modelos": str(nb["id"]), "texto": "a\nb\nc\nd\ne"}).json()
    assert len(r["resultados"]) == 3 and r["recortadas"]
    # Si el módulo ya no está instalado, el modelo aparece como no disponible.
    with app.state.fabrica() as s:
        s.get(Modulo, "texto_regresion").ruta = "/no/existe"
        s.commit()
    modelos = {m["id"]: m for m in docente.get(f"{base}/pruebas").json()["modelos"]}
    assert not modelos[rl["id"]]["disponible"] and modelos[nb["id"]]["disponible"]
    r = docente.post(f"{base}/probar", data={"modelos": str(rl["id"]), "texto": "hola"})
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.pruebas_modulo_no_disponible"


def test_probar_audio_por_segundos(app, docente):
    p = _proyecto(docente, "audio", "Sonidos")
    base = f"/api/proyectos/{p['id']}"
    import subprocess

    def tono(f):
        return subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f={f}:d=6",
                               "-ar", "16000", "-ac", "1", "-f", "wav", "pipe:1"], capture_output=True, check=True).stdout

    for nombre, f in (("grave", 300), ("agudo", 3000)):
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/ejemplos", files=[("archivos", (f"{nombre}.wav", tono(f), "audio/wav"))])
    m = _entrenar(app, docente, base, "audio_mfcc")
    archivos = [("archivos", ("prueba.wav", tono(3000)[:16000 * 2 * 2 + 44], "audio/wav")),
                ("archivos", ("grabacion.ogg", sonido(1, "ogg"), "audio/ogg"))]
    r = docente.post(f"{base}/probar", data={"modelos": str(m["id"])}, files=archivos).json()
    entradas = [(x["entrada"]["archivo"], x["entrada"]["fragmento"]) for x in r["resultados"]]
    assert entradas == [(0, 0), (0, 1), (1, None)]  # dos segundos del primero y uno del segundo
    assert [x["predicciones"][0]["clase"] for x in r["resultados"][:2]] == [1, 1]


def test_imagen_rechaza_texto(app, docente):
    p = _proyecto(docente, "imagen", "Fotos")
    base = f"/api/proyectos/{p['id']}"
    # Un modelo inexistente da 404 antes de mirar las entradas; con texto en un proyecto de imágenes, 409.
    with app.state.fabrica() as s:
        from entrenamodelosml.modelos import Modelo
        s.add(Modelo(proyecto_id=p["id"], nombre="x", modulo_id="imagen_knn", clases=[{"nombre": "a", "ejemplos": 1}]))
        s.commit()
    mid = docente.get(f"{base}/pruebas").json()["modelos"][0]["id"]
    assert docente.post(f"{base}/probar", data={"modelos": str(mid), "texto": "hola"}).status_code == 409


def test_el_predictor_guarda_el_modelo_y_se_cierra_sin_uso(app, docente, texto):
    p, base, nb, _ = texto
    cfg = app.state.config
    from entrenamodelosml.modulos import carpetas_de_modulos

    ruta_modulo = carpetas_de_modulos(cfg.datos)["texto_naive_bayes"][0]
    carpeta = cola.carpeta_modelo(cfg, p["id"], nb["id"])
    pred = Predictor(cfg, inactividad=1.0)
    try:
        prob, _ = pred.predecir(ruta_modulo, carpeta, ["hola", "adiós"])
        assert [max(range(2), key=f.__getitem__) for f in prob] == [0, 1]
        pid = pred._proceso.pid
        pred.predecir(ruta_modulo, carpeta, ["hola"])
        assert pred._proceso.pid == pid  # el mismo proceso atiende las pruebas seguidas
        time.sleep(2.5)
        assert not pred._proceso.is_alive()  # se cerró por inactividad
        prob, _ = pred.predecir(ruta_modulo, carpeta, ["hasta luego"])  # y vuelve a arrancar
        assert max(range(2), key=prob[0].__getitem__) == 1
        with pytest.raises(ErrorPrediccion):
            pred.predecir(ruta_modulo, carpeta.parent / "no_existe", ["hola"])
    finally:
        pred.cerrar()


@pytest.mark.skipif(importlib.util.find_spec("tensorflow") is None, reason="necesita TensorFlow")
def test_red_de_texto_se_carga_una_vez_y_predice(app, docente, texto):
    _, base, nb, _ = texto
    red = _entrenar(app, docente, base, "texto_red", {"validacion": "0", "epocas": 40})
    r = docente.post(f"{base}/probar", data={"modelos": f"{red['id']},{nb['id']}", "texto": "hola buenos días\nhasta luego"}).json()
    assert all("error" not in m for m in r["modelos"]), r["modelos"]
    assert [x["predicciones"][0]["clase"] for x in r["resultados"]] == [0, 1]
    # La segunda vez el modelo ya está en memoria: no hay que leer la red de nuevo.
    r2 = docente.post(f"{base}/probar", data={"modelos": str(red["id"]), "texto": "hola"}).json()
    assert r2["modelos"][0]["milisegundos"] < 2000
