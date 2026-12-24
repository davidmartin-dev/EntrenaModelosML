"""Prefijo de las tablas: varias aplicaciones (o dos plataformas) en la misma base de datos."""

import os
import socket

import pytest
from sqlalchemy import create_engine, inspect, text

from entrenamodelosml import cli, copias
from entrenamodelosml.config import Config, cargar
from entrenamodelosml.db import (ErrorBaseDatos, actualizar_esquema, borrar_tablas, con_prefijo, crear_motor,
                                 fabrica_sesiones, separar_prefijo)
from entrenamodelosml.modelos import Ajuste, Base, Calibracion

URL_EXTERNA = os.environ.get("EMML_PRUEBAS_BD_URL", "")


@pytest.fixture
def url(tmp_path):
    """Una base de datos con las tablas de otra aplicación (una se llama igual que las nuestras)."""
    u = URL_EXTERNA or f"sqlite:///{tmp_path / 'compartida.sqlite'}"
    for prefijo in ("", "ml_", "otro_"):
        borrar_tablas(con_prefijo(u, prefijo))
    motor = create_engine(u)
    with motor.begin() as c:
        c.execute(text("DROP TABLE IF EXISTS usuarios"))
        c.execute(text("CREATE TABLE usuarios (id INTEGER PRIMARY KEY, apodo VARCHAR(20))"))
        c.execute(text("INSERT INTO usuarios VALUES (1, 'ajeno')"))
    yield u
    for prefijo in ("ml_", "otro_"):
        borrar_tablas(con_prefijo(u, prefijo))
    with motor.begin() as c:
        c.execute(text("DROP TABLE usuarios"))
    motor.dispose()


def _tablas(url):
    motor = create_engine(url)
    try:
        return set(inspect(motor).get_table_names())
    finally:
        motor.dispose()


def test_todas_las_tablas_llevan_prefijo_y_no_se_tocan_las_ajenas(url):
    actualizar_esquema(con_prefijo(url, "ml_"))
    nuestras = {"ml_" + n for n in Base.metadata.tables} | {"ml_alembic_version"}
    assert _tablas(url) == nuestras | {"usuarios"}
    # Otra plataforma con otro prefijo en la misma base de datos.
    if URL_EXTERNA:  # en un mismo archivo SQLite los índices chocarían; cada instalación tiene el suyo
        actualizar_esquema(con_prefijo(url, "otro_"))
        assert borrar_tablas(con_prefijo(url, "otro_"))
    assert set(borrar_tablas(con_prefijo(url, "ml_"))) == nuestras
    assert _tablas(url) == {"usuarios"}
    motor = create_engine(url)
    with motor.connect() as c:
        assert c.execute(text("SELECT apodo FROM usuarios")).scalars().all() == ["ajeno"]
    motor.dispose()


def test_sin_prefijo_avisa_antes_de_tocar_nada(url):
    with pytest.raises(ErrorBaseDatos, match="prefijo"):
        actualizar_esquema(url)
    with pytest.raises(ErrorBaseDatos):
        borrar_tablas(url)
    assert _tablas(url) == {"usuarios"}


def test_columnas_con_nombre_de_tabla(url):
    """«calibracion.muestras» es una columna, y «muestras», una tabla: solo cambia la tabla."""
    actualizar_esquema(con_prefijo(url, "ml_"))
    motor = crear_motor(con_prefijo(url, "ml_"))
    with fabrica_sesiones(motor)() as s:
        s.add(Calibracion(modulo_id="x", factor=2.0, muestras=3))
        s.commit()
        assert s.query(Calibracion.muestras).filter(Calibracion.muestras > 1).scalar() == 3
    motor.dispose()


def test_migrar_y_restaurar_cambian_de_prefijo(url, tmp_path):
    """La copia guarda los nombres sin prefijo: vale para pasar de uno a otro."""
    cfg = Config(datos=tmp_path / "datos")
    cfg.datos.mkdir()
    actualizar_esquema(cfg.url_bd)
    with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
        s.add(Ajuste(clave="prueba", valor="ñandú 🐦"))
        s.commit()
    copia = copias.crear(cfg)
    assert copias.migrar(cfg.url_bd, con_prefijo(url, "ml_"))["total"] == 1
    borrar_tablas(con_prefijo(url, "ml_"))
    cfg2 = Config(datos=tmp_path / "datos2", bd_url=url, bd_prefijo="ml_")
    copias.restaurar(cfg2, copia)
    with fabrica_sesiones(crear_motor(cfg2.url_bd))() as s:
        assert s.get(Ajuste, "prueba").valor == "ñandú 🐦"


def test_probar_conexion_con_permisos_no_deja_rastro(url):
    r = copias.probar_conexion(con_prefijo(url, "ml_"), permisos=True)
    assert r["vacia"] and _tablas(url) == {"usuarios"}


@pytest.mark.parametrize("malo", ["ML_", "1ml", "ml-", "ñ_", "a" * 21, "x;y"])
def test_prefijos_no_validos(malo):
    with pytest.raises(ErrorBaseDatos):
        con_prefijo("sqlite://", malo)


def test_prefijo_desde_config_y_entorno(tmp_path, monkeypatch):
    f = tmp_path / "config.toml"
    f.write_text('[base_datos]\nurl = "mysql+pymysql://u:c%40@h/b?charset=utf8mb4"\nprefijo = "ml_"\n')
    u, prefijo = separar_prefijo(cargar(f).url_bd)
    assert prefijo == "ml_" and u.password == "c@" and dict(u.query) == {"charset": "utf8mb4"}
    monkeypatch.setenv("ENTRENAMODELOSML_BD_PREFIJO", "aula_")
    assert separar_prefijo(cargar(f).url_bd)[1] == "aula_"
    assert copias.lineas_config(cargar(f).url_bd) == \
        'url = "mysql+pymysql://u:c%40@h/b?charset=utf8mb4"\nprefijo = "aula_"'


def test_servir_con_el_puerto_ocupado(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ENTRENAMODELOSML_DATOS", str(tmp_path))
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.listen()
        puerto = s.getsockname()[1]
        assert cli.main(["servir", "--puerto", str(puerto)]) == 1
    error = capsys.readouterr().err
    assert str(puerto) in error and "servir --puerto" in error
