# Guía de desarrollo

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `entrenamodelosml/` | Servidor Python (FastAPI): configuración, modelo de datos, seguridad y rutas de la API |
| `entrenamodelosml/migraciones/` | Migraciones de la base de datos (Alembic), válidas para SQLite y MySQL/MariaDB |
| `web/` | Interfaz: HTML, CSS y JavaScript nativo (módulos ES), sin frameworks ni compilación |
| `locales/` | Diccionarios clave-valor de la interfaz y de los errores de la API (`es.json`, `en.json`...) |
| `tests/` | Pruebas de la API (pytest) y recorrido en navegador (`tests/e2e`, Playwright) |
| `fase0/` | Pruebas de concepto de la fase 0 |
| `docs/adr/` | Registro de decisiones de arquitectura |

## Arrancar en local

```bash
python3 -m venv venv
venv/bin/pip install -e ".[pruebas]"
cp config.ejemplo.toml config.toml     # y cambia `datos` y `cookie_segura = false` para http://localhost
venv/bin/entrenamodelosml servir       # http://127.0.0.1:8000  (API documentada en /api/docs)
```

La primera vez que se abre la web aparece el asistente para crear el administrador. También se puede crear desde la terminal con `entrenamodelosml crear-admin USUARIO`.

## Pruebas

```bash
venv/bin/pytest -q                                   # SQLite
EMML_PRUEBAS_BD_URL="mysql+pymysql://u:c@localhost/emml_pruebas?charset=utf8mb4" venv/bin/pytest -q   # MySQL
node tests/e2e/recorrido.mjs http://127.0.0.1:8000 capturas   # navegador, con base de datos vacía
```

## Roles y acceso

| Quién | Cómo entra | Qué puede hacer |
| --- | --- | --- |
| Administrador | Usuario y contraseña | Todo lo del docente, más gestionar cuentas y ver todos los proyectos |
| Docente | Usuario y contraseña | Crear grupos (con un código para el alumnado), crear proyectos, cambiar claves, archivar y borrar los proyectos de sus grupos |
| Alumnado | Nombre del proyecto y su contraseña | Trabajar en su proyecto. Si está activado, crear un proyecto con el código del grupo |

- Contraseñas cifradas con Argon2. Sesiones en la base de datos (solo se guarda la huella SHA-256 del token) y cookie HttpOnly, SameSite=Lax y Secure si hay HTTPS.
- Las peticiones que modifican datos deben llevar la cabecera `X-EntrenaModelosML: 1` (protección CSRF).
- Límite de intentos fallidos por nombre (5 en 10 minutos por defecto) y por IP (50, porque un aula sale por una sola IP).
- Los nombres de proyecto se comparan sin mayúsculas, tildes ni espacios repetidos.
- Un proyecto se archiva antes de poder borrarlo. Archivar o cambiar la clave cierra las sesiones abiertas.

## Traducciones

Toda cadena visible usa una clave de `locales/`. En HTML: `data-i18n="clave"` (también `data-i18n-placeholder`, `-title`, `-aria-label`). En JavaScript: `t("clave", {dato})`. La API devuelve errores como `{"detail": {"error": "error.clave"}}`. La prueba `tests/test_locales.py` comprueba que todos los idiomas tienen las mismas claves y que no falta ninguna usada en el código.
