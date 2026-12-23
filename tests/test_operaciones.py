"""Progreso de importar y exportar .zip (operaciones.py y /api/operaciones/{op})."""

from entrenamodelosml import ejemplos as ej
from entrenamodelosml import operaciones
from entrenamodelosml.modelos import Proyecto
from test_ejemplos import png, zip_de

OP = "0123456789abcdef0123456789abcdef"


def test_consultar_progreso(app, docente, nuevo_cliente):
    cfg = app.state.config
    assert docente.get(f"/api/operaciones/{OP}").status_code == 404
    avance = operaciones.Avance(cfg, OP)
    avance(3, 10, "procesando")
    assert docente.get(f"/api/operaciones/{OP}").json() == {"hechos": 3, "total": 10, "fase": "procesando"}
    assert nuevo_cliente().get(f"/api/operaciones/{OP}").status_code == 401  # hace falta una sesión
    avance.terminar()
    assert docente.get(f"/api/operaciones/{OP}").status_code == 404
    # Identificadores no válidos: no se escribe nada fuera de la carpeta.
    assert operaciones.ruta(cfg, "../../x") is None
    operaciones.Avance(cfg, "../x")(1, 2)
    assert docente.get("/api/operaciones/..%2Fx").status_code == 404


def test_importar_y_exportar_informan_del_progreso(app, docente):
    cfg = app.state.config
    g = docente.post("/api/grupos", json={"nombre": "G"}).json()
    p = docente.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": "Colores", "clave": "clave1234", "tipo": "imagen"}).json()
    llamadas = []
    contenido = zip_de({f"rojo/{i}.png": png((200, 10 * i, 0), (40, 30)) for i in range(5)})
    with app.state.fabrica() as s:
        r = ej.importar_zip(s, cfg, s.get(Proyecto, p["id"]), contenido, None, avance=lambda *a: llamadas.append(a))
        s.commit()
    assert r.anadidas == 5
    assert llamadas[0] == (0, 5, "procesando") and llamadas[-1] == (5, 5, "procesando")
    llamadas.clear()
    with app.state.fabrica() as s:
        ruta = ej.exportar_zip(s, cfg, s.get(Proyecto, p["id"]), lambda *a: llamadas.append(a))
    ruta.unlink()
    assert [x[0] for x in llamadas] == [1, 2, 3, 4, 5] and llamadas[-1] == (5, 5, "comprimiendo")
    # Por la API, con `op`: al terminar no queda el archivo de progreso.
    base = f"/api/proyectos/{p['id']}"
    r = docente.post(f"{base}/importar", data={"op": OP}, files={"archivo": ("a.zip", zip_de({"azul/1.png": png((0, 0, 200))}), "application/zip")})
    assert r.status_code == 201 and r.json()["anadidas"] == 1
    assert docente.get(f"{base}/exportar?op={OP}").status_code == 200
    assert not list(operaciones.carpeta(cfg).glob("*.json"))
