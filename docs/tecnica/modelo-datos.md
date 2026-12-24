<!-- Generado por docs/tecnica/generar_referencia.py: no lo edites a mano. -->

# Modelo de datos

Tablas de la base de datos (SQLAlchemy 2, `entrenamodelosml/modelos.py`). Funcionan igual en SQLite y en MySQL/MariaDB; el esquema se crea y actualiza con Alembic (`entrenamodelosml bd-actualizar`). Los archivos (ejemplos, modelos, cachés) no van en la base de datos sino en la carpeta de datos: ver [arquitectura.md](arquitectura.md#archivos).

Si hay `prefijo` en `[base_datos]`, va delante de todos estos nombres (ADR 0017).

```mermaid
erDiagram
    proyectos ||--o{ clases : "proyecto_id"
    usuarios ||--o{ grupos : "docente_id"
    centros ||--o{ grupos : "centro_id"
    proyectos ||--o{ modelos : "proyecto_id"
    proyectos ||--o{ muestras : "proyecto_id"
    clases ||--o{ muestras : "clase_id"
    centros ||--o{ proyectos : "centro_id"
    grupos ||--o{ proyectos : "grupo_id"
    usuarios ||--o{ sesiones : "usuario_id"
    proyectos ||--o{ sesiones : "proyecto_id"
    proyectos ||--o{ trabajos : "proyecto_id"
    centros ||--o{ usuarios : "centro_id"
```

## `ajustes` (Ajuste)

Ajuste que el administrador cambia desde el panel (perfil, cuotas, caducidad, copias...).
Tiene prioridad sobre config.toml.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `clave` | VARCHAR(64) | no | clave primaria |
| `valor` | JSON | sí |  |
| `cambiado` | DATETIME | no |  |
| `cambiado_por` | VARCHAR(80) | no |  |

## `calibracion` (Calibracion)

Factor que corrige la fórmula de coste de cada módulo con la duración real.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `modulo_id` | VARCHAR(64) | no | clave primaria |
| `factor` | FLOAT | no |  |
| `muestras` | INTEGER | no |  |

## `centros` (Centro)

Un centro educativo. Sus ajustes (JSON) mandan sobre los de la instalación en lo que se pueda
fijar por centro: cuotas, caducidad y módulos y exportadores deshabilitados. Ver ADR 0015.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `nombre` | VARCHAR(120) | no |  |
| `activo` | BOOLEAN | no |  |
| `ajustes` | JSON | sí |  |
| `creado` | DATETIME | no |  |

## `clases` (Clase)

Una etiqueta del proyecto (p. ej. «perro»). Los ejemplos se guardan en
datos/<id de la clase>/, así que renombrar no mueve archivos.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `proyecto_id` | INTEGER | no | → `proyectos.id` (CASCADE), índice |
| `nombre` | VARCHAR(60) | no |  |
| `orden` | INTEGER | no |  |
| `creada` | DATETIME | no |  |

## `grupos` (Grupo)

Una clase o grupo de alumnos, gestionado por un docente.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `nombre` | VARCHAR(120) | no |  |
| `docente_id` | INTEGER | no | → `usuarios.id` |
| `codigo` | VARCHAR(16) | no | única |
| `centro_id` | INTEGER | no | → `centros.id`, índice |
| `activo` | BOOLEAN | no |  |
| `creado` | DATETIME | no |  |

## `intentos_acceso` (IntentoAcceso)

Base class used for declarative class definitions.

The :class:`_orm.DeclarativeBase` allows for the creation of new
declarative bases in such a way that is compatible with type checkers::


    from sqlalchemy.orm import DeclarativeBase


    class Base(DeclarativeBase):
        pass

The above ``Base`` class is now usable as the base for new declarative
mappings.  The superclass makes use of the ``__init_subclass__()``
method to set up new classes and metaclasses aren't used.

When first used, the :class:`_orm.DeclarativeBase` class instantiates a new
:class:`_orm.registry` to be used with the base, assuming one was not
provided explicitly. The :class:`_orm.DeclarativeBase` class supports
class-level attributes which act as parameters for the construction of this
registry; such as to indicate a specific :class:`_schema.MetaData`
collection as well as a specific value for
:paramref:`_orm.registry.type_annotation_map`::

    from typing import Annotated

    from sqlalchemy import BigInteger
    from sqlalchemy import MetaData
    from sqlalchemy import String
    from sqlalchemy.orm import DeclarativeBase

    bigint = Annotated[int, "bigint"]
    my_metadata = MetaData()


    class Base(DeclarativeBase):
        metadata = my_metadata
        type_annotation_map = {
            str: String().with_variant(String(255), "mysql", "mariadb"),
            bigint: BigInteger(),
        }

Class-level attributes which may be specified include:

:param metadata: optional :class:`_schema.MetaData` collection.
 If a :class:`_orm.registry` is constructed automatically, this
 :class:`_schema.MetaData` collection will be used to construct it.
 Otherwise, the local :class:`_schema.MetaData` collection will supersede
 that used by an existing :class:`_orm.registry` passed using the
 :paramref:`_orm.DeclarativeBase.registry` parameter.
:param type_annotation_map: optional type annotation map that will be
 passed to the :class:`_orm.registry` as
 :paramref:`_orm.registry.type_annotation_map`.
:param registry: supply a pre-existing :class:`_orm.registry` directly.

.. versionadded:: 2.0  Added :class:`.DeclarativeBase`, so that declarative
   base classes may be constructed in such a way that is also recognized
   by :pep:`484` type checkers.   As a result, :class:`.DeclarativeBase`
   and other subclassing-oriented APIs should be seen as
   superseding previous "class returned by a function" APIs, namely
   :func:`_orm.declarative_base` and :meth:`_orm.registry.generate_base`,
   where the base class returned cannot be recognized by type checkers
   without using plugins.

**__init__ behavior**

In a plain Python class, the base-most ``__init__()`` method in the class
hierarchy is ``object.__init__()``, which accepts no arguments. However,
when the :class:`_orm.DeclarativeBase` subclass is first declared, the
class is given an ``__init__()`` method that links to the
:paramref:`_orm.registry.constructor` constructor function, if no
``__init__()`` method is already present; this is the usual declarative
constructor that will assign keyword arguments as attributes on the
instance, assuming those attributes are established at the class level
(i.e. are mapped, or are linked to a descriptor). This constructor is
**never accessed by a mapped class without being called explicitly via
super()**, as mapped classes are themselves given an ``__init__()`` method
directly which calls :paramref:`_orm.registry.constructor`, so in the
default case works independently of what the base-most ``__init__()``
method does.

.. versionchanged:: 2.0.1  :class:`_orm.DeclarativeBase` has a default
   constructor that links to :paramref:`_orm.registry.constructor` by
   default, so that calls to ``super().__init__()`` can access this
   constructor. Previously, due to an implementation mistake, this default
   constructor was missing, and calling ``super().__init__()`` would invoke
   ``object.__init__()``.

The :class:`_orm.DeclarativeBase` subclass may also declare an explicit
``__init__()`` method which will replace the use of the
:paramref:`_orm.registry.constructor` function at this level::

    class Base(DeclarativeBase):
        def __init__(self, id=None):
            self.id = id

Mapped classes still will not invoke this constructor implicitly; it
remains only accessible by calling ``super().__init__()``::

    class MyClass(Base):
        def __init__(self, id=None, name=None):
            self.name = name
            super().__init__(id=id)

Note that this is a different behavior from what functions like the legacy
:func:`_orm.declarative_base` would do; the base created by those functions
would always install :paramref:`_orm.registry.constructor` for
``__init__()``.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `identidad` | VARCHAR(120) | no | índice |
| `ip` | VARCHAR(45) | no | índice |
| `momento` | DATETIME | no | índice |
| `exito` | BOOLEAN | no |  |

## `modelos` (Modelo)

Modelo entrenado. Sus archivos están en proyectos/<id>/modelos/<id del modelo>/.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `proyecto_id` | INTEGER | no | → `proyectos.id` (CASCADE), índice |
| `trabajo_id` | INTEGER | sí |  |
| `nombre` | VARCHAR(80) | no |  |
| `modulo_id` | VARCHAR(64) | no |  |
| `modulo_version` | VARCHAR(32) | no |  |
| `parametros` | JSON | no |  |
| `clases` | JSON | no |  |
| `metricas` | JSON | no |  |
| `destinos` | JSON | no |  |
| `bytes` | BIGINT | no |  |
| `duracion` | FLOAT | no |  |
| `notas` | TEXT | no |  |
| `creado_por` | VARCHAR(80) | no |  |
| `creado` | DATETIME | no |  |

## `modulos` (Modulo)

Módulo de algoritmo instalado. El código y el manifiesto están en su carpeta.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | VARCHAR(64) | no | clave primaria |
| `version` | VARCHAR(32) | no |  |
| `ruta` | VARCHAR(500) | no |  |
| `integrado` | BOOLEAN | no |  |
| `habilitado` | BOOLEAN | no |  |
| `prueba` | VARCHAR(16) | no |  |
| `prueba_mensaje` | TEXT | no |  |
| `probado` | DATETIME | sí |  |
| `instalado` | DATETIME | no |  |

## `muestras` (Muestra)

Un ejemplo de entrenamiento: una imagen, un sonido de 1 s o una frase.

El archivo está en datos/<clase_id>/<id>.<ext> o, si está en la papelera,
en papelera/<id>.<ext>.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `proyecto_id` | INTEGER | no | → `proyectos.id` (CASCADE) |
| `clase_id` | INTEGER | sí | → `clases.id` (SET NULL) |
| `clase_nombre` | VARCHAR(60) | no |  |
| `extension` | VARCHAR(8) | no |  |
| `huella` | VARCHAR(64) | no |  |
| `bytes` | INTEGER | no |  |
| `ancho` | INTEGER | sí |  |
| `alto` | INTEGER | sí |  |
| `duracion` | FLOAT | sí |  |
| `texto` | VARCHAR(1000) | sí |  |
| `origen` | VARCHAR(16) | no |  |
| `nombre_original` | VARCHAR(255) | no |  |
| `en_papelera` | BOOLEAN | no |  |
| `papelera_desde` | DATETIME | sí |  |
| `creada` | DATETIME | no |  |

## `proyectos` (Proyecto)

Base class used for declarative class definitions.

The :class:`_orm.DeclarativeBase` allows for the creation of new
declarative bases in such a way that is compatible with type checkers::


    from sqlalchemy.orm import DeclarativeBase


    class Base(DeclarativeBase):
        pass

The above ``Base`` class is now usable as the base for new declarative
mappings.  The superclass makes use of the ``__init_subclass__()``
method to set up new classes and metaclasses aren't used.

When first used, the :class:`_orm.DeclarativeBase` class instantiates a new
:class:`_orm.registry` to be used with the base, assuming one was not
provided explicitly. The :class:`_orm.DeclarativeBase` class supports
class-level attributes which act as parameters for the construction of this
registry; such as to indicate a specific :class:`_schema.MetaData`
collection as well as a specific value for
:paramref:`_orm.registry.type_annotation_map`::

    from typing import Annotated

    from sqlalchemy import BigInteger
    from sqlalchemy import MetaData
    from sqlalchemy import String
    from sqlalchemy.orm import DeclarativeBase

    bigint = Annotated[int, "bigint"]
    my_metadata = MetaData()


    class Base(DeclarativeBase):
        metadata = my_metadata
        type_annotation_map = {
            str: String().with_variant(String(255), "mysql", "mariadb"),
            bigint: BigInteger(),
        }

Class-level attributes which may be specified include:

:param metadata: optional :class:`_schema.MetaData` collection.
 If a :class:`_orm.registry` is constructed automatically, this
 :class:`_schema.MetaData` collection will be used to construct it.
 Otherwise, the local :class:`_schema.MetaData` collection will supersede
 that used by an existing :class:`_orm.registry` passed using the
 :paramref:`_orm.DeclarativeBase.registry` parameter.
:param type_annotation_map: optional type annotation map that will be
 passed to the :class:`_orm.registry` as
 :paramref:`_orm.registry.type_annotation_map`.
:param registry: supply a pre-existing :class:`_orm.registry` directly.

.. versionadded:: 2.0  Added :class:`.DeclarativeBase`, so that declarative
   base classes may be constructed in such a way that is also recognized
   by :pep:`484` type checkers.   As a result, :class:`.DeclarativeBase`
   and other subclassing-oriented APIs should be seen as
   superseding previous "class returned by a function" APIs, namely
   :func:`_orm.declarative_base` and :meth:`_orm.registry.generate_base`,
   where the base class returned cannot be recognized by type checkers
   without using plugins.

**__init__ behavior**

In a plain Python class, the base-most ``__init__()`` method in the class
hierarchy is ``object.__init__()``, which accepts no arguments. However,
when the :class:`_orm.DeclarativeBase` subclass is first declared, the
class is given an ``__init__()`` method that links to the
:paramref:`_orm.registry.constructor` constructor function, if no
``__init__()`` method is already present; this is the usual declarative
constructor that will assign keyword arguments as attributes on the
instance, assuming those attributes are established at the class level
(i.e. are mapped, or are linked to a descriptor). This constructor is
**never accessed by a mapped class without being called explicitly via
super()**, as mapped classes are themselves given an ``__init__()`` method
directly which calls :paramref:`_orm.registry.constructor`, so in the
default case works independently of what the base-most ``__init__()``
method does.

.. versionchanged:: 2.0.1  :class:`_orm.DeclarativeBase` has a default
   constructor that links to :paramref:`_orm.registry.constructor` by
   default, so that calls to ``super().__init__()`` can access this
   constructor. Previously, due to an implementation mistake, this default
   constructor was missing, and calling ``super().__init__()`` would invoke
   ``object.__init__()``.

The :class:`_orm.DeclarativeBase` subclass may also declare an explicit
``__init__()`` method which will replace the use of the
:paramref:`_orm.registry.constructor` function at this level::

    class Base(DeclarativeBase):
        def __init__(self, id=None):
            self.id = id

Mapped classes still will not invoke this constructor implicitly; it
remains only accessible by calling ``super().__init__()``::

    class MyClass(Base):
        def __init__(self, id=None, name=None):
            self.name = name
            super().__init__(id=id)

Note that this is a different behavior from what functions like the legacy
:func:`_orm.declarative_base` would do; the base created by those functions
would always install :paramref:`_orm.registry.constructor` for
``__init__()``.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `nombre` | VARCHAR(80) | no |  |
| `nombre_normalizado` | VARCHAR(80) | no | índice |
| `centro_id` | INTEGER | no | → `centros.id`, índice |
| `clave_hash` | VARCHAR(255) | no |  |
| `tipo` | VARCHAR(16) | no |  |
| `grupo_id` | INTEGER | sí | → `grupos.id` |
| `creado_por` | VARCHAR(16) | no |  |
| `archivado` | BOOLEAN | no |  |
| `archivado_el` | DATETIME | sí |  |
| `creado` | DATETIME | no |  |
| `actualizado` | DATETIME | no |  |
| `ultimo_acceso` | DATETIME | sí |  |
| `cuota_mb` | INTEGER | sí |  |
| `columnas` | JSON | sí |  |

## `servicios` (Servicio)

Señal de vida de los procesos de la plataforma (trabajadores), para el estado del servidor.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `nombre` | VARCHAR(120) | no | clave primaria |
| `tipo` | VARCHAR(32) | no |  |
| `latido` | DATETIME | no |  |
| `iniciado` | DATETIME | no |  |
| `datos` | JSON | no |  |

## `sesiones` (Sesion)

Sesión iniciada por un usuario (docente/admin) o en un proyecto (alumnado).

Solo se guarda la huella SHA-256 del token; el token va en una cookie HttpOnly.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `token_hash` | VARCHAR(64) | no | clave primaria |
| `usuario_id` | INTEGER | sí | → `usuarios.id` (CASCADE) |
| `proyecto_id` | INTEGER | sí | → `proyectos.id` (CASCADE) |
| `creada` | DATETIME | no |  |
| `expira` | DATETIME | no |  |
| `ip` | VARCHAR(45) | no |  |

## `trabajos` (Trabajo)

Un trabajo de la cola: entrenar un modelo o probar un módulo.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `tipo` | VARCHAR(16) | no |  |
| `proyecto_id` | INTEGER | sí | → `proyectos.id` (CASCADE), índice |
| `modulo_id` | VARCHAR(64) | no |  |
| `parametros` | JSON | no |  |
| `estado` | VARCHAR(16) | no |  |
| `prioridad` | INTEGER | no |  |
| `num_ejemplos` | INTEGER | no |  |
| `duracion_estimada` | FLOAT | no |  |
| `estimada_bruta` | FLOAT | no |  |
| `progreso` | FLOAT | no |  |
| `mensaje` | TEXT | no |  |
| `segundos_previos` | FLOAT | no |  |
| `con_pausas` | BOOLEAN | no |  |
| `creado_por` | VARCHAR(80) | no |  |
| `creado` | DATETIME | no |  |
| `iniciado` | DATETIME | sí |  |
| `tramo_iniciado` | DATETIME | sí |  |
| `terminado` | DATETIME | sí |  |
| `latido` | DATETIME | sí |  |
| `trabajador` | VARCHAR(80) | no |  |
| `modelo_id` | INTEGER | sí |  |

## `usuarios` (Usuario)

Base class used for declarative class definitions.

The :class:`_orm.DeclarativeBase` allows for the creation of new
declarative bases in such a way that is compatible with type checkers::


    from sqlalchemy.orm import DeclarativeBase


    class Base(DeclarativeBase):
        pass

The above ``Base`` class is now usable as the base for new declarative
mappings.  The superclass makes use of the ``__init_subclass__()``
method to set up new classes and metaclasses aren't used.

When first used, the :class:`_orm.DeclarativeBase` class instantiates a new
:class:`_orm.registry` to be used with the base, assuming one was not
provided explicitly. The :class:`_orm.DeclarativeBase` class supports
class-level attributes which act as parameters for the construction of this
registry; such as to indicate a specific :class:`_schema.MetaData`
collection as well as a specific value for
:paramref:`_orm.registry.type_annotation_map`::

    from typing import Annotated

    from sqlalchemy import BigInteger
    from sqlalchemy import MetaData
    from sqlalchemy import String
    from sqlalchemy.orm import DeclarativeBase

    bigint = Annotated[int, "bigint"]
    my_metadata = MetaData()


    class Base(DeclarativeBase):
        metadata = my_metadata
        type_annotation_map = {
            str: String().with_variant(String(255), "mysql", "mariadb"),
            bigint: BigInteger(),
        }

Class-level attributes which may be specified include:

:param metadata: optional :class:`_schema.MetaData` collection.
 If a :class:`_orm.registry` is constructed automatically, this
 :class:`_schema.MetaData` collection will be used to construct it.
 Otherwise, the local :class:`_schema.MetaData` collection will supersede
 that used by an existing :class:`_orm.registry` passed using the
 :paramref:`_orm.DeclarativeBase.registry` parameter.
:param type_annotation_map: optional type annotation map that will be
 passed to the :class:`_orm.registry` as
 :paramref:`_orm.registry.type_annotation_map`.
:param registry: supply a pre-existing :class:`_orm.registry` directly.

.. versionadded:: 2.0  Added :class:`.DeclarativeBase`, so that declarative
   base classes may be constructed in such a way that is also recognized
   by :pep:`484` type checkers.   As a result, :class:`.DeclarativeBase`
   and other subclassing-oriented APIs should be seen as
   superseding previous "class returned by a function" APIs, namely
   :func:`_orm.declarative_base` and :meth:`_orm.registry.generate_base`,
   where the base class returned cannot be recognized by type checkers
   without using plugins.

**__init__ behavior**

In a plain Python class, the base-most ``__init__()`` method in the class
hierarchy is ``object.__init__()``, which accepts no arguments. However,
when the :class:`_orm.DeclarativeBase` subclass is first declared, the
class is given an ``__init__()`` method that links to the
:paramref:`_orm.registry.constructor` constructor function, if no
``__init__()`` method is already present; this is the usual declarative
constructor that will assign keyword arguments as attributes on the
instance, assuming those attributes are established at the class level
(i.e. are mapped, or are linked to a descriptor). This constructor is
**never accessed by a mapped class without being called explicitly via
super()**, as mapped classes are themselves given an ``__init__()`` method
directly which calls :paramref:`_orm.registry.constructor`, so in the
default case works independently of what the base-most ``__init__()``
method does.

.. versionchanged:: 2.0.1  :class:`_orm.DeclarativeBase` has a default
   constructor that links to :paramref:`_orm.registry.constructor` by
   default, so that calls to ``super().__init__()`` can access this
   constructor. Previously, due to an implementation mistake, this default
   constructor was missing, and calling ``super().__init__()`` would invoke
   ``object.__init__()``.

The :class:`_orm.DeclarativeBase` subclass may also declare an explicit
``__init__()`` method which will replace the use of the
:paramref:`_orm.registry.constructor` function at this level::

    class Base(DeclarativeBase):
        def __init__(self, id=None):
            self.id = id

Mapped classes still will not invoke this constructor implicitly; it
remains only accessible by calling ``super().__init__()``::

    class MyClass(Base):
        def __init__(self, id=None, name=None):
            self.name = name
            super().__init__(id=id)

Note that this is a different behavior from what functions like the legacy
:func:`_orm.declarative_base` would do; the base created by those functions
would always install :paramref:`_orm.registry.constructor` for
``__init__()``.

| Columna | Tipo | Nulo | Notas |
| --- | --- | --- | --- |
| `id` | INTEGER | no | clave primaria |
| `usuario` | VARCHAR(64) | no | única |
| `nombre` | VARCHAR(120) | no |  |
| `clave_hash` | VARCHAR(255) | no |  |
| `rol` | VARCHAR(16) | no |  |
| `centro_id` | INTEGER | sí | → `centros.id`, índice |
| `activo` | BOOLEAN | no |  |
| `creado` | DATETIME | no |  |
| `idioma` | VARCHAR(8) | sí |  |
| `estilo_base` | VARCHAR(10) | sí |  |
| `estilo_color` | VARCHAR(10) | sí |  |

