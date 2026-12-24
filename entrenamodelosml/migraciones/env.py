from alembic import context
from sqlalchemy import engine_from_config, pool

from entrenamodelosml.modelos import Base

config = context.config
objetivo = Base.metadata
# Con prefijo, también la tabla de versiones: otra aplicación con Alembic puede tener la suya.
TABLA_VERSION = config.attributes.get("prefijo", "") + "alembic_version"


def ejecutar_sin_conexion():
    context.configure(url=config.get_main_option("sqlalchemy.url"), target_metadata=objetivo,
                      literal_binds=True, render_as_batch=True,
                      version_table=TABLA_VERSION)
    with context.begin_transaction():
        context.run_migrations()


def ejecutar_con_conexion():
    motor = engine_from_config(config.get_section(config.config_ini_section, {}),
                               prefix="sqlalchemy.", poolclass=pool.NullPool)
    with motor.connect() as conexion:
        context.configure(connection=conexion, target_metadata=objetivo, render_as_batch=True,
                          version_table=TABLA_VERSION)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    ejecutar_sin_conexion()
else:
    ejecutar_con_conexion()
