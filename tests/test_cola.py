"""Cola de trabajos, módulos de algoritmos y registro de modelos (fase 3)."""

import time
import shutil
from pathlib import Path

import pytest
from sqlalchemy import update

from entrenamodelosml import cola
from entrenamodelosml.modelos import Calibracion, Modulo, Trabajo
from entrenamodelosml.modulos import (ErrorManifiesto, coste_bruto, leer_manifiesto, sincronizar,
                                      validar_parametros)

FRASES = {
    "saludos": "hola\nbuenos días\nbuenas tardes\nhola qué tal\nhey hola\nbuenas noches",
    "despedidas": "adiós\nhasta luego\nnos vemos\nhasta mañana\nchao adiós\nhasta pronto",
}


@pytest.fixture(autouse=True)
def demo_habilitado(request):
    """El módulo de prueba no se habilita al instalar: estas pruebas lo habilitan."""
    if "admin" not in request.fixturenames and "proyecto_texto" not in request.fixturenames:
        return
    admin = request.getfixturevalue("admin")
    assert admin.patch("/api/admin/modulos/demo_lineal", json={"habilitado": True}).status_code == 200


@pytest.fixture
def proyecto_texto(docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "Grupo"}).json()

    def crear(nombre="Frases", clases=FRASES):
        p = docente.post(f"/api/grupos/{g['id']}/proyectos",
                         json={"nombre": nombre, "clave": "clave1234", "tipo": "texto"}).json()
        alumno = nuevo_cliente()
        assert alumno.post("/api/sesion/proyecto", json={"nombre": nombre, "clave": "clave1234"}).status_code == 200
        for nombre_clase, texto in clases.items():
            c = alumno.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": nombre_clase}).json()
            assert alumno.post(f"/api/proyectos/{p['id']}/clases/{c['id']}/frases", json={"texto": texto}).status_code == 201
        return p, alumno
    return crear


def _sesion(app):
    return app.state.fabrica()


def _forzar_estado(app, trabajo_id, estado):
    with _sesion(app) as s:
        s.execute(update(Trabajo).where(Trabajo.id == trabajo_id).values(estado=estado))
        s.commit()


def _reclamar(app):
    with _sesion(app) as s:
        return cola.reclamar(s, "prueba")


# --- Módulos -----------------------------------------------------------------------------

def test_modulo_integrado_registrado_y_habilitado(app, admin):
    r = admin.get("/api/admin/modulos").json()
    demo = next(m for m in r["modulos"] if m["id"] == "demo_lineal")
    assert demo["habilitado"] and demo["integrado"] and demo["pausable"]
    assert set(demo["tipos"]) == {"texto", "imagen", "audio"}


def test_manifiesto_no_valido(tmp_path):
    carpeta = tmp_path / "roto"
    carpeta.mkdir()
    (carpeta / "manifest.toml").write_text('id = "otro"\napi = 2\nversion = "1"\ntipos = ["video"]\n', encoding="utf-8")
    with pytest.raises(ErrorManifiesto) as e:
        leer_manifiesto(carpeta)
    texto = str(e.value)
    assert "id" in texto and "api" in texto and "tipos" in texto


def test_parametros_validados_y_coste():
    m = leer_manifiesto(Path(__file__).parent.parent / "entrenamodelosml/modulos/integrados/demo_lineal")
    assert validar_parametros(m, {})["epocas"] == 40
    assert validar_parametros(m, {"epocas": "12"})["epocas"] == 12
    for malo in ({"epocas": 0}, {"epocas": 1.5}, {"validacion": "50"}, {"desconocido": 1}, {"tasa": True}):
        with pytest.raises(ValueError):
            validar_parametros(m, malo)
    poco = coste_bruto(m, 10, validar_parametros(m, {"epocas": 10}))
    mucho = coste_bruto(m, 1000, validar_parametros(m, {"epocas": 100, "espera_ms": 100}))
    assert 0.5 <= poco < mucho


def test_modulo_instalado_espera_a_la_prueba(app, admin):
    origen = Path(__file__).parent.parent / "entrenamodelosml/modulos/integrados/demo_lineal"
    destino = Path(app.state.config.datos) / "modulos" / "copia_demo"
    destino.mkdir(parents=True)
    (destino / "modulo.py").write_text((origen / "modulo.py").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.copytree(origen / "locales", destino / "locales")
    (destino / "manifest.toml").write_text((origen / "manifest.toml").read_text(encoding="utf-8")
                                           .replace('id = "demo_lineal"', 'id = "copia_demo"'), encoding="utf-8")
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "copia_demo")
    assert not m["habilitado"] and m["prueba"] == "sin_probar"
    assert admin.patch("/api/admin/modulos/copia_demo", json={"habilitado": True}).status_code == 409
    assert admin.post("/api/admin/modulos/copia_demo/probar").status_code == 202
    assert cola.procesar_pendientes(app.state.config) == 1
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "copia_demo")
    assert m["prueba"] == "correcto", m["prueba_mensaje"]
    assert admin.patch("/api/admin/modulos/copia_demo", json={"habilitado": True}).json()["habilitado"]


def test_modulo_que_falla_la_prueba(app, admin):
    destino = Path(app.state.config.datos) / "modulos" / "roto"
    destino.mkdir(parents=True)
    (destino / "manifest.toml").write_text(
        'id = "roto"\napi = 1\nversion = "0.1"\ntipos = ["texto"]\nnombre = { es = "Roto" }\n'
        'descripcion = { es = "Falla" }\n', encoding="utf-8")
    (destino / "modulo.py").write_text(
        "from entrenamodelosml.modulos.api import Algoritmo\n"
        "class Modulo(Algoritmo):\n    def entrenar(self, *a):\n        raise RuntimeError('no sé entrenar')\n",
        encoding="utf-8")
    admin.get("/api/admin/modulos")
    assert admin.post("/api/admin/modulos/roto/probar").status_code == 202
    cola.procesar_pendientes(app.state.config)
    m = next(x for x in admin.get("/api/admin/modulos").json()["modulos"] if x["id"] == "roto")
    assert m["prueba"] == "fallido" and "no sé entrenar" in m["prueba_mensaje"]


# --- Encolar y estimar -------------------------------------------------------------------

def test_algoritmos_y_estimacion(proyecto_texto):
    p, a = proyecto_texto()
    r = a.get(f"/api/proyectos/{p['id']}/algoritmos").json()
    ids = [x["id"] for x in r["algoritmos"]]
    assert r["problema"] is None and ids[0] == "texto_naive_bayes" and ids[-1] == "demo_lineal"
    demo = next(x for x in r["algoritmos"] if x["id"] == "demo_lineal")
    assert {q["nombre"] for q in demo["parametros"]} >= {"epocas", "tasa"}
    e = a.post(f"/api/proyectos/{p['id']}/estimar", json={"modulo_id": "demo_lineal", "parametros": {}}).json()
    assert e["ejemplos"] == 12 and e["segundos"] > 0 and e["espera"] == 0
    r = a.post(f"/api/proyectos/{p['id']}/estimar", json={"modulo_id": "demo_lineal", "parametros": {"epocas": -1}})
    assert r.status_code == 422 and r.json()["detail"]["parametro"] == "epocas"


def test_no_se_entrena_sin_datos_ni_dos_veces(proyecto_texto):
    p, a = proyecto_texto("Una", {"solo": "uno\ndos\ntres"})
    r = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal"})
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.faltan_datos"
    p, a = proyecto_texto("Dos")
    assert a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal"}).status_code == 201
    r = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal"})
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.ya_hay_trabajo"
    r = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "no_existe"})
    assert r.status_code == 404


def test_previsiones_reparte_entre_trabajadores(app, proyecto_texto):
    ids = []
    for i in range(3):
        p, a = proyecto_texto(f"P{i}")
        ids.append(a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal"}).json()["id"])
    with _sesion(app) as s:
        prev = cola.previsiones(s, trabajadores=2)
    assert [prev[i]["posicion"] for i in ids] == [1, 2, 3]
    assert prev[ids[0]]["inicio"] == prev[ids[1]]["inicio"]  # dos trabajadores libres
    assert prev[ids[2]]["inicio"] >= min(prev[ids[0]]["fin"], prev[ids[1]]["fin"])


# --- Ejecución, pausa, cancelación -------------------------------------------------------

def test_entrenar_crea_modelo_con_ficha_y_calibra(app, proyecto_texto):
    p, a = proyecto_texto()
    t = a.post(f"/api/proyectos/{p['id']}/entrenar",
               json={"modulo_id": "demo_lineal", "parametros": {"epocas": 30}}).json()
    assert t["estado"] == "en_cola" and t["posicion"] == 1
    assert cola.procesar_pendientes(app.state.config) == 1
    t = a.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "terminado" and t["progreso"] == 1 and t["modelo_id"]
    modelos = a.get(f"/api/proyectos/{p['id']}/modelos").json()
    assert len(modelos) == 1
    m = modelos[0]
    assert m["nombre"] == "Modelo 1" and m["parametros"]["epocas"] == 30
    assert [c["nombre"] for c in m["clases"]] == ["saludos", "despedidas"]
    assert 0 <= m["metricas"]["exactitud"] <= 1 and len(m["metricas"]["matriz"]) == 2
    assert m["bytes"] > 0
    carpeta = cola.carpeta_modelo(app.state.config, p["id"], m["id"])
    assert (carpeta / "modelo.npz").exists()
    assert not cola.carpeta_trabajo(app.state.config, t["id"]).exists()
    with _sesion(app) as s:
        assert s.get(Calibracion, "demo_lineal").muestras == 1
    # Ficha: cambiar nombre y notas, y borrar.
    r = a.patch(f"/api/proyectos/{p['id']}/modelos/{m['id']}", json={"nombre": "  Mi   modelo ", "notas": "bien"})
    assert r.json()["nombre"] == "Mi modelo" and r.json()["notas"] == "bien"
    assert a.delete(f"/api/proyectos/{p['id']}/modelos/{m['id']}").status_code == 204
    assert not carpeta.exists() and a.get(f"/api/proyectos/{p['id']}/modelos").json() == []


def test_pausar_y_reanudar_sigue_desde_el_punto(app, proyecto_texto):
    p, a = proyecto_texto()
    t = a.post(f"/api/proyectos/{p['id']}/entrenar",
               json={"modulo_id": "demo_lineal", "parametros": {"epocas": 50}}).json()
    # Pausar un trabajo que aún no ha empezado lo aparta de la cola.
    assert a.post(f"/api/trabajos/{t['id']}/pausar").json()["estado"] == "pausado"
    assert cola.procesar_pendientes(app.state.config) == 0
    assert a.post(f"/api/trabajos/{t['id']}/reanudar").json()["estado"] == "en_cola"
    # Pausar en marcha: el módulo guarda su punto de control al atender la orden.
    assert _reclamar(app).id == t["id"]
    assert a.post(f"/api/trabajos/{t['id']}/pausar").json()["estado"] == "pausando"
    cola.ejecutar(app.state.config, t["id"])
    t = a.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "pausado"
    assert (cola.carpeta_trabajo(app.state.config, t["id"]) / "punto").exists()
    assert a.post(f"/api/trabajos/{t['id']}/pausar").status_code == 409
    a.post(f"/api/trabajos/{t['id']}/reanudar")
    cola.procesar_pendientes(app.state.config)
    t = a.get(f"/api/trabajos/{t['id']}").json()
    assert t["estado"] == "terminado" and t["modelo_id"]
    with _sesion(app) as s:
        assert s.get(Trabajo, t["id"]).con_pausas
        assert s.get(Calibracion, "demo_lineal") is None  # con pausas no se calibra


def test_cancelar_en_cola_y_en_marcha(app, proyecto_texto):
    p, a = proyecto_texto()
    t = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal"}).json()
    assert a.post(f"/api/trabajos/{t['id']}/cancelar").json()["estado"] == "cancelado"
    assert a.post(f"/api/trabajos/{t['id']}/cancelar").status_code == 409
    t = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal"}).json()
    _reclamar(app)
    assert a.post(f"/api/trabajos/{t['id']}/cancelar").json()["estado"] == "cancelando"
    cola.ejecutar(app.state.config, t["id"])
    assert a.get(f"/api/trabajos/{t['id']}").json()["estado"] == "cancelado"
    assert a.get(f"/api/proyectos/{p['id']}/modelos").json() == []
    assert not cola.carpeta_trabajo(app.state.config, t["id"]).exists()


def test_recuperar_trabajo_abandonado(app, proyecto_texto):
    from datetime import timedelta

    from entrenamodelosml.modelos import ahora
    p, a = proyecto_texto()
    t = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal"}).json()
    _reclamar(app)
    with _sesion(app) as s:
        s.execute(update(Trabajo).where(Trabajo.id == t["id"]).values(
            latido=ahora() - timedelta(seconds=cola.LATIDO_PERDIDO + 5)))
        s.commit()
        assert cola.recuperar_abandonados(s, app.state.config) == 1
        s.commit()
    assert a.get(f"/api/trabajos/{t['id']}").json()["estado"] == "en_cola"


def test_permisos_de_trabajos(proyecto_texto, admin, docente, nuevo_cliente):
    p1, a1 = proyecto_texto("Uno")
    p2, a2 = proyecto_texto("Dos")
    t = a1.post(f"/api/proyectos/{p1['id']}/entrenar", json={"modulo_id": "demo_lineal"}).json()
    assert a2.get(f"/api/trabajos/{t['id']}").status_code == 403
    assert a2.post(f"/api/trabajos/{t['id']}/cancelar").status_code == 403
    assert nuevo_cliente().get(f"/api/trabajos/{t['id']}").status_code == 401
    assert a2.get(f"/api/proyectos/{p1['id']}/modelos").status_code == 403
    assert docente.get(f"/api/trabajos/{t['id']}").status_code == 200
    assert a1.get("/api/admin/modulos").status_code in (401, 403)
    assert docente.get("/api/admin/modulos").status_code == 403
    # La cola: el docente ve la de sus proyectos y el administrador toda.
    assert [x["id"] for x in docente.get("/api/cola").json()["trabajos"]] == [t["id"]]
    assert [x["id"] for x in admin.get("/api/cola").json()["trabajos"]] == [t["id"]]
    admin.post("/api/admin/docentes", json={"usuario": "otro", "nombre": "Otro", "clave": "clave-otro"})
    otro = nuevo_cliente()
    otro.post("/api/sesion/usuario", json={"usuario": "otro", "clave": "clave-otro"})
    assert otro.get("/api/cola").json()["trabajos"] == []
    assert otro.get(f"/api/trabajos/{t['id']}").status_code == 403


# --- Trabajadores reales en procesos aparte ----------------------------------------------

def test_trabajadores_en_procesos(app, proyecto_texto):
    """Lo mismo que se hace desde la web: entrena, pausa, reanuda y cancela con trabajadores reales."""
    cfg = app.state.config
    cfg.espera_cancelacion = 3
    p, a = proyecto_texto()
    procesos, parar = cola.lanzar_trabajadores(cfg, 1)
    try:
        def esperar(id_, estados, limite=60):
            fin = time.monotonic() + limite
            while time.monotonic() < fin:
                t = a.get(f"/api/trabajos/{id_}").json()
                if t["estado"] in estados:
                    return t
                time.sleep(0.2)
            raise AssertionError(f"el trabajo {id_} sigue en {t['estado']}")

        lento = {"modulo_id": "demo_lineal", "parametros": {"epocas": 60, "espera_ms": 100}}
        t = a.post(f"/api/proyectos/{p['id']}/entrenar", json=lento).json()
        t = esperar(t["id"], {"ejecutando"})
        while a.get(f"/api/trabajos/{t['id']}").json()["progreso"] < 0.1:
            time.sleep(0.2)
        a.post(f"/api/trabajos/{t['id']}/pausar")
        t = esperar(t["id"], {"pausado"})
        progreso_pausa = t["progreso"]
        assert 0 < progreso_pausa < 1
        a.post(f"/api/trabajos/{t['id']}/reanudar")
        t = esperar(t["id"], {"ejecutando"})
        a.post(f"/api/trabajos/{t['id']}/cancelar")
        t = esperar(t["id"], {"cancelado"})
        assert t["progreso"] >= progreso_pausa

        rapido = {"modulo_id": "demo_lineal", "parametros": {"epocas": 10}}
        t = a.post(f"/api/proyectos/{p['id']}/entrenar", json=rapido).json()
        t = esperar(t["id"], {"terminado", "fallido"})
        assert t["estado"] == "terminado", t["mensaje"]
        assert len(a.get(f"/api/proyectos/{p['id']}/modelos").json()) == 1
    finally:
        cola.parar_trabajadores(procesos, parar)
