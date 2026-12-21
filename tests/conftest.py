import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from entrenamodelosml.config import Config
from entrenamodelosml.modelos import Base
from entrenamodelosml.principal import crear_app

CSRF = {"X-EntrenaModelosML": "1"}


def _vaciar_bd(url: str) -> None:
    motor = create_engine(url)
    Base.metadata.drop_all(motor)
    with motor.begin() as c:
        c.execute(text("DROP TABLE IF EXISTS alembic_version"))
    motor.dispose()


@pytest.fixture
def app(tmp_path):
    # Con EMML_PRUEBAS_BD_URL (p. ej. MySQL en la integración continua) se prueba otra base de datos.
    url = os.environ.get("EMML_PRUEBAS_BD_URL", "")
    if url:
        _vaciar_bd(url)
    cfg = Config(datos=tmp_path, bd_url=url, cookie_segura=False)
    aplicacion = crear_app(cfg)
    yield aplicacion
    if aplicacion.state.predictor is not None:
        aplicacion.state.predictor.cerrar()
    aplicacion.state.motor.dispose()


class Cliente(TestClient):
    """Cliente de pruebas que añade siempre la cabecera anti-CSRF."""

    def request(self, method, url, **kw):
        cabeceras = {**CSRF, **(kw.pop("headers", None) or {})}
        return super().request(method, url, headers=cabeceras, **kw)


@pytest.fixture
def nuevo_cliente(app):
    return lambda: Cliente(app)


@pytest.fixture
def admin(nuevo_cliente):
    c = nuevo_cliente()
    r = c.post("/api/instalacion/admin", json={"usuario": "admin", "nombre": "Admin", "clave": "clave-admin"})
    assert r.status_code == 201
    return c


@pytest.fixture
def docente(admin, nuevo_cliente):
    r = admin.post("/api/admin/docentes", json={"usuario": "ana", "nombre": "Ana", "clave": "clave-ana"})
    assert r.status_code == 201
    c = nuevo_cliente()
    assert c.post("/api/sesion/usuario", json={"usuario": "ana", "clave": "clave-ana"}).status_code == 200
    return c
