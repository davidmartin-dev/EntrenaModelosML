"""Los diez algoritmos integrados (fase 4): prueba de cada módulo, caché de rasgos, pausa y predicción.

Los módulos de redes necesitan el extra «redes» (TensorFlow) y los pesos preentrenados
(se descargan la primera vez). Sin TensorFlow esas pruebas se saltan y se comprueba que
los módulos aparecen deshabilitados con el paquete que falta.
"""

import importlib.util
from pathlib import Path

import pytest
from sqlalchemy import update

from entrenamodelosml import cola
from entrenamodelosml.modelos import Modulo, Trabajo
from entrenamodelosml.modulos import carpetas_de_modulos, dependencias_que_faltan, leer_manifiesto

CON_TF = importlib.util.find_spec("tensorflow") is not None and importlib.util.find_spec("ai_edge_litert") is not None
CATALOGO = {
    "texto": ["texto_naive_bayes", "texto_regresion", "texto_red"],
    "imagen": ["imagen_mobilenet", "imagen_knn", "imagen_mobilenet96", "imagen_cnn"],
    "audio": ["audio_cnn", "audio_mfcc", "audio_yamnet"],
}
TODOS = [m for lista in CATALOGO.values() for m in lista]


def test_catalogo_completo_y_manifiestos_validos(tmp_path):
    encontrados = carpetas_de_modulos(tmp_path)
    assert set(TODOS) <= set(encontrados)
    for id_ in TODOS:
        m = leer_manifiesto(encontrados[id_][0])
        assert m["tipos"] == [id_.split("_")[0]]
        assert m["destinos"], id_
        nombres = {p["nombre"] for p in m["parametros"]}
        assert "validacion" in nombres, id_
        if m["pausable"]:
            assert "epocas" in nombres, id_


def test_algoritmos_por_tipo(app, admin, docente):
    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    for tipo, esperados in CATALOGO.items():
        p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": f"P {tipo}", "clave": "clave1234", "tipo": tipo}).json()
        ids = [a["id"] for a in docente.get(f"/api/proyectos/{p['id']}/algoritmos").json()["algoritmos"]]
        disponibles = [m for m in esperados
                       if not dependencias_que_faltan(leer_manifiesto(carpetas_de_modulos(app.state.config.datos)[m][0]))]
        assert ids == [m for m in ids if m in disponibles]  # el módulo de prueba (demo) no está habilitado
        assert set(ids) == set(disponibles)
        principiantes = [a for a in docente.get(f"/api/proyectos/{p['id']}/algoritmos").json()["algoritmos"]
                         if a["nivel"] == "principiante"]
        assert ids[:len(principiantes)] == [a["id"] for a in principiantes]


@pytest.mark.skipif(CON_TF, reason="TensorFlow está instalado")
def test_sin_tensorflow_los_modulos_de_redes_quedan_deshabilitados(admin):
    modulos = {m["id"]: m for m in admin.get("/api/admin/modulos").json()["modulos"]}
    assert not modulos["imagen_mobilenet"]["habilitado"]
    assert "tensorflow" in modulos["imagen_mobilenet"]["prueba_mensaje"]
    assert modulos["texto_naive_bayes"]["habilitado"]


@pytest.mark.parametrize("id_", TODOS)
def test_prueba_de_cada_modulo(app, admin, id_):
    carpeta, _ = carpetas_de_modulos(app.state.config.datos)[id_]
    if dependencias_que_faltan(leer_manifiesto(carpeta)):
        pytest.skip("faltan dependencias")
    assert admin.post(f"/api/admin/modulos/{id_}/probar").status_code == 202
    assert cola.procesar_pendientes(app.state.config) == 1
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == id_)
    assert m["prueba"] == "correcto", m["prueba_mensaje"]


# --- Con un proyecto real ----------------------------------------------------------------

@pytest.fixture
def proyecto_imagen(docente, nuevo_cliente):
    from test_ejemplos import png

    g = docente.post("/api/grupos", json={"nombre": "Grupo"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Colores", "clave": "clave1234", "tipo": "imagen"}).json()
    base = f"/api/proyectos/{p['id']}"
    for nombre, color in (("rojo", (220, 30, 30)), ("azul", (30, 40, 220))):
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        archivos = [("archivos", (f"{i}.png", png(tuple(max(0, min(255, v + 7 * i - 20)) for v in color), (120, 90)),
                                  "image/png")) for i in range(6)]
        assert docente.post(f"{base}/clases/{c['id']}/ejemplos", files=archivos, data={"origen": "archivo"}).status_code == 201
    return p


@pytest.mark.skipif(not CON_TF, reason="necesita TensorFlow")
def test_cache_de_embeddings_se_reutiliza_y_se_limpia(app, docente, proyecto_imagen):
    base = f"/api/proyectos/{proyecto_imagen['id']}"
    t = docente.post(f"{base}/entrenar", json={"modulo_id": "imagen_mobilenet", "parametros": {"aumentacion": "2"}}).json()
    cola.procesar_pendientes(app.state.config)
    assert docente.get(f"/api/trabajos/{t['id']}").json()["estado"] == "terminado"
    carpeta = cola.carpeta_cache(app.state.config, proyecto_imagen["id"]) / "mobilenet_v2_0.35_224"
    assert len(list(carpeta.glob("*.npy"))) == 12 * 3  # 12 fotos y 2 variantes de cada una
    # k vecinos usa la misma red base: no calcula nada nuevo y no borra las variantes.
    t = docente.post(f"{base}/entrenar", json={"modulo_id": "imagen_knn"}).json()
    cola.procesar_pendientes(app.state.config)
    assert docente.get(f"/api/trabajos/{t['id']}").json()["estado"] == "terminado"
    assert len(list(carpeta.glob("*.npy"))) == 36
    # Un ejemplo en la papelera deja de usarse y sus rasgos se borran en el siguiente entrenamiento.
    clase = docente.get(f"{base}/clases").json()["clases"][0]
    ejemplo = docente.get(f"{base}/clases/{clase['id']}/ejemplos").json()[0]
    docente.post(f"{base}/ejemplos/papelera", json={"ids": [ejemplo["id"]]})
    docente.post(f"{base}/entrenar", json={"modulo_id": "imagen_knn"})
    cola.procesar_pendientes(app.state.config)
    assert len(list(carpeta.glob("*.npy"))) == 33
    modelos = docente.get(f"{base}/modelos").json()
    assert len(modelos) == 3 and all(m["metricas"]["exactitud"] is not None for m in modelos)


@pytest.mark.skipif(not CON_TF, reason="necesita TensorFlow")
def test_red_de_texto_se_pausa_y_sigue_desde_su_epoca(app, docente, nuevo_cliente):
    from test_cola import FRASES

    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Frases", "clave": "clave1234", "tipo": "texto"}).json()
    base = f"/api/proyectos/{p['id']}"
    for nombre, texto in FRASES.items():
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": texto})
    t = docente.post(f"{base}/entrenar", json={"modulo_id": "texto_red", "parametros": {"epocas": 20}}).json()
    with app.state.fabrica() as s:
        cola.reclamar(s, "prueba")
        s.execute(update(Trabajo).where(Trabajo.id == t["id"]).values(estado="pausando"))
        s.commit()
    cola.ejecutar(app.state.config, t["id"])
    t = docente.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "pausado" and 0 < t["progreso"] < 1
    assert (cola.carpeta_trabajo(app.state.config, t["id"]) / "punto" / "red.keras").exists()
    docente.post(f"/api/trabajos/{t['id']}/reanudar")
    cola.procesar_pendientes(app.state.config)
    t = docente.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "terminado", t["mensaje"]


def test_modelo_de_texto_predice(app, docente):
    from test_cola import FRASES

    from entrenamodelosml.modulos import cargar_algoritmo

    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Frases", "clave": "clave1234", "tipo": "texto"}).json()
    base = f"/api/proyectos/{p['id']}"
    for nombre, texto in FRASES.items():
        c = docente.post(f"{base}/clases", json={"nombre": nombre}).json()
        docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": texto})
    for modulo in ("texto_naive_bayes", "texto_regresion"):
        docente.post(f"{base}/entrenar", json={"modulo_id": modulo, "parametros": {"validacion": "0"}})
        cola.procesar_pendientes(app.state.config)
    for m in docente.get(f"{base}/modelos").json():
        carpeta, _ = carpetas_de_modulos(app.state.config.datos)[m["modulo_id"]]
        alg = cargar_algoritmo(carpeta, leer_manifiesto(carpeta))
        prob = alg.predecir(cola.carpeta_modelo(app.state.config, p["id"], m["id"]), ["hola buenos días", "hasta luego"])
        assert [max(range(2), key=lambda c, f=fila: f[c]) for fila in prob] == [0, 1], m["modulo_id"]
        assert m["metricas"]["sin_validacion"]


# --- Textos de los módulos (locales/) ---------------------------------------------------

def test_textos_en_locales_y_no_en_el_manifiesto(tmp_path):
    import json
    import tomllib

    for id_, (carpeta, _) in carpetas_de_modulos(tmp_path).items():
        es = json.loads((carpeta / "locales" / "es.json").read_text(encoding="utf-8"))
        en = json.loads((carpeta / "locales" / "en.json").read_text(encoding="utf-8"))
        assert set(es) == set(en), id_
        assert not es["saber_mas"].startswith("#") and "\n## " in es["saber_mas"], id_
        crudo = tomllib.loads((carpeta / "manifest.toml").read_text(encoding="utf-8"))
        assert not {"nombre", "descripcion", "como_aprende"} & set(crudo), id_
        for p in crudo.get("parametros", []):
            assert "etiqueta" not in p and f"parametro.{p['nombre']}.etiqueta" in es, (id_, p["nombre"])
            if p.get("avanzado"):  # la ayuda ampliada explica los parámetros avanzados
                assert es[f"parametro.{p['nombre']}.etiqueta"].split(" (")[0].lower()[:12] in es["saber_mas"].lower(), (id_, p["nombre"])


def test_textos_por_idioma_y_saber_mas(app, docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Textos", "clave": "clave1234", "tipo": "texto"}).json()
    es = {a["id"]: a for a in docente.get(f"/api/proyectos/{p['id']}/algoritmos").json()["algoritmos"]}
    en = {a["id"]: a for a in docente.get(f"/api/proyectos/{p['id']}/algoritmos?idioma=en").json()["algoritmos"]}
    assert es["texto_naive_bayes"]["nombre"].startswith("Cuenta de palabras")
    assert en["texto_naive_bayes"]["nombre"].startswith("Word count")
    param = next(q for q in en["texto_naive_bayes"]["parametros"] if q["nombre"] == "validacion")
    assert param["etiqueta"] == "Examples kept for validation" and param["opciones"][0] == {"valor": "0", "etiqueta": "None"}
    assert es["texto_naive_bayes"]["tiene_saber_mas"]
    r = docente.get("/api/modulos/texto_naive_bayes/saber-mas?idioma=en").json()
    assert r["nombre"].startswith("Word count") and "## Smoothing" in r["markdown"]
    assert "## Suavizado" in docente.get("/api/modulos/texto_naive_bayes/saber-mas").json()["markdown"]
    # Sin traducción (nl), el castellano; en francés, la traducción.
    assert docente.get("/api/modulos/texto_naive_bayes/saber-mas?idioma=nl").json()["markdown"].startswith("Es el clasificador")
    assert not docente.get("/api/modulos/texto_naive_bayes/saber-mas?idioma=fr").json()["markdown"].startswith("Es el clasificador")
    assert docente.get("/api/modulos/no_existe/saber-mas").status_code == 404
    assert nuevo_cliente().get("/api/modulos/texto_naive_bayes/saber-mas").status_code == 401


def test_locales_con_errores(app, admin):
    import shutil

    origen = Path(__file__).parent.parent / "entrenamodelosml/modulos/integrados/demo_lineal"
    for nombre, es in (("sin_nombre", '{"descripcion": "x"}'), ("json_roto", "{no es json")):
        destino = Path(app.state.config.datos) / "modulos" / nombre
        shutil.copytree(origen, destino, ignore=shutil.ignore_patterns("__pycache__"))
        (destino / "manifest.toml").write_text((destino / "manifest.toml").read_text(encoding="utf-8")
                                               .replace('id = "demo_lineal"', f'id = "{nombre}"'), encoding="utf-8")
        (destino / "locales" / "es.json").write_text(es, encoding="utf-8")
    modulos = {m["id"]: m for m in admin.get("/api/admin/modulos").json()["modulos"]}
    assert modulos["sin_nombre"]["prueba"] == "fallido" and "«nombre»" in modulos["sin_nombre"]["prueba_mensaje"]
    assert "es.json no se puede leer" in modulos["json_roto"]["prueba_mensaje"]
