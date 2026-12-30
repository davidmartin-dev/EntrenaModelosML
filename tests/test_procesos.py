"""Procesos completos que se cruzan: borrar mientras se entrena, importar a medias, caducidad por centro, limpieza y límites."""

import io
import os
import time
import zipfile

import pytest
from sqlalchemy import delete, select, update

from entrenamodelosml import cola, copias, periodicas
from entrenamodelosml.almacen import carpeta_proyecto, leer_instrucciones
from entrenamodelosml.modelos import Centro, Modulo, Proyecto, Trabajo, Usuario

from test_cola import FRASES, _forzar_estado, _reclamar, _sesion, demo_habilitado, proyecto_texto  # noqa: F401

MODULO = """
from entrenamodelosml.modulos.api import Algoritmo, Datos


class Modulo(Algoritmo):
    def datos_de_prueba(self, tipo, carpeta):
        carpeta.mkdir(parents=True)
        ejemplos = []
        for i, frase in enumerate(["hola", "buenas", "adios", "chao"]):
            (carpeta / f"{i}.txt").write_text(frase)
            ejemplos.append((carpeta / f"{i}.txt", i // 2))
        return Datos(tipo, ["a", "b"], ejemplos)

    def entrenar(self, datos, parametros, control, salida, punto):
        {cuerpo}
"""


def _entrenar(a, p, **parametros):
    r = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "demo_lineal", "parametros": parametros})
    assert r.status_code == 201, r.text
    return r.json()


def _borrar(docente, p):
    assert docente.patch(f"/api/proyectos/{p['id']}", json={"archivado": True}).status_code == 200
    return docente.delete(f"/api/proyectos/{p['id']}")


def _esperar(condicion, limite=60):
    fin = time.monotonic() + limite
    while time.monotonic() < fin:
        if condicion():
            return
        time.sleep(0.2)
    raise AssertionError("no ha ocurrido a tiempo")


@pytest.fixture
def trabajadores(app):
    lanzados = []

    def lanzar():
        lanzados.append(cola.lanzar_trabajadores(app.state.config, 1))
    yield lanzar
    for procesos, parar in lanzados:
        cola.parar_trabajadores(procesos, parar)


@pytest.fixture
def modulo_propio(app, admin):
    def instalar(cuerpo, id_="mio"):
        carpeta = app.state.config.datos / "modulos" / id_
        (carpeta / "locales").mkdir(parents=True)
        (carpeta / "manifest.toml").write_text(f'id = "{id_}"\napi = 1\nversion = "1"\ntipos = ["texto"]\n')
        (carpeta / "locales" / "es.json").write_text('{"nombre": "Mío", "descripcion": "De prueba"}')
        (carpeta / "modulo.py").write_text(MODULO.replace("{cuerpo}", cuerpo))
        assert admin.get("/api/admin/modulos").status_code == 200
        return carpeta
    return instalar


# --- Borrar un proyecto con entrenamientos -----------------------------------------------

def test_borrar_proyecto_quita_los_restos_de_sus_trabajos(app, docente, proyecto_texto):
    """SQLite reutiliza los números: un trabajo nuevo no puede encontrar los datos del borrado."""
    cfg = app.state.config
    p, a = proyecto_texto()
    t = _entrenar(a, p, epocas=50)
    _reclamar(app)
    a.post(f"/api/trabajos/{t['id']}/pausar")
    cola.ejecutar(cfg, t["id"])
    assert (cola.carpeta_trabajo(cfg, t["id"]) / "datos.json").exists()
    assert _borrar(docente, p).status_code == 204
    assert not cola.carpeta_trabajo(cfg, t["id"]).exists()


def test_un_trabajo_nuevo_no_usa_restos_de_otro(app, proyecto_texto):
    cfg = app.state.config
    p, a = proyecto_texto()
    restos = cola.carpeta_trabajo(cfg, 1)
    restos.mkdir(parents=True)
    (restos / "datos.json").write_text('{"tipo": "texto", "clases": ["x", "y"], "cuentas": [1, 1], "ejemplos": []}')
    t = _entrenar(a, p)
    assert t["id"] == 1
    cola.procesar_pendientes(cfg)
    m = a.get(f"/api/proyectos/{p['id']}/modelos").json()[0]
    assert [c["nombre"] for c in m["clases"]] == list(FRASES)


def test_no_se_borra_un_proyecto_que_esta_entrenando(app, docente, proyecto_texto):
    p, a = proyecto_texto()
    t = _entrenar(a, p)
    _reclamar(app)
    r = _borrar(docente, p)
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.proyecto_entrenando"
    docente.post(f"/api/trabajos/{t['id']}/cancelar")
    cola.ejecutar(app.state.config, t["id"])
    assert docente.delete(f"/api/proyectos/{p['id']}").status_code == 204


def test_el_trabajador_sigue_si_desaparece_el_trabajo(app, proyecto_texto, trabajadores):
    p, a = proyecto_texto()
    t = _entrenar(a, p, epocas=60, espera_ms=100)
    trabajadores()
    _esperar(lambda: a.get(f"/api/trabajos/{t['id']}").json()["progreso"] > 0)
    with _sesion(app) as s:
        s.execute(delete(Trabajo).where(Trabajo.id == t["id"]))
        s.commit()
    time.sleep(3)
    t = _entrenar(a, p, epocas=5)
    _esperar(lambda: a.get(f"/api/trabajos/{t['id']}").json()["estado"] == "terminado")


# --- Trabajos que acaban mal -------------------------------------------------------------

def test_un_trabajo_fallido_no_deja_archivos(app, admin, docente, proyecto_texto, modulo_propio):
    modulo_propio("raise RuntimeError('se ha roto')")
    with _sesion(app) as s:
        s.execute(update(Modulo).where(Modulo.id == "mio").values(habilitado=True))
        s.commit()
    p, a = proyecto_texto()
    t = a.post(f"/api/proyectos/{p['id']}/entrenar", json={"modulo_id": "mio"}).json()
    cola.procesar_pendientes(app.state.config)
    assert a.get(f"/api/trabajos/{t['id']}").json()["estado"] == "fallido"
    assert not cola.carpeta_trabajo(app.state.config, t["id"]).exists()


def test_un_modulo_que_tira_el_proceso_no_se_queda_probando(app, admin, modulo_propio, trabajadores):
    modulo_propio("import os; os._exit(7)")
    assert admin.post("/api/admin/modulos/mio/probar").status_code == 202
    trabajadores()

    def modulo():
        return next(m for m in admin.get("/api/admin/modulos").json()["modulos"] if m["id"] == "mio")
    _esperar(lambda: modulo()["prueba"] != "probando")
    assert modulo()["prueba"] == "fallido" and "7" in modulo()["prueba_mensaje"] and not modulo()["habilitado"]


def test_recuperar_respeta_la_orden_pendiente(app, proyecto_texto):
    from datetime import timedelta

    from entrenamodelosml.modelos import ahora
    for i, (orden, final) in enumerate((("pausando", "pausado"), ("cancelando", "cancelado"))):
        p, a = proyecto_texto(f"P{i}")
        t = _entrenar(a, p)
        _reclamar(app)
        cola.carpeta_trabajo(app.state.config, t["id"]).mkdir(parents=True)
        _forzar_estado(app, t["id"], orden)
        with _sesion(app) as s:
            s.execute(update(Trabajo).where(Trabajo.id == t["id"]).values(latido=ahora() - timedelta(seconds=cola.LATIDO_PERDIDO + 5)))
            s.commit()
            cola.recuperar_abandonados(s, app.state.config)
            s.commit()
        assert a.get(f"/api/trabajos/{t['id']}").json()["estado"] == final
        assert cola.carpeta_trabajo(app.state.config, t["id"]).exists() == (final == "pausado")


@pytest.mark.parametrize("ajuste, valor, texto", [("max_minutos", 0.03, "tiempo"), ("max_memoria_mb", 20, "memoria")])
def test_limites_por_entrenamiento(app, proyecto_texto, trabajadores, ajuste, valor, texto):
    setattr(app.state.config, ajuste, valor)
    p, a = proyecto_texto()
    t = _entrenar(a, p, epocas=200, espera_ms=200)
    trabajadores()
    _esperar(lambda: a.get(f"/api/trabajos/{t['id']}").json()["estado"] == "fallido")
    assert texto in a.get(f"/api/trabajos/{t['id']}").json()["mensaje"]
    assert not cola.carpeta_trabajo(app.state.config, t["id"]).exists()


def test_los_modelos_no_repiten_nombre(app, proyecto_texto):
    p, a = proyecto_texto()
    base = f"/api/proyectos/{p['id']}"

    def nuevo():
        _entrenar(a, p, epocas=5)
        cola.procesar_pendientes(app.state.config)
        return a.get(f"{base}/modelos").json()[0]
    primero = nuevo()
    nuevo()
    assert a.delete(f"{base}/modelos/{primero['id']}").status_code == 204
    nuevo()
    nombres = [m["nombre"] for m in a.get(f"{base}/modelos").json()]
    assert sorted(nombres) == ["Modelo 2", "Modelo 3"]


# --- Importar, caducidad y limpieza ------------------------------------------------------

def test_una_importacion_fallida_no_deja_archivos(app, docente):
    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w") as z:
        z.writestr("instrucciones.md", "Instrucciones del .zip")
        for i in range(60):   # más clases de las permitidas
            z.writestr(f"clase{i}/a.txt", f"frase {i}")
    r = docente.post(f"/api/grupos/{g['id']}/proyectos/importar", files={"archivo": ("p.zip", memoria.getvalue())},
                     data={"nombre": "Importado", "clave": "clave1234", "tipo": "texto"})
    assert r.status_code == 409
    cfg = app.state.config
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Nuevo", "clave": "clave1234", "tipo": "texto"}).json()
    assert leer_instrucciones(cfg.datos, p["id"]) == ""
    assert not (carpeta_proyecto(cfg.datos, p["id"]) / "datos").exists()


def test_caducidad_propia_de_un_centro_sin_la_de_la_instalacion(app, docente, admin):
    from datetime import timedelta

    from entrenamodelosml.modelos import ahora
    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Viejo", "clave": "clave1234", "tipo": "texto"}).json()
    with _sesion(app) as s:
        centro = s.scalar(select(Centro.id))
        s.execute(update(Proyecto).values(creado=ahora() - timedelta(days=90)))
        s.commit()
    assert admin.patch(f"/api/centros/{centro}/ajustes", json={"caducidad_archivar_dias": 30}).status_code == 200
    periodicas.vuelta(app.state.config, app.state.fabrica, app.state.motor, {})
    assert docente.get(f"/api/proyectos/{p['id']}").json()["archivado"] is True


def test_limpieza_de_restos(app, proyecto_texto):
    cfg = app.state.config
    p, a = proyecto_texto()
    t = _entrenar(a, p)
    hace_dos_dias = time.time() - 2 * 86400
    viejos = [cfg.datos / "tmp" / "descarga-x", cola.carpeta_trabajo(cfg, 999), copias.carpeta(cfg) / "copia-1.zip.parcial"]
    activa = cola.carpeta_trabajo(cfg, t["id"])
    reciente = cfg.datos / "tmp" / "descarga-y"
    for r in (*viejos, activa, reciente):
        r.parent.mkdir(parents=True, exist_ok=True)
        r.write_text("x") if r.suffix == ".parcial" else r.mkdir()
    for r in (*viejos, activa):
        os.utime(r, (hace_dos_dias, hace_dos_dias))
    periodicas.vuelta(cfg, app.state.fabrica, app.state.motor, {})
    assert not any(r.exists() for r in viejos)
    assert activa.exists() and reciente.exists()


# --- Entradas y rutas sin salida ---------------------------------------------------------

def test_no_valen_los_nombres_en_blanco(admin, docente):
    g = docente.post("/api/grupos", json={"nombre": "  G  "}).json()
    assert g["nombre"] == "G"
    assert docente.post("/api/grupos", json={"nombre": "   "}).status_code == 422
    assert admin.post("/api/centros", json={"nombre": "   "}).status_code == 422
    ruta = f"/api/grupos/{g['id']}/proyectos"
    assert docente.post(ruta, json={"nombre": "   ", "clave": "clave1234", "tipo": "texto"}).status_code == 422
    p = docente.post(ruta, json={"nombre": "Bien", "clave": "clave1234", "tipo": "texto"}).json()
    assert docente.patch(f"/api/proyectos/{p['id']}", json={"nombre": "    "}).status_code == 422


def test_dependencias_de_un_modulo_roto(app, admin, modulo_propio):
    carpeta = modulo_propio("return {}")
    (carpeta / "manifest.toml").write_text("esto no es toml")
    assert admin.get("/api/admin/modulos/mio/dependencias").status_code == 409


def test_con_cuentas_y_sin_administrador_no_sale_el_asistente(app, admin, nuevo_cliente):
    """Al restaurar la copia de un centro no hay administrador: se crea por consola, no por la web."""
    with _sesion(app) as s:
        s.execute(update(Usuario).values(rol="docente"))
        s.commit()
    c = nuevo_cliente()
    assert c.get("/api/estado").json()["instalado"] is True
    assert c.post("/api/instalacion/admin", json={"usuario": "otro", "nombre": "", "clave": "clave-otro"}).status_code == 409


def test_se_guarda_antes_de_contestar(app, docente):
    """Quien lee nada más guardar tiene que ver lo guardado: la respuesta sale después de guardar en la base de datos."""
    from fastapi.testclient import TestClient
    from sqlalchemy import event
    from sqlalchemy.orm import Session

    pasos = []

    async def espia(ambito, recibir, enviar):
        async def apuntar(mensaje):
            if mensaje["type"] == "http.response.start":
                pasos.append("respuesta")
            await enviar(mensaje)
        await app(ambito, recibir, apuntar)

    def guardar(s):
        time.sleep(0.3)
        pasos.append("guardado")
    c = TestClient(espia, cookies=dict(docente.cookies), headers={"X-EntrenaModelosML": "1"})
    event.listen(Session, "after_commit", guardar)
    try:
        assert c.post("/api/grupos", json={"nombre": "Sí"}).status_code == 201
    finally:
        event.remove(Session, "after_commit", guardar)
    assert pasos == ["guardado", "respuesta"]


def test_todas_las_rutas_usan_la_sesion_que_guarda_antes():
    """`Depends(bd)` a secas guarda después de contestar: en las rutas hay que usar `BD`."""
    from pathlib import Path

    import entrenamodelosml
    for f in Path(entrenamodelosml.__file__).parent.rglob("*.py"):
        assert "Depends(bd)" not in f.read_text(encoding="utf-8"), f.name
