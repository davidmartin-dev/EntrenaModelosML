"""Auditoría (ADR 0018): qué se registra, quién puede verlo y los filtros."""

from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta

import pytest
from sqlalchemy import update

from entrenamodelosml import auditoria, caducidad, cola, periodicas
from entrenamodelosml.modelos import Centro, Proyecto, ahora
from test_multicentro import _rutas_api, centros  # noqa: F401 (fixture)


def _todo(app) -> list[dict]:
    salida = []
    for _, ruta in reversed(auditoria.archivos(app.state.config.carpeta_registros)):
        salida += [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines()]
    return salida


def _ver(c, **filtros) -> list[dict]:
    r = c.get("/api/auditoria", params={"limite": 1000, **filtros})
    assert r.status_code == 200, r.text
    return r.json()["registros"]


# --- Qué se registra ----------------------------------------------------------------------------

def test_toda_ruta_que_modifica_esta_en_la_tabla(app):
    rutas = _rutas_api(app)
    faltan = {r for r in rutas if r[0] != "GET"} - set(auditoria.RUTAS)
    assert not faltan, f"añade a auditoria.RUTAS: {sorted(faltan)}"
    assert not set(auditoria.RUTAS) - rutas, "la tabla nombra rutas que ya no existen"
    assert {t for t in auditoria.RUTAS.values() if t} <= set(auditoria.TIPOS)
    assert len(auditoria.TIPOS) == len(set(auditoria.TIPOS))


def test_textos_de_todos_los_tipos():
    from pathlib import Path
    es = json.loads((Path(__file__).parents[1] / "locales" / "es.json").read_text(encoding="utf-8"))
    for t in auditoria.TIPOS:
        assert f"auditoria.tipo.{t}" in es
    for c in auditoria.CATEGORIAS:
        assert f"auditoria.categoria.{c}" in es
    for p in auditoria.PERFILES:
        assert f"rol.{p}" in es or f"auditoria.perfil.{p}" in es


def test_recorrido_con_quien_donde_y_que(app, centros):  # noqa: F811
    a = centros["A"]
    al, pid = a["alumno"], a["proyecto"]
    al.delete(f"/api/proyectos/{pid}/clases/{a['clase']}")
    al.patch(f"/api/proyectos/{pid}/modelos/{a['modelo']}", json={"nombre": "Mi modelo"})
    a["docente"].patch(f"/api/proyectos/{pid}", json={"clave": "otra-clave-larga"})
    a["docente"].patch(f"/api/proyectos/{pid}", json={"archivado": True})
    a["director"].patch(f"/api/centros/{a['centro']}/modulos/texto_naive_bayes", json={"habilitado": False})
    sucesos = _todo(app)
    ultimo = {s["tipo"]: s for s in sucesos if s.get("centro_id") == a["centro"]}
    c = ultimo["clase_borrada"]
    assert (c["perfil"], c["usuario"], c["proyecto"], c["grupo"], c["elemento"], c["resultado"]) == \
        ("alumnado", "Robots", "Robots", "Grupo a", "saludos", "correcto")
    assert c["n"] == 6 and c["ip"] and c["proyecto_id"] == pid
    assert ultimo["modelo_modificado"]["modulo"] == "texto_naive_bayes"
    assert ultimo["proyecto_modificado"]["usuario"] == "doca"
    assert ultimo["proyecto_modificado"]["campos"] == ["clave"]
    assert ultimo["proyecto_archivado"]["perfil"] == "docente"
    assert ultimo["modulo_deshabilitado"]["perfil"] == "director"
    assert ultimo["cuenta_creada"]["elemento"] == "doca" and ultimo["cuenta_creada"]["perfil"] == "admin"
    anadidos = [s["n"] for s in sucesos if s["tipo"] == "ejemplos_anadidos" and s["centro_id"] == a["centro"]]
    assert anadidos == [6, 1]  # la segunda clase repite 5 frases de la primera
    # Ninguna contraseña ni ejemplo en el archivo.
    texto = json.dumps(sucesos, ensure_ascii=False)
    for secreto in ("clave-docente", "clave-robots-a", "otra-clave-larga", "buenos días"):
        assert secreto not in texto


def test_accesos(app, admin, docente, nuevo_cliente):
    c = nuevo_cliente()
    c.post("/api/sesion/usuario", json={"usuario": "ana", "clave": "no-es-esta"})
    c.post("/api/sesion/usuario", json={"usuario": "nadie\nfalso", "clave": "x"})
    assert docente.get("/api/admin/ajustes").status_code == 403
    assert docente.delete("/api/sesion").status_code == 204
    assert docente.delete("/api/sesion").status_code == 204  # sin sesión no se apunta
    s = _todo(app)
    fallidas = [x for x in s if x["tipo"] == "sesion_fallida"]
    assert [(x["perfil"], x["usuario"], x.get("centro")) for x in fallidas] == \
        [("docente", "ana", "Centro por defecto"), ("desconocido", "nadie\nfalso", None)]
    assert fallidas[0]["error"] == "error.credenciales_incorrectas"
    negado = [x for x in s if x["tipo"] == "acceso_denegado"]
    assert len(negado) == 1 and negado[0]["usuario"] == "ana" and negado[0]["resultado"] == "fallido"
    assert sum(x["tipo"] == "sesion_cerrada" for x in s) == 1
    # Lo del administrador no es de ningún centro.
    assert "centro_id" not in next(x for x in s if x["tipo"] == "cuenta_creada" and x["elemento"] == "admin")


def test_los_intentos_bloqueados_no_llenan_el_archivo(app, admin, nuevo_cliente):
    c = nuevo_cliente()
    for _ in range(30):
        c.post("/api/sesion/usuario", json={"usuario": "admin", "clave": "mala"})
    # 5 fallos hasta el bloqueo y uno por todos los bloqueados.
    assert sum(x["tipo"] == "sesion_fallida" for x in _todo(app)) == 6


def test_sucesos_repetidos_se_agrupan(app, centros):  # noqa: F811
    a, b = centros["A"], centros["B"]
    for _ in range(5):
        a["docente"].get(f"/api/proyectos/{a['proyecto']}")
    b["docente"].get(f"/api/proyectos/{b['proyecto']}")
    assert [x["usuario"] for x in _todo(app) if x["tipo"] == "proyecto_abierto"] == ["doca", "docb"]


def test_entrenamiento_y_caducidad_como_sistema(app, centros):  # noqa: F811
    a, cfg = centros["A"], app.state.config
    c = a["alumno"].post(f"/api/proyectos/{a['proyecto']}/clases", json={"nombre": "despedidas"}).json()
    a["alumno"].post(f"/api/proyectos/{a['proyecto']}/clases/{c['id']}/frases", json={"texto": "adiós\nhasta luego\nchao"})
    r = a["alumno"].post(f"/api/proyectos/{a['proyecto']}/entrenar", json={"modulo_id": "texto_naive_bayes"})
    assert r.status_code == 201, r.text
    cola.procesar_pendientes(cfg)
    s = _todo(app)
    pedido = next(x for x in s if x["tipo"] == "entrenamiento_pedido")
    fin = next(x for x in s if x["tipo"] == "entrenamiento_terminado")
    assert pedido["perfil"] == "alumnado" and fin["perfil"] == "sistema"
    assert fin["modulo"] == "texto_naive_bayes" and fin["proyecto_id"] == a["proyecto"] and fin["elemento"]
    with app.state.fabrica() as bd:
        bd.execute(update(Proyecto).where(Proyecto.id == a["proyecto"]).values(ultimo_acceso=ahora() - timedelta(days=90)))
        bd.commit()
        cfg.caducidad_archivar_dias = 30
        caducidad.aplicar(cfg, bd)
    x = _todo(app)[-1]
    assert (x["tipo"], x["perfil"], x["proyecto"], x["centro_id"]) == ("proyecto_archivado", "sistema", "Robots", a["centro"])


def test_una_copia_que_falla_queda_apuntada(app, admin, monkeypatch):
    import time
    from entrenamodelosml import copias

    def falla(*a, **k):
        raise OSError("disco lleno")
    monkeypatch.setattr(copias, "crear", falla)
    tarea = admin.post("/api/admin/copias").json()["tarea"]
    for _ in range(100):
        if admin.get(f"/api/admin/tareas/{tarea}").json()["estado"] == "fallido":
            break
        time.sleep(0.05)
    x = [x for x in _todo(app) if x["tipo"] == "copia_creada"]
    assert sorted(y["resultado"] for y in x) == ["correcto", "fallido"]
    assert all(y["usuario"] == "admin" for y in x)


def test_si_no_se_puede_escribir_la_peticion_sigue(app, admin):
    cfg = app.state.config
    bloqueo = cfg.carpeta_registros / f"auditoria-{ahora():%Y-%m}.log"
    bloqueo.unlink()
    bloqueo.mkdir()
    assert admin.post("/api/grupos", json={"nombre": "6.º A"}).status_code == 201


# --- Quién ve qué ---------------------------------------------------------------------------------

def test_el_director_solo_ve_su_centro(centros):  # noqa: F811
    a, b, admin = centros["A"], centros["B"], centros["admin"]
    # Intento de llegar a algo del otro centro: queda en el de quien lo intenta, sin nombres del otro.
    assert a["director"].patch(f"/api/proyectos/{b['proyecto']}", json={"nombre": "x y"}).status_code == 404
    admin.patch("/api/admin/ajustes", json={"max_epocas": 10})
    propios = _ver(a["director"])
    assert propios and {x["centro_id"] for x in propios} == {a["centro"]}
    assert "Bravo" not in json.dumps(propios) and "docb" not in json.dumps(propios)
    # Aunque pida el otro centro o los que no son de ninguno.
    for pedido in (b["centro"], 0):
        assert {x["centro_id"] for x in _ver(a["director"], centro_id=pedido)} == {a["centro"]}
    intento = [x for x in propios if x["resultado"] == "fallido"]
    assert [(x["tipo"], x["usuario"], x.get("proyecto")) for x in intento] == [("proyecto_modificado", "dira", None)]
    # El administrador: todo, un centro o lo que no es de ninguno.
    todos = _ver(admin)
    assert {x.get("centro_id") for x in todos} == {None, a["centro"], b["centro"]}
    assert {x["centro_id"] for x in _ver(admin, centro_id=b["centro"])} == {b["centro"]}
    sin_centro = _ver(admin, centro_id=0)
    assert "ajustes_cambiados" in {x["tipo"] for x in sin_centro} and all("centro_id" not in x for x in sin_centro)
    assert admin.get("/api/auditoria?centro_id=999").status_code == 404


def test_docentes_y_alumnado_no_la_ven(centros, nuevo_cliente):  # noqa: F811
    for ruta in ("/api/auditoria", "/api/auditoria/opciones"):
        assert centros["A"]["docente"].get(ruta).status_code == 403
        assert centros["A"]["alumno"].get(ruta).status_code == 401
        assert nuevo_cliente().get(ruta).status_code == 401


def test_un_centro_nuevo_no_hereda_lo_de_uno_borrado(app, admin, nuevo_cliente):
    """SQLite reutiliza el identificador del último centro si se borra."""
    viejo = admin.post("/api/centros", json={"nombre": "Viejo"}).json()
    admin.patch(f"/api/centros/{viejo['id']}", json={"nombre": "Viejo 2"})
    admin.delete(f"/api/centros/{viejo['id']}")
    with app.state.fabrica() as s:
        s.add(Centro(id=viejo["id"], nombre="Nuevo", ajustes={}, creado=ahora() + timedelta(seconds=2)))
        s.commit()
    assert _ver(admin, centro_id=viejo["id"]) == []


def test_opciones(centros):  # noqa: F811
    a, admin = centros["A"], centros["admin"]
    o = a["director"].get("/api/auditoria/opciones").json()
    assert o["usuarios"] == ["Robots", "dira", "doca"] and o["grupos"] == ["Grupo a"]
    assert o["limites"] == [10, 20, 50, 100, 200, 500, 1000]
    assert set(admin.get("/api/auditoria/opciones").json()["usuarios"]) >= {"admin", "docb", "doca"}


# --- Filtros ---------------------------------------------------------------------------------------

@pytest.fixture
def muestra(app, admin):
    carpeta = app.state.config.carpeta_registros
    for f in carpeta.glob("auditoria-*.log"):
        f.unlink()
    base = datetime(2026, 1, 30, 10)
    for i in range(60):
        auditoria.registrar(carpeta, "ejemplos_anadidos" if i % 2 else "sesion_iniciada", momento=base + timedelta(days=i),
                            perfil="docente" if i % 3 else "director", usuario=f"José {i % 4}", grupo="5.º B" if i % 5 else "",
                            modulo="texto_naive_bayes" if i % 2 else "", n=i)
    return admin


def test_filtros_combinados_y_limite(app, muestra):
    r = muestra.get("/api/auditoria", params={"limite": 10}).json()
    assert [x["n"] for x in r["registros"] if "n" in x] == list(range(59, 49, -1)) and r["hay_mas"]
    assert len(auditoria.archivos(app.state.config.carpeta_registros)) == 3
    assert len(_ver(muestra)) == 60
    assert len(_ver(muestra, tipo="sesion_iniciada")) == 30 == len(_ver(muestra, tipo="acceso"))
    assert len(_ver(muestra, perfil="director")) == 20
    assert len(_ver(muestra, usuario="jose 1")) == 15
    assert len(_ver(muestra, grupo="5.º b")) == 48
    assert len(_ver(muestra, modulo="naive_bayes")) == 30
    nombre = next(m for m in muestra.get("/api/auditoria/opciones").json()["modulos"] if "Bayes" in m or "palabras" in m.lower())
    assert len(_ver(muestra, modulo=nombre)) == 30
    # Fechas: el inicio se incluye y el fin no; con zona horaria.
    f = _ver(muestra, desde="2026-02-01T10:00:00Z", hasta="2026-02-04T10:00:00Z")
    assert [x["momento"][:10] for x in f] == ["2026-02-03", "2026-02-02", "2026-02-01"]
    assert len(_ver(muestra, desde="2026-02-01T11:00:00+01:00", hasta="2026-02-04T11:00:00+01:00")) == 3
    f = _ver(muestra, desde="2026-02-01T00:00:00Z", perfil="docente", tipo="ejemplos", usuario="1")
    assert f and all(x["perfil"] == "docente" and x["usuario"] == "José 1" for x in f)
    for malo in ({"limite": 30}, {"limite": 5000}, {"tipo": "x"}, {"perfil": "x"}, {"desde": "ayer"}, {"centro_id": -1}):
        assert muestra.get("/api/auditoria", params=malo).status_code == 422


def test_lineas_rotas_y_lectura_por_bloques(tmp_path):
    for i in range(50):
        auditoria.registrar(tmp_path, "sesion_iniciada", usuario="ñandú " * 5 + str(i))
    ruta = auditoria.archivos(tmp_path)[0][1]
    esperado = list(reversed(ruta.read_bytes().split(b"\n")))
    for bloque in (1, 7, 100, 1 << 16):
        assert list(auditoria._lineas_desde_el_final(ruta, bloque)) == esperado
    with open(ruta, "ab") as f:
        f.write(b'{"momento": "2026\n[1]\n"x"\n\xff\xfe\n{"tipo":"sin momento"}\n')
    assert len(auditoria.buscar(tmp_path, 1000)[0]) == 50


def test_varios_hilos_no_mezclan_lineas(tmp_path):
    hilos = [threading.Thread(target=lambda k=k: [auditoria.registrar(tmp_path, "sesion_iniciada", usuario=f"{k}" * 100)
                                                  for _ in range(100)]) for k in range(8)]
    [h.start() for h in hilos]
    [h.join() for h in hilos]
    assert len(auditoria.buscar(tmp_path, 1000)[0]) == 800


# --- Conservar ---------------------------------------------------------------------------------------

def test_podar(app, tmp_path):
    carpeta = tmp_path / "r"
    for mes in ("2025-01", "2025-11", "2025-12", "2026-12"):
        auditoria.registrar(carpeta, "sesion_iniciada", momento=datetime.fromisoformat(f"{mes}-15"))
    assert auditoria.podar(carpeta, 0, datetime(2026, 12, 25)) == []
    assert sorted(auditoria.podar(carpeta, 12, datetime(2026, 12, 25))) == ["auditoria-2025-01.log", "auditoria-2025-11.log"]
    assert [m for m, _ in auditoria.archivos(carpeta)] == ["2026-12", "2025-12"]


def test_tareas_periodicas_podan(app):
    cfg = app.state.config
    auditoria.registrar(cfg.carpeta_registros, "sesion_iniciada", momento=datetime(2020, 1, 1))
    periodicas.vuelta(cfg, app.state.fabrica, app.state.motor, {})
    assert "2020-01" not in [m for m, _ in auditoria.archivos(cfg.carpeta_registros)]
