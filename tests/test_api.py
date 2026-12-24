def test_instalacion_solo_una_vez(admin, nuevo_cliente):
    assert admin.get("/api/estado").json()["instalado"] is True
    r = nuevo_cliente().post("/api/instalacion/admin", json={"usuario": "otro", "clave": "12345678"})
    assert r.status_code == 409
    assert r.json()["detail"]["error"] == "error.ya_instalado"


def test_csrf_sin_cabecera(app):
    from fastapi.testclient import TestClient
    r = TestClient(app).post("/api/sesion/usuario", json={"usuario": "x", "clave": "y"})
    assert r.status_code == 403
    assert r.json()["detail"]["error"] == "error.csrf"


def test_roles(admin, docente):
    assert docente.get("/api/sesion").json()["usuario"]["rol"] == "docente"
    assert docente.get("/api/admin/docentes").status_code == 403
    usuarios = [u["usuario"] for u in admin.get("/api/admin/docentes").json()]
    assert usuarios == ["admin", "ana"]


def test_no_se_puede_quitar_el_ultimo_admin(admin):
    yo = admin.get("/api/sesion").json()["usuario"]
    r = admin.patch(f"/api/admin/docentes/{yo['id']}", json={"activo": False})
    assert r.json()["detail"]["error"] == "error.ultimo_admin"


def test_docente_desactivado_pierde_la_sesion(admin, docente):
    ana = next(u for u in admin.get("/api/admin/docentes").json() if u["usuario"] == "ana")
    assert admin.patch(f"/api/admin/docentes/{ana['id']}", json={"activo": False}).status_code == 200
    assert docente.get("/api/grupos").status_code == 401


def test_grupo_y_proyecto_del_docente(admin, docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "1º ESO A"}).json()
    assert len(g["codigo"]) == 8
    p = docente.post(f"/api/grupos/{g['id']}/proyectos",
                     json={"nombre": "Frutas  Ana", "clave": "clave1234", "tipo": "imagen"})
    assert p.status_code == 201
    assert p.json()["nombre"] == "Frutas Ana"
    # El administrador lo ve todo; otro docente no.
    assert [x["nombre"] for x in admin.get("/api/admin/proyectos").json()] == ["Frutas Ana"]
    admin.post("/api/admin/docentes", json={"usuario": "luis", "clave": "clave-luis"})
    luis = nuevo_cliente()
    luis.post("/api/sesion/usuario", json={"usuario": "luis", "clave": "clave-luis"})
    assert luis.get("/api/grupos").json() == []
    assert luis.get(f"/api/grupos/{g['id']}/proyectos").status_code == 403
    assert luis.patch(f"/api/proyectos/{p.json()['id']}", json={"archivado": True}).status_code == 403


def test_alumno_entra_con_nombre_sin_tildes_ni_mayusculas(docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "2º"}).json()
    docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Canción Feliz", "clave": "claveabcd", "tipo": "audio"})
    alumno = nuevo_cliente()
    assert alumno.post("/api/sesion/proyecto", json={"nombre": "cancion  feliz", "clave": "mal"}).status_code == 401
    r = alumno.post("/api/sesion/proyecto", json={"nombre": "cancion  feliz", "clave": "claveabcd"})
    assert r.status_code == 200
    assert alumno.get("/api/proyecto").json()["tipo"] == "audio"
    # El alumnado no puede usar la API de docentes.
    assert alumno.get("/api/grupos").status_code == 401


def test_limite_de_intentos(docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "3º"}).json()
    docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Robot", "clave": "claveabcd", "tipo": "texto"})
    alumno = nuevo_cliente()
    for _ in range(5):
        assert alumno.post("/api/sesion/proyecto", json={"nombre": "robot", "clave": "x"}).status_code == 401
    r = alumno.post("/api/sesion/proyecto", json={"nombre": "robot", "clave": "claveabcd"})
    assert r.status_code == 429
    assert r.json()["detail"]["error"] == "error.demasiados_intentos"


def test_alta_de_alumnado_con_codigo(docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "4º"}).json()
    alumno = nuevo_cliente()
    datos = {"nombre": "Mis perros", "clave": "claveguau", "tipo": "imagen"}
    assert alumno.post("/api/proyectos/alta", json={**datos, "codigo_grupo": "ZZZZZZ"}).status_code == 404
    r = alumno.post("/api/proyectos/alta", json={**datos, "codigo_grupo": g["codigo"].lower()})
    assert r.status_code == 201
    assert alumno.get("/api/proyecto").json()["creado_por"] == "alumnado"
    otro = nuevo_cliente()
    r = otro.post("/api/proyectos/alta", json={**datos, "nombre": "MIS PERROS", "codigo_grupo": g["codigo"]})
    assert r.json()["detail"]["error"] == "error.proyecto_existe"
    assert [p["nombre"] for p in docente.get(f"/api/grupos/{g['id']}/proyectos").json()] == ["Mis perros"]


def test_archivar_cierra_sesiones_y_borrar_exige_archivado(docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "5º"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Gatos", "clave": "clavemiau", "tipo": "imagen"}).json()
    alumno = nuevo_cliente()
    alumno.post("/api/sesion/proyecto", json={"nombre": "gatos", "clave": "clavemiau"})
    assert docente.delete(f"/api/proyectos/{p['id']}").json()["detail"]["error"] == "error.archivar_antes_de_borrar"
    docente.patch(f"/api/proyectos/{p['id']}", json={"archivado": True})
    assert alumno.get("/api/proyecto").status_code == 401
    assert docente.delete(f"/api/proyectos/{p['id']}").status_code == 204
    assert docente.delete(f"/api/grupos/{g['id']}").status_code == 204


def test_cambio_de_clave_propia(docente, nuevo_cliente):
    r = docente.put("/api/sesion/clave", json={"actual": "mal", "nueva": "nueva-clave"})
    assert r.json()["detail"]["error"] == "error.clave_actual_incorrecta"
    assert docente.put("/api/sesion/clave", json={"actual": "clave-ana", "nueva": "nueva-clave"}).status_code == 204
    c = nuevo_cliente()
    assert c.post("/api/sesion/usuario", json={"usuario": "ana", "clave": "nueva-clave"}).status_code == 200


def test_cerrar_sesion(docente):
    assert docente.delete("/api/sesion").status_code == 204
    assert docente.get("/api/sesion").json() == {"tipo": None}


def test_docente_renombra_proyecto(docente, nuevo_cliente):
    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Viejo", "clave": "clave1234", "tipo": "texto"}).json()
    docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Otro", "clave": "clave1234", "tipo": "texto"})
    assert docente.patch(f"/api/proyectos/{p['id']}", json={"nombre": "otro"}).status_code == 409
    r = docente.patch(f"/api/proyectos/{p['id']}", json={"nombre": "Nuevo  nombre"})
    assert r.status_code == 200 and r.json()["nombre"] == "Nuevo nombre"
    alumno = nuevo_cliente()
    assert alumno.post("/api/sesion/proyecto", json={"nombre": "viejo", "clave": "clave1234"}).status_code == 401
    assert alumno.post("/api/sesion/proyecto", json={"nombre": "nuevo nombre", "clave": "clave1234"}).status_code == 200


def test_perfil_docente_y_preferencias_del_alumnado(docente, nuevo_cliente):
    estado = docente.get("/api/estado").json()
    assert estado["idiomas"][0] == {"codigo": "es", "nombre": "Español", "revisado": True}
    codigos = {i["codigo"]: i for i in estado["idiomas"]}
    assert codigos["en"]["nombre"] == "English"
    assert {"de", "fr", "it", "pt", "ca", "eu", "gl"} <= set(codigos)
    assert codigos["de"]["revisado"] is False  # traducción automática: lleva el aviso
    assert docente.put("/api/sesion/perfil", json={"idioma": "xx"}).status_code == 422
    assert docente.put("/api/sesion/perfil", json={"estilo_base": "rosa"}).status_code == 422
    r = docente.put("/api/sesion/perfil", json={"idioma": "en", "estilo_base": "oscuro", "estilo_color": "color"})
    assert r.status_code == 200 and r.json()["idioma"] == "en"
    assert docente.get("/api/sesion").json()["usuario"]["estilo_base"] == "oscuro"
    g = docente.post("/api/grupos", json={"nombre": "3º"}).json()
    docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Perros", "clave": "clave-perros", "tipo": "imagen"})
    alumno = nuevo_cliente()
    alumno.post("/api/sesion/proyecto", json={"nombre": "perros", "clave": "clave-perros"})
    prefs = alumno.get("/api/sesion").json()["proyecto"]["preferencias"]
    assert prefs == {"idioma": "en", "estilo_base": "oscuro", "estilo_color": "color"}
    # Volver a los valores del servidor.
    assert docente.put("/api/sesion/perfil", json={}).json()["estilo_color"] is None


def test_claves_de_proyecto_de_8_caracteres(docente):
    g = docente.post("/api/grupos", json={"nombre": "4º"}).json()
    r = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Corta", "clave": "1234567", "tipo": "texto"})
    assert r.status_code == 422


def test_tipos_mime_de_la_web(nuevo_cliente):
    # En Windows el registro puede asociar .js a text/plain; los tipos se fijan al arrancar.
    import mimetypes
    mimetypes.add_type("text/plain", ".js")   # simula ese registro
    from entrenamodelosml import principal
    import importlib
    importlib.reload(principal)
    c = nuevo_cliente()
    assert c.get("/js/app.js").headers["content-type"].startswith("text/javascript")
    assert c.get("/css/estilos.css").headers["content-type"].startswith("text/css")
    assert c.get("/locales/es.json").headers["content-type"].startswith("application/json")
