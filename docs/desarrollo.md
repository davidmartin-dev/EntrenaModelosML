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
node tests/e2e/recorrido.mjs http://127.0.0.1:8000 capturas datos   # navegador, con base de datos vacía; «datos» es la carpeta de datos del servidor
python tests/e2e/generar_muestras.py muestras && node tests/e2e/recorrido_fase2.mjs http://127.0.0.1:8000 capturas muestras   # editor de clases, con cámara y micrófono simulados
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

## Archivos de cada proyecto

Cada proyecto guarda sus archivos en `<datos>/proyectos/<id>/`:

| Ruta | Contenido |
| --- | --- |
| `instrucciones.md` | Instrucciones del docente en Markdown (máximo 60 000 caracteres). Se escriben al crear el proyecto o desde la lista de proyectos, y el alumnado las ve en una ventana al entrar |
| `datos/<id clase>/<id ejemplo>.<ext>` | Ejemplos en uso: `.jpg` (imágenes), `.wav` (sonidos de 1 s) o `.txt` (una frase). Renombrar una clase no mueve archivos |
| `papelera/<id ejemplo>.<ext>` | Ejemplos con borrado lógico. No se usan para entrenar y se pueden restaurar |
| `miniaturas/<id ejemplo>.jpg` | Miniaturas de 160 px de las imágenes |
| `originales/` | Archivos sin normalizar, solo con `guardar_originales = true` |
| `modelos/...` | Modelos entrenados y exportaciones (fases 3 y 4) |

El espacio ocupado de un proyecto es todo lo que hay en su carpeta. Al borrar un proyecto se borra su carpeta.
El Markdown se convierte en el navegador con `web/js/markdown.js`, que escapa todo el HTML y solo admite enlaces `http(s)`, `mailto` y relativos.

## Editor de clases y ejemplos (fase 2)

La API está en `/api/proyectos/{id}/...` (ver `/api/docs`). La usan el alumnado con la sesión de su proyecto, el docente de su grupo y el administrador. Un proyecto archivado es de solo lectura.

- **Normalización** (`entrenamodelosml/medios.py`). Imágenes con Pillow: se giran según su orientación EXIF, se pasan a RGB y se reducen a 512 px como máximo. Se guardan en JPEG sin metadatos, así que se borran el GPS y el modelo de cámara. Sonidos con ffmpeg: se convierten a WAV mono de 16 kHz y 16 bits, y se trocean en fragmentos de 1 s. El último fragmento se completa con silencio y se descarta si dura menos de 0,25 s. Textos: una frase por línea, con 1000 caracteres como máximo. Los archivos `.txt` pueden estar en UTF-8 o en Windows-1252.
- **Imágenes con Pillow en vez de ImageMagick**. El plan citaba ImageMagick, pero Pillow ya va con Python, no lanza procesos y limita los megapíxeles para evitar bombas de descompresión.
- **Duplicados**: se comparan por la huella SHA-256 del resultado normalizado. En los textos se ignoran las mayúsculas.
- **Clases**: los nombres no distinguen mayúsculas ni tildes, así que «Plátano» y «platano» son la misma clase. Hay un máximo de 50 clases por proyecto. Al borrar una clase, sus ejemplos van a la papelera y recuerdan el nombre de la clase. Si se restauran y la clase ya no existe, se vuelve a crear.
- **Cuota**: `cuota_proyecto_mb` en `config.toml`. El docente puede cambiarla para un proyecto concreto. La papelera también cuenta.
- **.zip**: cada carpeta es una clase. Si todas cuelgan de una carpeta raíz común, esa carpeta se ignora. Se descartan las rutas con `..`, los archivos ocultos y `__MACOSX`. El .zip admite como máximo 10 000 archivos y 20 veces `max_archivo_mb` descomprimido. La exportación añade `proyecto.json` (formato 1) e `instrucciones.md`. El docente puede importar un .zip como proyecto nuevo en un grupo.
- **Cámara y micrófono**: solo funcionan con HTTPS o en `localhost`. La cámara hace fotos sueltas o en ráfaga (4 por segundo mientras se mantiene pulsado el botón). El micrófono graba en el formato del navegador (webm u ogg con Opus) y el servidor trocea la grabación.

## Panel de seguimiento

`GET /api/panel` devuelve un resumen según el rol. El docente ve sus grupos y proyectos; el administrador ve todo el centro, el disco del servidor y los accesos fallidos de las últimas 24 horas.
El panel muestra: proyectos con alumnado conectado, actividad reciente, proyectos sin actividad en 14 días, proyectos que más ocupan y recursos totales. Se actualiza solo cada 30 segundos.
La cola de entrenamientos se añadirá al panel en la fase 3.

## Traducciones

Toda cadena visible usa una clave de `locales/`. En HTML: `data-i18n="clave"` (también `data-i18n-placeholder`, `-title`, `-aria-label`). En JavaScript: `t("clave", {dato})`. La API devuelve errores como `{"detail": {"error": "error.clave"}}`. La prueba `tests/test_locales.py` comprueba que todos los idiomas tienen las mismas claves y que no falta ninguna usada en el código.
