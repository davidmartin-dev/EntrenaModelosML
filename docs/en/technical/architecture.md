# Architecture

> English version of [arquitectura.md](../../tecnica/arquitectura.md). If the two differ, the Spanish version is the reference. Code identifiers (files, functions, tables) keep their Spanish names.

EntrenaModelosML is a single-server web application: a Python API (FastAPI) with a database (SQLite or MySQL/MariaDB), a data folder and an interface in HTML, CSS and JavaScript with no frameworks.

```mermaid
flowchart LR
  subgraph Classroom
    N[Browser<br>web/ + locales/]
  end
  subgraph Server
    P[Apache or Caddy<br>HTTPS]
    W[Web server<br>entrenamodelosml servir]
    PR[Predictor process<br>prediccion.py]
    T[Workers<br>entrenamodelosml trabajador]
    H[Child per job<br>algorithm module]
    BD[(Database<br>SQLite / MySQL)]
    D[/Data folder/]
  end
  N -- "HTTPS" --> P
  P -- "/api/ → 127.0.0.1:8000" --> W
  P -. "web/, locales/" .-> N
  W --> BD
  W --> D
  W -- "pipe" --> PR
  T -- "takes jobs and sends heartbeats" --> BD
  T --> H
  H --> D
  PR --> D
```

## Pieces

| Piece | Code | What it does |
| --- | --- | --- |
| Interface | `web/` | Single page (`index.html`) with ES modules in `web/js/`. Each view in `web/js/vistas/` draws a screen and calls the API with `web/js/api.js`. Texts come from `locales/<language>.json` (`web/js/i18n.js`) |
| API | `entrenamodelosml/principal.py`, `rutas/` | FastAPI. One router per area: session, groups and projects, students, classes and examples, training, tests, downloads, dashboard and administration |
| Data | `modelos.py`, `db.py`, `migraciones/` | SQLAlchemy 2 and Alembic. See [modelo-datos.md](../../tecnica/modelo-datos.md) |
| Files | `almacen.py`, `medios.py`, `ejemplos.py` | Each project's folder, normalisation of images (Pillow) and sounds (ffmpeg), quotas |
| Queue | `cola.py` | Jobs in the database, workers in processes. See [queue.md](queue.md) |
| Algorithms | `modulos/` | Loader, interface (`api.py`), shared pieces (`comun/`) and the built-in ones. See [../modules.md](../modules.md) |
| Tests | `prediccion.py`, `rutas/pruebas.py` | A separate process that keeps the last models used in memory ([ADR 0007](../../adr/0007-pruebas-en-el-servidor.md)) |
| Exporters | `exportadores/` | From a model's portable format to each target. See [../exporters.md](../exporters.md) |
| Administration | `ajustes.py`, `sistema.py`, `paquetes.py`, `copias.py`, `caducidad.py`, `periodicas.py`, `auditoria.py` | See [../administration.md](../administration.md) |
| Command line | `cli.py` | `servir`, `trabajador`, `bd-actualizar`, `crear-admin`, `copia`, `migrar-bd`, `descargar-pesos`, `probar-modulo`, `recursos`... |

## Processes

- **Web server** (`entrenamodelosml servir`). A uvicorn process that serves the API. With `--sin-trabajadores` (as in the installations) it doesn't train. It has a thread with the periodic tasks: expiry every hour and the daily backup.
- **Predictor process.** The web server starts it the first time someone uses *Tests* and talks to it through a pipe. It keeps the last 6 models in memory and closes after 10 minutes without use. This way TensorFlow networks never enter the web process.
- **Workers** (`entrenamodelosml trabajador`). A supervisor with N processes that take jobs from the database. Each job runs in its own child process (`spawn`), so it can be cancelled and a module failure doesn't bring the worker down.
- **Apache or Caddy.** HTTPS in front of everything. In the classic installation, Apache serves `web/` and `locales/` directly; in Docker, Caddy passes everything to the API, which also serves them.

The processes only communicate through the database and the data folder (except the predictor, which uses its pipe). That is why the workers can restart without cutting the website, and vice versa.

## A request

1. The browser requests `POST /api/proyectos/7/clases` with the session cookie and the `X-EntrenaModelosML: 1` header.
2. The middleware rejects with 403 any request that changes something without that header (CSRF protection together with `SameSite=Lax`).
3. The session dependency (`dependencias.py`) looks up the token's hash in `sesiones`, and `permisos.py` checks that the session may see the project: the project's students, the group's teacher, the school's head or an administrator. Anything from another school answers 404 (ADR 0015).
4. The route does its work and answers in JSON. Errors are `{"detail": {"error": "error.key", ...}}`, and the website translates them with `locales/`.
5. The website always shows a success or error notice.

## Security

- Passwords with Argon2 (`seguridad.py`). Sessions are in the database: only the SHA-256 hash of the token is stored. The cookie is `HttpOnly`, `SameSite=Lax` and `Secure` with HTTPS.
- Limit on failed attempts per name (5 in 10 minutes) and per IP (50, because a classroom goes out through a single IP). Behind Apache or Caddy, the IP is taken from `X-Forwarded-For`, only if it comes from a trusted proxy (`ENTRENAMODELOSML_PROXIES`, `127.0.0.1` by default).
- Uploaded files: they are always normalised (JPEG without metadata, 16 kHz WAV and UTF-8 text). .zip files are checked: nothing outside their folder, a limit on files and on uncompressed size.
- Installed modules and exporters are **Python code that runs on the server**: only the administrator installs them, and they must come from a trusted source.
- Students' data (photos and voices) doesn't leave the server. The expiry settings in the panel help comply with the GDPR.

## Files

Everything that is not in the database lives in the data folder (`datos` in `config.toml`; `/var/lib/entrenamodelosml` in the classic installation and `/datos` in Docker):

| Path | Contents |
| --- | --- |
| `proyectos/<id>/` | A project: `datos/<class>/<example>`, `papelera/` (bin), `miniaturas/` (thumbnails), `modelos/<id>/` (model, portable format and downloads), `cache/` (features already computed) and `instrucciones.md` |
| `trabajos/<id>/` | What a training uses while it lasts: list of examples, checkpoint for pausing and output |
| `modulos/<id>/`, `exportadores/<id>/` | Modules and exporters installed from the panel |
| `pesos/` | Pretrained networks (MobileNetV2, YAMNet) |
| `copias/` | Backups (.zip) |
| `registros/` | `entrenamodelosml.log` (rotates at 5 MB) and `auditoria-YYYY-MM.log` (user activity, ADR 0018) |
| `tmp/` | Test inputs and import or export progress; cleaned up automatically |
| `entrenamodelosml.sqlite` | The database, if it is SQLite |

## Configuration

There are three sources. Each one takes precedence over the previous one:

1. `config.toml` (see the commented `config.ejemplo.toml`). Path in `ENTRENAMODELOSML_CONFIG`.
2. Environment variables, meant for Docker: `ENTRENAMODELOSML_BD_URL`, `_DATOS`, `_COOKIE_SEGURA`, `_TRABAJADORES` and `_PROXIES`.
3. The administration panel settings, in the `ajustes` table: resource profile, quotas, expiry and backups ([ADR 0010](../../adr/0010-ajustes-en-bd-y-copias-logicas.md)).

## Interface

- No frameworks or build step: the browser loads `web/js/app.js` as an ES module and it imports the rest.
- `app.js` has a fragment router (`#/proyecto/modelo`, `#/admin`...) that chooses the view according to the session.
- Reusable pieces: `ui.js` (notices, dialogs), `iconos.js` (icon buttons with a tooltip), `listado.js` (search, pagination and sorting), `progreso.js` (upload and download bars), `captura.js` and `sonido.js` (camera and microphone), `markdown.js` (instructions, with all HTML escaped).
- Every visible text uses a key from `locales/`. The test `tests/test_locales.py` checks that none is missing, and `tests/test_traducciones.py` that the translations are complete and keep their placeholders. The languages come from the files in `locales/` and the website asks the server for them. Modules and exporters have their own `locales/`; if a text is missing, they use Spanish. To review a language or add another, see [../translating.md](../translating.md).
