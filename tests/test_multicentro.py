"""Varios centros en una instalación (2.0, fase 6). Ver docs/adr/0015-multicentro.md.

Estas pruebas se escribieron antes que el código. Montan dos centros, cada uno con su director, un
docente, un grupo, un proyecto con ejemplos, un trabajo y un modelo, y comprueban:

- que **todas** las rutas de la API están clasificadas en la tabla de permisos de abajo (si aparece
  una ruta nueva sin clasificar, la prueba falla);
- que nadie del centro A alcanza nada del centro B por su identificador (404, como si no existiera);
- que los listados del director y del docente solo enseñan lo de su centro;
- que el administrador sí lo alcanza todo;
- los permisos propios del director (docentes, módulos y exportadores, caducidad, copias);
- la entrada del alumnado, las cuotas, la caducidad y las copias por centro.
"""

from __future__ import annotations

import io
import json
import time
import zipfile
from datetime import timedelta

import pytest
from sqlalchemy import select, update

from entrenamodelosml import caducidad
from entrenamodelosml.modelos import Centro, Modelo, Proyecto, Trabajo, ahora

FRASES = "hola\nbuenos días\nbuenas tardes\nhola qué tal\nhey hola\nbuenas noches"


# --- Montaje -----------------------------------------------------------------------------------

def _entrar(nuevo_cliente, usuario, clave):
    c = nuevo_cliente()
    r = c.post("/api/sesion/usuario", json={"usuario": usuario, "clave": clave})
    assert r.status_code == 200, r.text
    return c


def _montar_centro(admin, nuevo_cliente, app, centro_id, sufijo):
    """Director, docente, grupo, proyecto «Robots» con dos clases, un trabajo y un modelo."""
    r = admin.post("/api/admin/docentes", json={"usuario": f"dir{sufijo}", "nombre": f"Director {sufijo}",
                                                 "clave": "clave-director", "rol": "director",
                                                 "centro_id": centro_id})
    assert r.status_code == 201, r.text
    director_id = r.json()["id"]
    r = admin.post("/api/admin/docentes", json={"usuario": f"doc{sufijo}", "nombre": f"Docente {sufijo}",
                                                 "clave": "clave-docente", "centro_id": centro_id})
    assert r.status_code == 201, r.text
    docente_id = r.json()["id"]
    director = _entrar(nuevo_cliente, f"dir{sufijo}", "clave-director")
    docente = _entrar(nuevo_cliente, f"doc{sufijo}", "clave-docente")
    g = docente.post("/api/grupos", json={"nombre": f"Grupo {sufijo}"}).json()
    clave = f"clave-robots-{sufijo}"
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Robots", "clave": clave, "tipo": "texto"})
    assert p.status_code == 201, p.text
    p = p.json()
    alumno = nuevo_cliente()
    r = alumno.post("/api/sesion/proyecto", json={"nombre": "Robots", "clave": clave})
    assert r.status_code == 200, r.text
    assert r.json()["proyecto"]["id"] == p["id"]
    clases = []
    for nombre in ("saludos", "otros"):
        c = alumno.post(f"/api/proyectos/{p['id']}/clases", json={"nombre": nombre}).json()
        alumno.post(f"/api/proyectos/{p['id']}/clases/{c['id']}/frases", json={"texto": FRASES + nombre})
        clases.append(c["id"])
    muestra = alumno.get(f"/api/proyectos/{p['id']}/clases/{clases[0]}/ejemplos").json()[0]["id"]
    with app.state.fabrica() as s:
        t = Trabajo(proyecto_id=p["id"], modulo_id="texto_naive_bayes", estado="terminado", terminado=ahora())
        s.add(t)
        s.flush()
        m = Modelo(proyecto_id=p["id"], trabajo_id=t.id, nombre="Modelo 1", modulo_id="texto_naive_bayes",
                   clases=[{"nombre": "saludos", "ejemplos": 6}, {"nombre": "otros", "ejemplos": 6}])
        s.add(m)
        s.commit()
        trabajo_id, modelo_id = t.id, m.id
    return {"centro": centro_id, "director": director, "docente": docente, "alumno": alumno,
            "director_id": director_id, "docente_id": docente_id, "grupo": g["id"], "codigo": g["codigo"],
            "proyecto": p["id"], "clave": clave, "clase": clases[0], "muestra": muestra,
            "trabajo": trabajo_id, "modelo": modelo_id}


@pytest.fixture
def centros(app, admin, nuevo_cliente):
    lista = admin.get("/api/centros")
    assert lista.status_code == 200
    a_id = lista.json()[0]["id"]  # el «Centro por defecto»
    r = admin.post("/api/centros", json={"nombre": "IES Bravo"})
    assert r.status_code == 201, r.text
    b_id = r.json()["id"]
    return {"admin": admin, "A": _montar_centro(admin, nuevo_cliente, app, a_id, "a"),
            "B": _montar_centro(admin, nuevo_cliente, app, b_id, "b")}


# --- Tabla de permisos de todas las rutas --------------------------------------------------------
#
# Clase de cada ruta:
#   publica      sin sesión (estado, instalación, entrar)
#   sesion       cualquiera con sesión, sin recursos de otros (perfil, clave, operaciones)
#   alumnado     el proyecto abierto por el alumnado
#   instalacion  solo el administrador (módulos, exportadores, ajustes, copias y base de datos)
#   listado      listados filtrados por centro (se comprueban aparte)
#   recurso      recibe el identificador de algo de un centro: desde el otro centro, 404
#
# Para «recurso», `ids` dice qué identificador del centro B va en cada parámetro de la ruta.

RUTAS: dict[tuple[str, str], str] = {
    ("GET", "/api/estado"): "publica",
    ("POST", "/api/instalacion/admin"): "publica",
    ("POST", "/api/sesion/usuario"): "publica",
    ("POST", "/api/sesion/proyecto"): "publica",
    ("POST", "/api/proyectos/alta"): "publica",
    ("GET", "/api/sesion"): "sesion",
    ("DELETE", "/api/sesion"): "sesion",
    ("PUT", "/api/sesion/clave"): "sesion",
    ("PUT", "/api/sesion/perfil"): "sesion",
    ("GET", "/api/operaciones/{op}"): "sesion",
    ("GET", "/api/modulos/{id_}/saber-mas"): "sesion",
    ("GET", "/api/exportadores/{id_}/instrucciones"): "sesion",
    ("GET", "/api/proyecto"): "alumnado",
    ("GET", "/api/proyecto/instrucciones"): "alumnado",
    # Listados (ver test_listados_*)
    ("GET", "/api/admin/docentes"): "listado",
    ("GET", "/api/admin/proyectos"): "listado",
    ("GET", "/api/grupos"): "listado",
    ("GET", "/api/panel"): "listado",
    ("GET", "/api/cola"): "listado",
    ("GET", "/api/centros"): "listado",
    ("POST", "/api/grupos"): "listado",
    ("POST", "/api/admin/docentes"): "listado",
    ("GET", "/api/admin/tareas/{id_}"): "listado",
    ("GET", "/api/auditoria"): "listado",  # ver tests/test_auditoria.py
    ("GET", "/api/auditoria/opciones"): "listado",
    # Solo el administrador
    ("POST", "/api/centros"): "instalacion",
    ("GET", "/api/admin/modulos"): "instalacion",
    ("PATCH", "/api/admin/modulos/{id_}"): "instalacion",
    ("DELETE", "/api/admin/modulos/{id_}"): "instalacion",
    ("POST", "/api/admin/modulos/{id_}/probar"): "instalacion",
    ("GET", "/api/admin/modulos/{id_}/dependencias"): "instalacion",
    ("POST", "/api/admin/modulos/{id_}/dependencias"): "instalacion",
    ("GET", "/api/admin/modulos/{id_}/uso"): "instalacion",
    ("GET", "/api/admin/exportadores"): "instalacion",
    ("PATCH", "/api/admin/exportadores/{id_}"): "instalacion",
    ("DELETE", "/api/admin/exportadores/{id_}"): "instalacion",
    ("GET", "/api/admin/exportadores/{id_}/dependencias"): "instalacion",
    ("POST", "/api/admin/exportadores/{id_}/dependencias"): "instalacion",
    ("POST", "/api/admin/paquetes"): "instalacion",
    ("GET", "/api/admin/estado"): "instalacion",
    ("GET", "/api/admin/ajustes"): "instalacion",
    ("PATCH", "/api/admin/ajustes"): "instalacion",
    ("GET", "/api/admin/caducidad"): "instalacion",
    ("POST", "/api/admin/caducidad/aplicar"): "instalacion",
    ("GET", "/api/admin/copias"): "instalacion",
    ("POST", "/api/admin/copias"): "instalacion",
    ("GET", "/api/admin/copias/{nombre}"): "instalacion",
    ("DELETE", "/api/admin/copias/{nombre}"): "instalacion",
    ("GET", "/api/admin/bd"): "instalacion",
    ("POST", "/api/admin/bd/probar"): "instalacion",
    ("POST", "/api/admin/bd/migrar"): "instalacion",
}

# Recursos de un centro: ruta -> (parámetros con el identificador del centro B, quién puede en su centro).
# «docente» = el docente del grupo, el director y el administrador; «director» = director y admin;
# «admin» = solo el administrador, aunque sea de un centro; «proyecto» = además, el alumnado del proyecto.
RECURSOS: dict[tuple[str, str], tuple[dict, str]] = {
    ("PATCH", "/api/admin/docentes/{id_}"): ({"id_": "docente_id"}, "director"),
    ("GET", "/api/admin/docentes/{id_}/proyectos"): ({"id_": "docente_id"}, "director"),
    ("PATCH", "/api/grupos/{id_}"): ({"id_": "grupo"}, "docente"),
    ("DELETE", "/api/grupos/{id_}"): ({"id_": "grupo"}, "docente"),
    ("GET", "/api/grupos/{id_}/proyectos"): ({"id_": "grupo"}, "docente"),
    ("POST", "/api/grupos/{id_}/proyectos"): ({"id_": "grupo"}, "docente"),
    ("POST", "/api/grupos/{id_}/proyectos/importar"): ({"id_": "grupo"}, "docente"),
    ("PATCH", "/api/proyectos/{id_}"): ({"id_": "proyecto"}, "docente"),
    ("DELETE", "/api/proyectos/{id_}"): ({"id_": "proyecto"}, "docente"),
    ("GET", "/api/proyectos/{id_}/instrucciones"): ({"id_": "proyecto"}, "docente"),
    ("PUT", "/api/proyectos/{id_}/instrucciones"): ({"id_": "proyecto"}, "docente"),
    ("GET", "/api/proyectos/{pid}"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/clases"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/clases"): ({"pid": "proyecto"}, "proyecto"),
    ("PATCH", "/api/proyectos/{pid}/clases/{cid}"): ({"pid": "proyecto", "cid": "clase"}, "proyecto"),
    ("DELETE", "/api/proyectos/{pid}/clases/{cid}"): ({"pid": "proyecto", "cid": "clase"}, "proyecto"),
    ("PUT", "/api/proyectos/{pid}/clases/orden"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/clases/{cid}/ejemplos"): ({"pid": "proyecto", "cid": "clase"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/clases/{cid}/ejemplos"): ({"pid": "proyecto", "cid": "clase"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/clases/{cid}/frases"): ({"pid": "proyecto", "cid": "clase"}, "proyecto"),
    ("PUT", "/api/proyectos/{pid}/columnas"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/importar"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/ejemplos/mover"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/ejemplos/papelera"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/ejemplos/{mid}/archivo"): ({"pid": "proyecto", "mid": "muestra"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/ejemplos/{mid}/miniatura"): ({"pid": "proyecto", "mid": "muestra"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/papelera"): ({"pid": "proyecto"}, "proyecto"),
    ("DELETE", "/api/proyectos/{pid}/papelera"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/papelera/restaurar"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/papelera/borrar"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/exportar"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/microbit"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/microbit/{papel}"): ({"pid": "proyecto", "papel": "=registro"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/cyberpi"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/cyberpi/{parte}"): ({"pid": "proyecto", "parte": "=lector"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/kits/arduino"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/kits/microbit"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/kits/arduino/programa"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/kits/microbit/programa"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/algoritmos"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/estimar"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/entrenar"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/trabajos"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/trabajos/{id_}"): ({"id_": "trabajo"}, "proyecto"),
    ("POST", "/api/trabajos/{id_}/cancelar"): ({"id_": "trabajo"}, "proyecto"),
    ("POST", "/api/trabajos/{id_}/pausar"): ({"id_": "trabajo"}, "proyecto"),
    ("POST", "/api/trabajos/{id_}/reanudar"): ({"id_": "trabajo"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/modelos"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/modelos/{mid}"): ({"pid": "proyecto", "mid": "modelo"}, "proyecto"),
    ("PATCH", "/api/proyectos/{pid}/modelos/{mid}"): ({"pid": "proyecto", "mid": "modelo"}, "proyecto"),
    ("DELETE", "/api/proyectos/{pid}/modelos/{mid}"): ({"pid": "proyecto", "mid": "modelo"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/pruebas"): ({"pid": "proyecto"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/probar"): ({"pid": "proyecto"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/modelos/{mid}/descargas"): ({"pid": "proyecto", "mid": "modelo"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/modelos/{mid}/graficos"): ({"pid": "proyecto", "mid": "modelo"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/modelos/{mid}/graficos/{tipo}.svg"):
        ({"pid": "proyecto", "mid": "modelo", "tipo": "=palabras"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/modelos/{mid}/recorrido"): ({"pid": "proyecto", "mid": "modelo"}, "proyecto"),
    ("POST", "/api/proyectos/{pid}/modelos/{mid}/explicar"): ({"pid": "proyecto", "mid": "modelo"}, "proyecto"),
    ("GET", "/api/proyectos/{pid}/modelos/{mid}/descargar/{destino}"):
        ({"pid": "proyecto", "mid": "modelo", "destino": "=python"}, "proyecto"),
    # Centros
    ("GET", "/api/centros/{cid}"): ({"cid": "centro"}, "director"),
    ("PATCH", "/api/centros/{cid}"): ({"cid": "centro"}, "admin"),
    ("DELETE", "/api/centros/{cid}"): ({"cid": "centro"}, "admin"),
    ("PATCH", "/api/centros/{cid}/ajustes"): ({"cid": "centro"}, "director"),
    ("GET", "/api/centros/{cid}/modulos"): ({"cid": "centro"}, "director"),
    ("PATCH", "/api/centros/{cid}/modulos/{id_}"): ({"cid": "centro", "id_": "=texto_naive_bayes"}, "director"),
    ("PATCH", "/api/centros/{cid}/exportadores/{id_}"): ({"cid": "centro", "id_": "=python"}, "director"),
    ("GET", "/api/centros/{cid}/caducidad"): ({"cid": "centro"}, "director"),
    ("GET", "/api/centros/{cid}/copias"): ({"cid": "centro"}, "director"),
    ("POST", "/api/centros/{cid}/copias"): ({"cid": "centro"}, "director"),
    ("GET", "/api/centros/{cid}/copias/{nombre}"): ({"cid": "centro", "nombre": "=copia-centro-x.zip"}, "director"),
    ("DELETE", "/api/centros/{cid}/copias/{nombre}"): ({"cid": "centro", "nombre": "=copia-centro-x.zip"}, "director"),
}

# Cuerpo válido de cada petición, para que la respuesta dependa del permiso y no de un 422.
SELECCION = {"ids": [1]}
CUERPOS: dict[tuple[str, str], dict] = {
    ("PATCH", "/api/admin/docentes/{id_}"): {"json": {"nombre": "Cambiado"}},
    ("PATCH", "/api/grupos/{id_}"): {"json": {"nombre": "Cambiado"}},
    ("POST", "/api/grupos/{id_}/proyectos"): {"json": {"nombre": "Intruso", "clave": "clave-intruso", "tipo": "texto"}},
    ("POST", "/api/grupos/{id_}/proyectos/importar"): {
        "files": {"archivo": ("p.zip", b"PK\x05\x06" + b"\0" * 18, "application/zip")},
        "data": {"nombre": "Intruso", "clave": "clave-intruso", "tipo": "texto"}},
    ("PATCH", "/api/proyectos/{id_}"): {"json": {"nombre": "Cambiado"}},
    ("PUT", "/api/proyectos/{id_}/instrucciones"): {"json": {"texto": "intruso"}},
    ("POST", "/api/proyectos/{pid}/clases"): {"json": {"nombre": "intrusa"}},
    ("PATCH", "/api/proyectos/{pid}/clases/{cid}"): {"json": {"nombre": "intrusa"}},
    ("PUT", "/api/proyectos/{pid}/clases/orden"): {"json": {"ids": [1, 2]}},
    ("POST", "/api/proyectos/{pid}/clases/{cid}/ejemplos"): {
        "files": {"archivos": ("a.txt", b"hola", "text/plain")}},
    ("POST", "/api/proyectos/{pid}/clases/{cid}/frases"): {"json": {"texto": "intrusa"}},
    ("PUT", "/api/proyectos/{pid}/columnas"): {"json": {"columnas": ["a"]}},
    ("POST", "/api/proyectos/{pid}/importar"): {
        "files": {"archivo": ("p.zip", b"PK\x05\x06" + b"\0" * 18, "application/zip")}},
    ("POST", "/api/proyectos/{pid}/ejemplos/mover"): {"json": {"ids": [1], "clase_id": 1}},
    ("POST", "/api/proyectos/{pid}/ejemplos/papelera"): {"json": SELECCION},
    ("POST", "/api/proyectos/{pid}/papelera/restaurar"): {"json": SELECCION},
    ("POST", "/api/proyectos/{pid}/papelera/borrar"): {"json": SELECCION},
    ("POST", "/api/proyectos/{pid}/estimar"): {"json": {"modulo_id": "texto_naive_bayes"}},
    ("POST", "/api/proyectos/{pid}/entrenar"): {"json": {"modulo_id": "texto_naive_bayes"}},
    ("PATCH", "/api/proyectos/{pid}/modelos/{mid}"): {"json": {"nombre": "Cambiado"}},
    ("POST", "/api/proyectos/{pid}/probar"): {"data": {"modelos": "1", "texto": "hola"}},
    ("POST", "/api/proyectos/{pid}/modelos/{mid}/recorrido"): {"json": {"valores": [1, 2]}},
    ("POST", "/api/proyectos/{pid}/modelos/{mid}/explicar"): {"data": {"texto": "hola"}},
    ("PATCH", "/api/centros/{cid}"): {"json": {"nombre": "Cambiado"}},
    ("PATCH", "/api/centros/{cid}/ajustes"): {"json": {"caducidad_archivar_dias": 30}},
    ("PATCH", "/api/centros/{cid}/modulos/{id_}"): {"json": {"habilitado": False}},
    ("PATCH", "/api/centros/{cid}/exportadores/{id_}"): {"json": {"habilitado": False}},
}


def _rutas_api(app) -> set[tuple[str, str]]:
    return {(metodo.upper(), ruta) for ruta, ops in app.openapi()["paths"].items() if ruta.startswith("/api/")
            for metodo in ops}


def _url(plantilla: str, ids: dict, centro: dict) -> str:
    url = plantilla
    for param, origen in ids.items():
        valor = origen[1:] if origen.startswith("=") else centro[origen]
        url = url.replace("{" + param + "}", str(valor))
    return url


def _pedir(cliente, metodo, plantilla, url):
    return cliente.request(metodo, url, **CUERPOS.get((metodo, plantilla), {}))


def test_todas_las_rutas_estan_clasificadas(app):
    clasificadas = set(RUTAS) | set(RECURSOS)
    assert not (set(RUTAS) & set(RECURSOS))
    sin_clasificar = _rutas_api(app) - clasificadas
    assert not sin_clasificar, f"rutas sin clasificar en tests/test_multicentro.py: {sorted(sin_clasificar)}"
    assert not clasificadas - _rutas_api(app), "la tabla nombra rutas que ya no existen"


@pytest.mark.parametrize("quien", ["director", "docente", "alumno"])
def test_nada_de_otro_centro_por_su_identificador(centros, quien):
    """Director, docente y alumnado del centro A no alcanzan nada del centro B: 404 (o 401 si la ruta
    no es para el alumnado)."""
    a, b = centros["A"], centros["B"]
    fallos = []
    for (metodo, plantilla), (ids, quien_puede) in RECURSOS.items():
        r = _pedir(a[quien], metodo, plantilla, _url(plantilla, ids, b))
        # Las rutas de docentes piden antes una sesión de docente: el alumnado recibe 401.
        esperado = 401 if quien == "alumno" and quien_puede != "proyecto" else 404
        if r.status_code != esperado:
            fallos.append(f"{metodo} {plantilla}: {r.status_code} {r.text[:120]}")
    assert not fallos, "\n".join(fallos)
    # Y el centro B sigue intacto.
    p = centros["admin"].get(f"/api/proyectos/{b['proyecto']}").json()
    assert p["nombre"] == "Robots"
    assert len(centros["admin"].get(f"/api/proyectos/{b['proyecto']}/clases").json()["clases"]) == 2


def test_rutas_de_instalacion_solo_para_el_administrador(centros):
    a = centros["A"]
    for (metodo, plantilla), clase in RUTAS.items():
        if clase != "instalacion":
            continue
        url = plantilla.replace("{id_}", "texto_naive_bayes").replace("{nombre}", "copia-x.zip")
        for quien in ("director", "docente"):
            r = a[quien].request(metodo, url, json={})
            assert r.status_code == 403, f"{quien} {metodo} {plantilla}: {r.status_code}"
        r = a["alumno"].request(metodo, url, json={})
        assert r.status_code == 401, f"alumno {metodo} {plantilla}: {r.status_code}"


def test_el_administrador_alcanza_todos_los_centros(centros):
    admin, b = centros["admin"], centros["B"]
    for (metodo, plantilla), (ids, _) in RECURSOS.items():
        if metodo != "GET" or "copias/{nombre}" in plantilla:
            continue
        r = admin.get(_url(plantilla, ids, b))
        assert r.status_code not in (401, 403, 404), f"GET {plantilla}: {r.status_code} {r.text[:120]}"


def test_cada_uno_alcanza_lo_suyo(centros):
    """En su propio centro, las mismas rutas de lectura responden a quien corresponde."""
    for nombre in ("A", "B"):
        c = centros[nombre]
        for (metodo, plantilla), (ids, quien_puede) in RECURSOS.items():
            # Las descargas necesitan un modelo entrenado de verdad (aquí es una fila sin archivos).
            if metodo != "GET" or "copias/{nombre}" in plantilla or "descargar/" in plantilla or "/graficos" in plantilla:
                continue
            url = _url(plantilla, ids, c)
            esperados = {"admin": ("director",), "director": ("director",),
                         "docente": ("director", "docente"),
                         "proyecto": ("director", "docente", "alumno")}[quien_puede]
            if quien_puede == "admin":
                esperados = ()
            for quien in ("director", "docente", "alumno"):
                r = c[quien].get(url)
                if quien in esperados:
                    # El proyecto de la prueba es de texto: micro:bit, CyberPi y los kits pasan el permiso y responden que es solo para números.
                    esperado = 409 if "/microbit" in plantilla or "/cyberpi" in plantilla or "/kits/" in plantilla else 200
                    assert r.status_code == esperado, f"{nombre} {quien} GET {plantilla}: {r.status_code} {r.text[:120]}"
                else:
                    assert r.status_code in (401, 403), f"{nombre} {quien} GET {plantilla}: {r.status_code}"


# --- Listados filtrados por centro --------------------------------------------------------------

def test_listados_del_director(centros):
    a, b = centros["A"], centros["B"]
    d = a["director"]
    usuarios = {u["usuario"] for u in d.get("/api/admin/docentes").json()}
    assert usuarios == {"dira", "doca"}  # ni el administrador ni nadie del centro B
    proyectos = d.get("/api/admin/proyectos").json()
    assert [p["id"] for p in proyectos] == [a["proyecto"]]
    assert [g["id"] for g in d.get("/api/grupos").json()] == [a["grupo"]]
    assert [c["id"] for c in d.get("/api/centros").json()] == [a["centro"]]
    panel = d.get("/api/panel").json()
    assert panel["rol"] == "director" and panel["proyectos"] == 1 and panel["docentes"] == 2
    assert "disco" not in panel and "identidades_con_fallos" not in panel
    assert panel["centro"]["id"] == a["centro"]
    cola = d.get("/api/cola").json()
    assert {t["id"] for t in cola["trabajos"]} <= {a["trabajo"]}
    grupo = d.get("/api/grupos").json()[0]["nombre"]
    assert all(t["centro_nombre"] == panel["centro"]["nombre"] and t["grupo_nombre"] == grupo for t in cola["trabajos"])
    assert b["trabajo"] not in {t["id"] for t in cola["trabajos"]}


def test_listados_del_docente(centros):
    a = centros["A"]
    d = a["docente"]
    assert d.get("/api/admin/docentes").status_code == 403
    assert d.get("/api/admin/proyectos").status_code == 403
    assert d.get("/api/centros").status_code == 403
    assert [g["id"] for g in d.get("/api/grupos").json()] == [a["grupo"]]
    assert d.get("/api/panel").json()["proyectos"] == 1


def test_listados_del_administrador(centros):
    admin = centros["admin"]
    assert len(admin.get("/api/admin/proyectos").json()) == 2
    assert len(admin.get("/api/grupos").json()) == 2
    centros_lista = admin.get("/api/centros").json()
    assert len(centros_lista) == 2 and all("proyectos" in c and "docentes" in c for c in centros_lista)
    assert {u["usuario"] for u in admin.get("/api/admin/docentes").json()} >= {"admin", "dira", "dirb"}
    solo_b = admin.get(f"/api/admin/docentes?centro_id={centros['B']['centro']}").json()
    assert {u["usuario"] for u in solo_b} == {"dirb", "docb"}
    panel = admin.get("/api/panel").json()
    assert panel["proyectos"] == 2 and "disco" in panel
    panel_b = admin.get(f"/api/panel?centro_id={centros['B']['centro']}").json()
    assert panel_b["proyectos"] == 1 and panel_b["centro"]["id"] == centros["B"]["centro"]


# --- Lo que puede y no puede el director -----------------------------------------------------------

def test_director_gestiona_docentes_de_su_centro(centros, nuevo_cliente):
    a, b = centros["A"], centros["B"]
    d = a["director"]
    # Crea docentes: siempre en su centro, aunque pida otro.
    r = d.post("/api/admin/docentes", json={"usuario": "nueva", "nombre": "Nueva", "clave": "clave-nueva",
                                            "centro_id": b["centro"]})
    assert r.status_code == 201, r.text
    assert r.json()["centro_id"] == a["centro"]
    # No nombra administradores ni directores.
    for rol in ("admin", "director"):
        r = d.post("/api/admin/docentes", json={"usuario": f"x{rol}", "clave": "clave-xxxxx", "rol": rol})
        assert r.status_code == 403
    r = d.patch(f"/api/admin/docentes/{a['docente_id']}", json={"rol": "director"})
    assert r.status_code == 403
    # Da de baja y cambia la clave de un docente de su centro.
    r = d.patch(f"/api/admin/docentes/{a['docente_id']}", json={"activo": False})
    assert r.status_code == 200
    r = nuevo_cliente().post("/api/sesion/usuario", json={"usuario": "doca", "clave": "clave-docente"})
    assert r.status_code == 401
    # No toca al administrador aunque su centro «de casa» sea el mismo.
    admin_id = next(u["id"] for u in centros["admin"].get("/api/admin/docentes").json() if u["usuario"] == "admin")
    assert d.patch(f"/api/admin/docentes/{admin_id}", json={"nombre": "x"}).status_code in (403, 404)
    # Ni a sí mismo como director (no se puede quitar el cargo).
    assert d.patch(f"/api/admin/docentes/{a['director_id']}", json={"rol": "docente"}).status_code == 403
    # Usuario ya usado en otro centro: el nombre de usuario es único en la instalación.
    r = d.post("/api/admin/docentes", json={"usuario": "docb", "clave": "clave-xxxxx"})
    assert r.status_code == 409


def test_director_gestiona_grupos_y_proyectos_de_su_centro(centros):
    a = centros["A"]
    d = a["director"]
    r = d.post("/api/grupos", json={"nombre": "Para Ana", "docente_id": a["docente_id"]})
    assert r.status_code == 201
    r = d.post("/api/grupos", json={"nombre": "Intruso", "docente_id": centros["B"]["docente_id"]})
    assert r.status_code == 404
    r = d.patch(f"/api/proyectos/{a['proyecto']}", json={"cuota_mb": 50})
    assert r.status_code == 200
    # No mueve un proyecto a un grupo de otro centro.
    r = d.patch(f"/api/proyectos/{a['proyecto']}", json={"grupo_id": centros["B"]["grupo"]})
    assert r.status_code == 404


def test_el_docente_no_ve_otros_docentes_ni_su_centro(centros):
    a = centros["A"]
    assert a["docente"].get(f"/api/centros/{a['centro']}").status_code == 403
    assert a["docente"].patch(f"/api/admin/docentes/{a['director_id']}", json={"nombre": "x"}).status_code == 403


def test_solo_el_administrador_gestiona_centros(centros):
    admin, a, b = centros["admin"], centros["A"], centros["B"]
    assert a["director"].post("/api/centros", json={"nombre": "Otro"}).status_code == 403
    assert a["director"].patch(f"/api/centros/{a['centro']}", json={"nombre": "Otro"}).status_code == 403
    r = admin.patch(f"/api/centros/{b['centro']}", json={"nombre": "IES Bravo Murillo"})
    assert r.status_code == 200 and r.json()["nombre"] == "IES Bravo Murillo"
    # Un centro con cuentas no se borra.
    assert admin.delete(f"/api/centros/{b['centro']}").status_code == 409
    vacio = admin.post("/api/centros", json={"nombre": "Vacío"}).json()
    assert admin.delete(f"/api/centros/{vacio['id']}").status_code == 204
    # El administrador nombra directores y cambia de centro a quien no tiene grupos.
    r = admin.post("/api/admin/docentes", json={"usuario": "suelto", "clave": "clave-suelto",
                                                 "centro_id": a["centro"]})
    uid = r.json()["id"]
    r = admin.patch(f"/api/admin/docentes/{uid}", json={"centro_id": b["centro"], "rol": "director"})
    assert r.status_code == 200 and r.json()["centro_id"] == b["centro"] and r.json()["rol"] == "director"
    # Quien tiene grupos no cambia de centro.
    r = admin.patch(f"/api/admin/docentes/{a['docente_id']}", json={"centro_id": b["centro"]})
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.cuenta_con_grupos"
    # Un director necesita centro.
    r = admin.post("/api/admin/docentes", json={"usuario": "sincentro", "clave": "clave-xxxxx",
                                                 "rol": "director", "centro_id": 999})
    assert r.status_code == 404


def test_centro_desactivado_no_deja_entrar(centros, nuevo_cliente):
    admin, b = centros["admin"], centros["B"]
    assert admin.patch(f"/api/centros/{b['centro']}", json={"activo": False}).status_code == 200
    def error(ruta, **datos):
        r = nuevo_cliente().post(ruta, json=datos)
        return r.status_code, r.json()["detail"]["error"], "emml_sesion" in r.cookies

    deshabilitado = (403, "error.centro_deshabilitado", False)
    incorrectas = (401, "error.credenciales_incorrectas", False)
    assert error("/api/sesion/usuario", usuario="docb", clave="clave-docente") == deshabilitado
    assert error("/api/sesion/proyecto", nombre="Robots", clave=b["clave"]) == deshabilitado
    assert error("/api/proyectos/alta", codigo_grupo=b["codigo"], nombre="Nuevo", clave="clave-nuevo", tipo="texto") == deshabilitado
    # Sin la contraseña correcta no se dice nada del centro ni de si la cuenta existe.
    assert error("/api/sesion/usuario", usuario="docb", clave="otra-clave") == incorrectas
    assert error("/api/sesion/proyecto", nombre="Robots", clave="otra-clave") == incorrectas
    # Las sesiones abiertas dejan de valer.
    assert b["docente"].get("/api/grupos").status_code == 401
    assert b["alumno"].get("/api/proyecto").status_code == 401
    # El centro A sigue funcionando.
    assert centros["A"]["docente"].get("/api/grupos").status_code == 200


# --- Módulos y exportadores por centro --------------------------------------------------------------

def _ids_algoritmos(cliente, pid):
    return {m["id"] for m in cliente.get(f"/api/proyectos/{pid}/algoritmos").json()["algoritmos"]}


def test_director_deshabilita_modulos_y_exportadores_en_su_centro(centros):
    admin, a, b = centros["admin"], centros["A"], centros["B"]
    d = a["director"]
    lista = d.get(f"/api/centros/{a['centro']}/modulos").json()
    assert {"modulos", "exportadores"} <= set(lista)
    modulo = next(m for m in lista["modulos"] if m["habilitado_instalacion"] and "texto" in m["tipos"])
    assert modulo["habilitado"] is True
    assert modulo["id"] in _ids_algoritmos(a["alumno"], a["proyecto"])

    r = d.patch(f"/api/centros/{a['centro']}/modulos/{modulo['id']}", json={"habilitado": False})
    assert r.status_code == 200
    assert modulo["id"] not in _ids_algoritmos(a["alumno"], a["proyecto"])
    assert modulo["id"] in _ids_algoritmos(b["alumno"], b["proyecto"])  # el otro centro no cambia
    r = a["alumno"].post(f"/api/proyectos/{a['proyecto']}/estimar", json={"modulo_id": modulo["id"]})
    assert r.status_code in (404, 409)

    # Exportadores: el destino desaparece en su centro.
    exp = next(e for e in lista["exportadores"] if e["habilitado_instalacion"])
    assert d.patch(f"/api/centros/{a['centro']}/exportadores/{exp['id']}",
                   json={"habilitado": False}).status_code == 200
    ids_a = {e["id"] for e in d.get(f"/api/centros/{a['centro']}/modulos").json()["exportadores"] if e["habilitado"]}
    assert exp["id"] not in ids_a
    ids_b = {e["id"] for e in admin.get(f"/api/centros/{b['centro']}/modulos").json()["exportadores"]
             if e["habilitado"]}
    assert exp["id"] in ids_b

    # Lo que el administrador no tiene habilitado no lo habilita el director.
    no_habilitado = next((m for m in lista["modulos"] if not m["habilitado_instalacion"]), None)
    if no_habilitado:
        r = d.patch(f"/api/centros/{a['centro']}/modulos/{no_habilitado['id']}", json={"habilitado": True})
        assert r.status_code == 409
    # Un módulo que no existe.
    assert d.patch(f"/api/centros/{a['centro']}/modulos/no_existe", json={"habilitado": False}).status_code == 404


# --- Entrada del alumnado ---------------------------------------------------------------------------

def test_mismo_nombre_de_proyecto_en_dos_centros(centros, nuevo_cliente):
    a, b = centros["A"], centros["B"]
    for c in (a, b):
        r = nuevo_cliente().post("/api/sesion/proyecto", json={"nombre": "robots", "clave": c["clave"]})
        assert r.status_code == 200 and r.json()["proyecto"]["id"] == c["proyecto"]
    # Dentro de un centro el nombre sigue siendo único.
    r = a["docente"].post(f"/api/grupos/{a['grupo']}/proyectos",
                          json={"nombre": "ROBOTS", "clave": "clave-otra-1", "tipo": "texto"})
    assert r.status_code == 409
    # Mismo nombre y misma clave en dos centros: se pide cambiar la clave.
    a["docente"].patch(f"/api/proyectos/{a['proyecto']}", json={"clave": b["clave"]})
    r = nuevo_cliente().post("/api/sesion/proyecto", json={"nombre": "Robots", "clave": b["clave"]})
    assert r.status_code == 409 and r.json()["detail"]["error"] == "error.proyecto_ambiguo"


def test_alta_con_codigo_de_grupo_va_a_su_centro(centros, nuevo_cliente, app):
    b = centros["B"]
    c = nuevo_cliente()
    r = c.post("/api/proyectos/alta", json={"codigo_grupo": b["codigo"], "nombre": "Robots",
                                            "clave": "clave-nueva-1", "tipo": "texto"})
    assert r.status_code == 409  # «Robots» ya existe en el centro B
    r = c.post("/api/proyectos/alta", json={"codigo_grupo": b["codigo"], "nombre": "Drones",
                                            "clave": "clave-nueva-1", "tipo": "texto"})
    assert r.status_code == 201
    with app.state.fabrica() as s:
        assert s.get(Proyecto, r.json()["proyecto"]["id"]).centro_id == b["centro"]
    # El mismo nombre en el centro A sí se puede.
    r = nuevo_cliente().post("/api/proyectos/alta", json={"codigo_grupo": centros["A"]["codigo"], "nombre": "Drones",
                                                          "clave": "clave-nueva-2", "tipo": "texto"})
    assert r.status_code == 201


# --- Cuotas, caducidad y copias por centro ----------------------------------------------------------

def test_cuotas_del_centro(centros):
    admin, a, b = centros["admin"], centros["A"], centros["B"]
    # Solo el administrador fija las cuotas.
    r = a["director"].patch(f"/api/centros/{a['centro']}/ajustes", json={"cuota_centro_mb": 10})
    assert r.status_code == 403
    r = admin.patch(f"/api/centros/{b['centro']}/ajustes", json={"cuota_centro_mb": 1, "cuota_proyecto_mb": 20})
    assert r.status_code == 200
    centro = admin.get(f"/api/centros/{b['centro']}").json()
    assert centro["ajustes"]["cuota_centro_mb"] == 1 and centro["uso"]["bytes"] > 0
    # La cuota por defecto de los proyectos del centro se ve en el proyecto.
    clases = b["alumno"].get(f"/api/proyectos/{b['proyecto']}/clases").json()
    assert clases["cuota"] == 20 * 1024 * 1024
    clases_a = a["alumno"].get(f"/api/proyectos/{a['proyecto']}/clases").json()
    assert clases_a["cuota"] != 20 * 1024 * 1024
    # Superar la del centro (1 MB) rechaza ejemplos.
    rechazos = []
    for vuelta in range(4):
        texto = "\n".join(f"{vuelta}-{i}-" + "x" * 900 for i in range(400))
        r = b["alumno"].post(f"/api/proyectos/{b['proyecto']}/clases/{b['clase']}/frases", json={"texto": texto})
        rechazos += [x["motivo"] for x in r.json().get("rechazadas", [])]
    assert "error.cuota_centro_superada" in rechazos


def test_caducidad_por_centro(centros, app):
    admin, a, b = centros["admin"], centros["A"], centros["B"]
    r = b["director"].patch(f"/api/centros/{b['centro']}/ajustes", json={"caducidad_archivar_dias": 30})
    assert r.status_code == 200
    with app.state.fabrica() as s:
        s.execute(update(Proyecto).values(ultimo_acceso=ahora() - timedelta(days=60)))
        s.execute(update(Trabajo).values(estado="terminado"))
        s.commit()
    vista = b["director"].get(f"/api/centros/{b['centro']}/caducidad").json()
    assert [p["id"] for p in vista["archivar"]] == [b["proyecto"]]
    with app.state.fabrica() as s:
        r = caducidad.aplicar(app.state.config, s)
    assert r["archivados"] == ["Robots"]  # solo el del centro B; el A usa la de la instalación (0 = nunca)
    with app.state.fabrica() as s:
        assert s.get(Proyecto, b["proyecto"]).archivado and not s.get(Proyecto, a["proyecto"]).archivado


def _esperar_tarea(cliente, id_):
    for _ in range(200):
        t = cliente.get(f"/api/admin/tareas/{id_}").json()
        if t["estado"] != "en_curso":
            return t
        time.sleep(0.05)
    raise AssertionError("la tarea no termina")


def test_copia_del_centro(centros, tmp_path):
    a, b = centros["A"], centros["B"]
    d = b["director"]
    r = d.post(f"/api/centros/{b['centro']}/copias")
    assert r.status_code == 202
    t = _esperar_tarea(d, r.json()["tarea"])
    assert t["estado"] == "correcto", t
    # El director del centro A no ve la tarea del B.
    assert a["director"].get(f"/api/admin/tareas/{r.json()['tarea']}").status_code == 404
    lista = d.get(f"/api/centros/{b['centro']}/copias").json()["copias"]
    assert len(lista) == 1
    assert a["director"].get(f"/api/centros/{a['centro']}/copias").json()["copias"] == []
    contenido = d.get(f"/api/centros/{b['centro']}/copias/{lista[0]['nombre']}").content
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        proyectos = [json.loads(x) for x in z.read("bd/proyectos.jsonl").splitlines()]
        usuarios = {json.loads(x)["usuario"] for x in z.read("bd/usuarios.jsonl").splitlines()}
        centros_copia = [json.loads(x)["id"] for x in z.read("bd/centros.jsonl").splitlines()]
        nombres = z.namelist()
    assert [p["id"] for p in proyectos] == [b["proyecto"]]
    assert usuarios == {"dirb", "docb"}
    assert centros_copia == [b["centro"]]
    assert not any(n.startswith(f"datos/proyectos/{a['proyecto']}/") for n in nombres)
    assert "bd/sesiones.jsonl" not in nombres
    assert d.delete(f"/api/centros/{b['centro']}/copias/{lista[0]['nombre']}").status_code == 204


def test_copia_del_centro_se_restaura_en_una_instalacion_vacia(centros, app, tmp_path):
    from entrenamodelosml import copias
    from entrenamodelosml.config import Config

    b = centros["B"]
    ruta = copias.crear(app.state.config, app.state.motor, centro_id=b["centro"])
    cfg = Config(datos=tmp_path / "nueva", bd_url=f"sqlite:///{tmp_path / 'nueva.db'}")
    (tmp_path / "nueva").mkdir()
    r = copias.restaurar(cfg, ruta)
    assert r["filas"]["proyectos"] == 1
    from entrenamodelosml.db import crear_motor, fabrica_sesiones
    motor = crear_motor(cfg.url_bd)
    with fabrica_sesiones(motor)() as s:
        assert [c.nombre for c in s.scalars(select(Centro))] == ["IES Bravo"]
        assert s.get(Proyecto, b["proyecto"]).nombre == "Robots"
    motor.dispose()


# --- Una sola instalación, como en la 1.0 ----------------------------------------------------------

def test_instalacion_de_un_centro_como_en_la_1_0(admin, docente, nuevo_cliente, app):
    """Sin crear centros, todo va al «Centro por defecto» y el administrador lo ve todo."""
    centros_lista = admin.get("/api/centros").json()
    assert len(centros_lista) == 1
    g = docente.post("/api/grupos", json={"nombre": "1º A"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Gatos", "clave": "clave-gatos",
                                                                "tipo": "imagen"}).json()
    with app.state.fabrica() as s:
        assert s.get(Proyecto, p["id"]).centro_id == centros_lista[0]["id"]
    assert nuevo_cliente().post("/api/sesion/proyecto", json={"nombre": "Gatos", "clave": "clave-gatos"}).status_code == 200
    # Crear un docente sin decir centro lo deja en el del administrador.
    r = admin.post("/api/admin/docentes", json={"usuario": "luis", "clave": "clave-luis"})
    assert r.json()["centro_id"] == centros_lista[0]["id"]


def test_migracion_lleva_lo_existente_al_centro_por_defecto(tmp_path):
    """Una base de datos de la 1.x (revisión 0007) pasa entera al «Centro por defecto»."""
    from alembic import command
    from sqlalchemy import text

    from entrenamodelosml.db import actualizar_esquema, configuracion_alembic, crear_motor

    url = f"sqlite:///{tmp_path / 'vieja.db'}"
    command.upgrade(configuracion_alembic(url), "0007")
    motor = crear_motor(url)
    with motor.begin() as c:
        c.execute(text("INSERT INTO usuarios (id, usuario, nombre, clave_hash, rol, activo, creado) "
                       "VALUES (1, 'admin', '', 'x', 'admin', 1, '2026-01-01'), "
                       "(2, 'ana', '', 'x', 'docente', 1, '2026-01-01')"))
        c.execute(text("INSERT INTO grupos (id, nombre, docente_id, codigo, activo, creado) "
                       "VALUES (1, 'G', 2, 'ABCDEFGH', 1, '2026-01-01')"))
        c.execute(text("INSERT INTO proyectos (id, nombre, nombre_normalizado, clave_hash, tipo, grupo_id, creado_por, "
                       "archivado, creado, actualizado) VALUES (1, 'P', 'p', 'x', 'texto', 1, 'docente', 0, "
                       "'2026-01-01', '2026-01-01')"))
    motor.dispose()
    actualizar_esquema(url)
    motor = crear_motor(url)
    with motor.connect() as c:
        centros_bd = c.execute(text("SELECT id, nombre FROM centros")).all()
        assert len(centros_bd) == 1
        cid = centros_bd[0][0]
        assert c.execute(text("SELECT centro_id FROM usuarios ORDER BY id")).scalars().all() == [cid, cid]
        assert c.execute(text("SELECT centro_id FROM grupos")).scalar() == cid
        assert c.execute(text("SELECT centro_id FROM proyectos")).scalar() == cid
    motor.dispose()
