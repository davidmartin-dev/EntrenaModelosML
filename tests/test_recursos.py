"""Instrucciones en Markdown, recursos por proyecto y docente, y panel de seguimiento."""

from entrenamodelosml.almacen import MAX_INSTRUCCIONES, carpeta_proyecto


def _grupo(c, nombre="1º ESO A"):
    return c.post("/api/grupos", json={"nombre": nombre}).json()


def _proyecto(c, g, nombre, **extra):
    r = c.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": nombre, "clave": "clave1234", "tipo": "imagen", **extra})
    assert r.status_code == 201, r.text
    return r.json()


def _poner_datos(app, proyecto_id, archivos):
    base = carpeta_proyecto(app.state.config.datos, proyecto_id) / "datos"
    for ruta, contenido in archivos.items():
        f = base / ruta
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(contenido)


def test_instrucciones_al_crear_editar_y_ver_como_alumno(app, docente, nuevo_cliente):
    g = _grupo(docente)
    p = _proyecto(docente, g, "Gatos", instrucciones="# Reto\n\nHaz **tres** clases.")
    assert p["tiene_instrucciones"] is True
    archivo = carpeta_proyecto(app.state.config.datos, p["id"]) / "instrucciones.md"
    assert archivo.read_text(encoding="utf-8").startswith("# Reto")

    r = docente.put(f"/api/proyectos/{p['id']}/instrucciones", json={"texto": "Nuevo texto"})
    assert r.status_code == 200
    assert docente.get(f"/api/proyectos/{p['id']}/instrucciones").json()["texto"] == "Nuevo texto"

    alumno = nuevo_cliente()
    assert alumno.post("/api/sesion/proyecto", json={"nombre": "gatos", "clave": "clave1234"}).status_code == 200
    assert alumno.get("/api/proyecto/instrucciones").json()["texto"] == "Nuevo texto"
    assert alumno.get("/api/proyecto").json()["tiene_instrucciones"] is True
    # El alumnado no puede editarlas.
    assert alumno.put(f"/api/proyectos/{p['id']}/instrucciones", json={"texto": "x"}).status_code == 401

    # Un texto vacío las quita.
    docente.put(f"/api/proyectos/{p['id']}/instrucciones", json={"texto": "  "})
    assert not archivo.exists()


def test_instrucciones_limitadas_a_60000_caracteres(docente):
    g = _grupo(docente)
    r = docente.post(f"/api/grupos/{g['id']}/proyectos",
                     json={"nombre": "Largo", "clave": "clave1234", "tipo": "texto", "instrucciones": "a" * (MAX_INSTRUCCIONES + 1)})
    assert r.status_code == 422
    p = _proyecto(docente, g, "Justo", instrucciones="ñ" * MAX_INSTRUCCIONES)
    assert docente.put(f"/api/proyectos/{p['id']}/instrucciones", json={"texto": "b" * (MAX_INSTRUCCIONES + 1)}).status_code == 422


def test_otro_docente_no_ve_instrucciones_ajenas(admin, docente, nuevo_cliente):
    p = _proyecto(docente, _grupo(docente), "Privado", instrucciones="secreto")
    admin.post("/api/admin/docentes", json={"usuario": "luis", "clave": "clave-luis"})
    luis = nuevo_cliente()
    luis.post("/api/sesion/usuario", json={"usuario": "luis", "clave": "clave-luis"})
    assert luis.get(f"/api/proyectos/{p['id']}/instrucciones").status_code == 403
    assert admin.get(f"/api/proyectos/{p['id']}/instrucciones").json()["texto"] == "secreto"


def test_recursos_por_proyecto_y_por_docente(app, admin, docente):
    g = _grupo(docente)
    a = _proyecto(docente, g, "Animales")
    b = _proyecto(docente, g, "Frutas")
    _poner_datos(app, a["id"], {"perro/1.jpg": b"x" * 100, "perro/2.png": b"x" * 50, "gato/1.wav": b"x" * 30,
                                "gato/2.txt": b"hola"})
    _poner_datos(app, b["id"], {"pera/1.webp": b"x" * 10})

    lista = docente.get(f"/api/grupos/{g['id']}/proyectos").json()
    ra = next(p for p in lista if p["nombre"] == "Animales")["recursos"]
    assert ra == {"textos": 1, "imagenes": 2, "audios": 1, "numeros": 0, "bytes": 184}

    docentes = {u["usuario"]: u for u in admin.get("/api/admin/docentes").json()}
    ana = docentes["ana"]
    assert ana["num_grupos"] == 1 and ana["num_proyectos"] == 2
    assert ana["recursos"] == {"textos": 1, "imagenes": 3, "audios": 1, "numeros": 0, "bytes": 194}
    assert docentes["admin"]["num_proyectos"] == 0

    detalle = admin.get(f"/api/admin/docentes/{ana['id']}/proyectos").json()
    assert [p["nombre"] for p in detalle] == ["Animales", "Frutas"]
    assert detalle[0]["grupo_nombre"] == "1º ESO A" and detalle[0]["docente"] == "Ana"
    assert docente.get(f"/api/admin/docentes/{ana['id']}/proyectos").status_code == 403


def test_borrar_proyecto_borra_su_carpeta(app, docente):
    p = _proyecto(docente, _grupo(docente), "Temporal", instrucciones="hola")
    carpeta = carpeta_proyecto(app.state.config.datos, p["id"])
    assert carpeta.exists()
    docente.patch(f"/api/proyectos/{p['id']}", json={"archivado": True})
    assert docente.delete(f"/api/proyectos/{p['id']}").status_code == 204
    assert not carpeta.exists()


def test_panel_segun_rol(app, admin, docente, nuevo_cliente):
    g = _grupo(docente)
    p = _proyecto(docente, g, "Activo")
    _proyecto(docente, g, "Dormido")
    _poner_datos(app, p["id"], {"si/1.jpg": b"x" * 1000})
    alumno = nuevo_cliente()
    alumno.post("/api/sesion/proyecto", json={"nombre": "activo", "clave": "clave1234"})
    nuevo_cliente().post("/api/sesion/usuario", json={"usuario": "nadie", "clave": "mal"})

    d = docente.get("/api/panel").json()
    assert d["rol"] == "docente" and d["proyectos"] == 2 and d["proyectos_con_sesion"] == 1
    assert [x["nombre"] for x in d["actividad_reciente"]] == ["Activo"]
    assert [x["nombre"] for x in d["sin_actividad"]] == ["Dormido"]
    assert d["mas_pesados"][0]["nombre"] == "Activo" and d["recursos"]["imagenes"] == 1
    assert "disco" not in d and "intentos_fallidos_24h" not in d

    a = admin.get("/api/panel").json()
    assert a["rol"] == "admin" and a["docentes"] == 2 and a["proyectos"] == 2
    assert a["disco"]["total"] > 0 and a["intentos_fallidos_24h"] >= 1
    assert alumno.get("/api/panel").status_code == 401


def test_recursos_de_un_proyecto_de_numeros(docente, admin):
    g = _grupo(docente)
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Sensores", "clave": "clave1234", "tipo": "numeros"}).json()
    base = f"/api/proyectos/{p['id']}"
    c = docente.post(f"{base}/clases", json={"nombre": "quieto"}).json()
    docente.post(f"{base}/clases/{c['id']}/frases", json={"texto": "1;2\n3;4\n5;6"})
    r = docente.get(f"/api/grupos/{g['id']}/proyectos").json()[0]["recursos"]
    assert r["numeros"] == 3 and r["textos"] == 0 and r["bytes"] > 0
    assert next(u for u in admin.get("/api/admin/docentes").json() if u["usuario"] == "ana")["recursos"]["numeros"] == 3
    assert docente.get("/api/panel").json()["recursos"]["numeros"] == 3
