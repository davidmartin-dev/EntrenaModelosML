# Development guide

> English version of [desarrollo.md](../desarrollo.md). If the two differ, the Spanish version is the reference. Code identifiers keep their Spanish names.

## Structure

| Folder | Contents |
| --- | --- |
| `entrenamodelosml/` | Python server (FastAPI): configuration, data model, security and API routes |
| `entrenamodelosml/cola.py` | Training queue and workers |
| `entrenamodelosml/modulos/` | Algorithm module loader, its interface (`api.py`), shared pieces (`comun/`) and the built-in modules (see [modules.md](modules.md) and [algorithms.md](algorithms.md)) |
| `entrenamodelosml/prediccion.py` | Process that uses the models in the Tests section and keeps them in memory |
| `entrenamodelosml/pesos.py` | Pretrained networks (MobileNetV2, YAMNet): download and check |
| `ejemplos/` | Example datasets and accuracy measurement for each algorithm |
| `entrenamodelosml/migraciones/` | Database migrations (Alembic), valid for SQLite and MySQL/MariaDB |
| `web/` | Interface: HTML, CSS and native JavaScript (ES modules), with no frameworks or build step |
| `locales/` | Key-value dictionaries for the interface and the API errors (`es.json`, `en.json`...) |
| `herramientas/traducir.py` | Translation tool (see [translating.md](translating.md)) |
| `tests/` | API tests (pytest) and browser walkthroughs (`tests/e2e`, Playwright) |
| `docs/adr/` | Architecture decision records (in Spanish) |

## Running locally

```bash
python3 -m venv venv
venv/bin/pip install -e ".[pruebas,redes]"   # "redes" (TensorFlow) is optional: without it there are only scikit-learn modules
venv/bin/entrenamodelosml descargar-pesos
cp config.ejemplo.toml config.toml     # and change `datos` and `cookie_segura = false` for http://localhost
venv/bin/entrenamodelosml servir       # http://127.0.0.1:8000  (API documented at /api/docs)
```

`servir` also starts the queue workers (`[cola] trabajadores` in `config.toml`, 2 by default). In production it is better to run them as a separate service: `entrenamodelosml servir --sin-trabajadores` for the website and `entrenamodelosml trabajador` for the queue. That way a website restart doesn't cut the trainings.

The first time the website is opened, the wizard to create the administrator appears. It can also be created from the terminal with `entrenamodelosml crear-admin USER`.

## Tests

```bash
venv/bin/pytest -q                                   # SQLite
EMML_PRUEBAS_BD_URL="mysql+pymysql://u:c@localhost/emml_pruebas?charset=utf8mb4" venv/bin/pytest -q   # MySQL
EMML_PRUEBAS_PREFIJO=ml_ venv/bin/pytest -q           # tables with a prefix
node tests/e2e/recorrido.mjs http://127.0.0.1:8000 capturas datos   # browser, with an empty database; "datos" is the server's data folder
python tests/e2e/generar_muestras.py muestras && node tests/e2e/recorrido_fase2.mjs http://127.0.0.1:8000 capturas muestras   # class editor, with simulated camera and microphone
node tests/e2e/recorrido_fase3.mjs http://127.0.0.1:8000 capturas   # train, pause, resume and cancel from the website (server with workers)
node tests/e2e/recorrido_fase4.mjs http://127.0.0.1:8000 capturas imagen_flores.zip   # image algorithms: MobileNet, neighbours and 96 px (needs the "redes" extra)
node tests/e2e/recorrido_usabilidad.mjs http://127.0.0.1:8000 capturas imagen_flores.zip   # progress when importing/exporting .zip and "Learn more..."
node tests/e2e/recorrido_fase6.mjs http://127.0.0.1:8000 capturas /tmp/conjuntos   # Downloads for the seven targets
node tests/e2e/idiomas.mjs http://127.0.0.1:8000 capturas de,fr,it,pt   # the website in other languages: no keys on view and the translation notice (empty database)
node tests/e2e/grupos.mjs http://127.0.0.1:8000 capturas   # close a group and move a project to another one (empty database)
node tests/e2e/auditoria.mjs http://127.0.0.1:8000 capturas   # audit log, sortable tables, messages, cancel and version (empty database)
node tests/e2e/recorrido_fase5.mjs http://127.0.0.1:8000 capturas /tmp/conjuntos entradas   # Tests with text, image and audio with simulated camera and microphone; "entradas" has margarita.jpg, girasol.jpg, tulipan.jpg, si.wav, no.wav and izquierda.wav not in the zips
```

`tests/test_cola.py` includes a test with real workers in separate processes (about 5 s). `tests/test_modulos.py` tests the ten algorithms (1 to 2 minutes with TensorFlow; without it, the network tests are skipped). `tests/test_pruebas.py` tests the Tests section and the predictor process. `tests/test_exportadores.py` tests the downloads and the parity of the Python, JavaScript (if node is available) and C++ (if g++ is available) engines with the server. `tests/test_traducciones.py` checks that the translations are complete and keep their placeholders.

```bash
python ejemplos/preparar.py /tmp/conjuntos && python ejemplos/evaluar.py /tmp/conjuntos   # accuracy of each algorithm → ejemplos/RESULTADOS.md
```

The screenshots of the visual guide, the PDF files and the translations of the documentation are made with the tools in `herramientas/documentos/`: see [Translating the platform](translating.md#manuals).

## Roles and access

| Who | How they sign in | What they can do |
| --- | --- | --- |
| Administrator | User name and password | Everything a teacher can, plus managing accounts and seeing all projects |
| Head of school | User name and password | Manages the teachers, groups and projects of their school (see [administration.md](administration.md)) |
| Teacher | User name and password | Create groups (with a code for students), create projects, change passwords, archive and delete the projects in their groups |
| Students | Project name and its password | Work on their project. If enabled, create a project with the group code |

- Passwords hashed with Argon2. Sessions in the database (only the SHA-256 hash of the token is stored) and an HttpOnly, SameSite=Lax cookie, Secure if there is HTTPS.
- Requests that change data must carry the `X-EntrenaModelosML: 1` header (CSRF protection).
- Limit on failed attempts per name (5 in 10 minutes by default) and per IP (50, because a classroom goes out through a single IP).
- Project names are compared ignoring case, accents and repeated spaces.
- A project must be archived before it can be deleted. Archiving or changing the password closes the open sessions.

## Each project's files

Each project keeps its files in `<data>/proyectos/<id>/`:

| Path | Contents |
| --- | --- |
| `instrucciones.md` | The teacher's instructions in Markdown (60,000 characters at most). They are written when creating the project or from the project list, and students see them in a window when they enter |
| `datos/<class id>/<example id>.<ext>` | Examples in use: `.jpg` (images), `.wav` (1 s sounds), `.txt` (one sentence) or `.csv` (one row of numbers). Renaming a class doesn't move files |
| `papelera/<example id>.<ext>` | Soft-deleted examples (bin). They are not used for training and can be restored |
| `miniaturas/<example id>.jpg` | 160 px image thumbnails |
| `originales/` | Files without normalisation, only with `guardar_originales = true` |
| `modelos/<model id>/` | Trained models (what the module saves) and their exports |

While training, the job uses `<data>/trabajos/<job id>/` (list of examples, checkpoint for pausing and output). It is deleted when it finishes or is cancelled.

A project's used space is everything in its folder. Deleting a project deletes its folder. Markdown is converted in the browser with `web/js/markdown.js`, which escapes all HTML and only accepts `http(s)`, `mailto` and relative links.

## Class and example editor (phase 2)

The API is under `/api/proyectos/{id}/...` (see `/api/docs`). It is used by students with their project session, the teacher of their group, the school's head and the administrator. An archived project is read-only.

- **Normalisation** (`entrenamodelosml/medios.py`). Images with Pillow: rotated according to their EXIF orientation, converted to RGB and reduced to 512 px at most. They are saved as JPEG without metadata, so GPS and camera model are removed. Sounds with ffmpeg: converted to 16 kHz 16-bit mono WAV and split into 1 s chunks. The last chunk is padded with silence and discarded if it lasts less than 0.25 s. Texts: one sentence per line, with 1000 characters at most. `.txt` files can be in UTF-8 or Windows-1252.
- **Images with Pillow instead of ImageMagick**. The plan mentioned ImageMagick, but Pillow already comes with Python, doesn't launch processes and limits megapixels to avoid decompression bombs.
- **Duplicates**: compared by the SHA-256 hash of the normalised result. For texts, case is ignored.
- **Classes**: names ignore case and accents, so "Plátano" and "platano" are the same class. There are at most 50 classes per project. When a class is deleted, its examples go to the bin and remember the class name. If they are restored and the class no longer exists, it is created again.
- **Quota**: `cuota_proyecto_mb` in `config.toml`. The teacher can change it for a specific project. The bin counts too.
- **.zip**: each folder is a class. If they all hang from a common root folder, that folder is ignored. Paths with `..`, hidden files and `__MACOSX` are discarded. The .zip accepts at most 10,000 files and 20 times `max_archivo_mb` uncompressed. Exporting adds `proyecto.json` (format 1) and `instrucciones.md`. The teacher can import a .zip as a new project in a group.
- **Camera and microphone**: they only work with HTTPS or on `localhost`. The camera takes single photos or bursts (4 per second while the button is held down). The microphone records in the browser's format (webm or ogg with Opus) and the server splits the recording: every second or, with `por_palabras`, one second centred on each word (`medios.separar_palabras`).

## Training queue and model register (phase 3)

See [ADR 0001](../adr/0001-cola-de-trabajos-propia.md) and [modules.md](modules.md).

- **States**: `en_cola → ejecutando → terminado | fallido`; `ejecutando → pausando → pausado → (resume) en_cola`; `ejecutando → cancelando → cancelado`. A queued job can be paused (it leaves the queue) or simply cancelled.
- **To train**, at least two classes with 2 examples or more are needed. Classes with fewer are ignored. A project can only have one active job.
- **Estimate**: the manifest's cost formula × the module's calibration factor. `previsiones()` simulates the distribution among the workers to give each job its position, its start time and its end time. The website shows seconds computed on the server, so the clock of the students' computer has no influence.
- **Process**: each job runs in a child process (`multiprocessing` with `spawn`). The module writes the progress at most every half second and the supervisor sends a heartbeat every half second.
- **Model register**: when it finishes, a model ("Model N") is created with its sheet: algorithm and version, parameters, classes with their number of examples, metrics (accuracy, hits per class and confusion matrix), size and duration. It can be renamed, given notes and deleted. Models count towards the project's quota.
- **API**: `GET /api/proyectos/{id}/algoritmos`, `POST …/estimar`, `POST …/entrenar`, `GET …/trabajos`, `GET|PATCH|DELETE …/modelos[/{id}]`, `GET /api/trabajos/{id}`, `POST /api/trabajos/{id}/pausar|reanudar|cancelar`, `GET /api/cola`, `GET|PATCH /api/admin/modulos[/{id}]` and `POST /api/admin/modulos/{id}/probar`. The module texts arrive in the requested language with `?idioma=`.

## Tests section (phase 5)

- Step "3. Tests" (`web/js/vistas/pruebas.js`): students test one model, or compare two from the same project, with files, typed text (also while typing), camera photos (one by one or live) and the microphone (one second or continuously). Each test shows the percentage for each class with bars; the winning class is highlighted. From the model register, the target icon opens the tests with that model.
- `GET /api/proyectos/{id}/pruebas` lists the models that can be tested; `POST /api/proyectos/{id}/probar` (multipart: `modelos` with one or two ids, `texto` and/or `archivos`) returns each model's probabilities for each input. The inputs are normalised like the examples (`medios.py`): long sounds are tested second by second. They are saved in `datos/tmp/` while in use and deleted afterwards: testing doesn't change the project.
- The models are used in a separate process (`prediccion.py`, see [ADR 0007](../adr/0007-pruebas-en-el-servidor.md)) that keeps the last 6 in memory and closes after `[pruebas] inactividad_minutos` without use (10 by default). At most `[pruebas] max_entradas` inputs are tested at once (20).
- The microphone is recorded uncompressed in the browser (`web/js/sonido.js`) and sent as a 16 kHz WAV; that way "continuous" can send the last second every 0.6 s.

## Import and export progress

Importing or exporting a .zip can take time. The website opens a window with a bar (`web/js/progreso.js`): first the upload progress and then the server's, which it reads from `GET /api/operaciones/{op}`. The website makes up the `op` identifier and sends it with the request (`op` in the form or `?op=` when exporting); the server records how many examples it has done in `datos/tmp/operaciones/<op>.json` (`entrenamodelosml/operaciones.py`) and deletes it at the end. When exporting, the download also shows its progress.

## Dashboard

`GET /api/panel` returns a summary according to the role. The teacher sees their groups and projects; the head, their school; the administrator sees the whole installation, the server disk and the failed sign-ins in the last 24 hours. The dashboard shows: projects with students connected, recent activity, projects with no activity in 14 days, the projects that take up most space and total resources. It updates by itself every 30 seconds. At the top is the training queue (their projects' for the teacher, all of them for the administrator), with pause, resume and cancel. It updates every 3 seconds while there are active jobs.

## Administration (phase 7)

- `rutas/administracion.py`: the panel API (`/api/admin/estado`, `/ajustes`, `/paquetes`, `/exportadores`, `/caducidad`, `/copias`, `/bd`, `/tareas/{id}`). Long operations (backups, migration) run in a thread; the website polls `/api/admin/tareas/{id}`. The web server is a single process, so the tasks are kept in memory.
- `ajustes.py`: panel settings in the `ajustes` table (they take precedence over config.toml; `aplicar()` when `servir` and `trabajador` start and on each round of the periodic tasks). Resource profiles and recommendation.
- `sistema.py`: server status and worker heartbeat (`servicios` table).
- `paquetes.py`: installing and removing modules and exporters from .zip; `pip` in the background.
- `caducidad.py`, `copias.py` (logical backups and migration between databases) and `periodicas.py` (thread in `servir`: expiry every hour and the daily backup).
- `microbit/`: MakeCode programs to record data with a micro:bit V2 (ADR 0019). `recursos/medida.ts` is shared with the `microbit_makecode` exporter (ADR 0021): if a calculation changes, models already trained stop being valid. `modelo.py` generates the code of the integer trees and estimates their size (ADR 0020).
- `cyberpi/`: mBlock program to record data with a CyberPi and the page that reads it over the cable (ADR 0024). A new sensor is an entry in `SENSORES` and its name in `locales/` (`cyberpi.sensor.…`). `tests/test_cyberpi.py` runs the program on a simulated board; with `EMML_MICROPYTHON`, in MicroPython. `recursos/medida.py` and `pantalla.py` are shared with the `cyberpi_mblock` exporter (ADR 0025): if a measurement calculation changes, models already trained stop being valid.
- `kits/`: Arduino program to record data with the school kit, and the reader shared by the kits (ADR 0028). `tests/test_kits.py` compiles the program with `g++` and runs it on the simulated board in `tests/placa_r4/`. The `kit_arduino` exporter also uses `recursos/arduino/medida.h` (ADR 0029, `tests/test_kit_arduino.py`): if a calculation changes, models already trained stop being valid. `kits/microbit.py` builds the MakeCode project for the micro:bit kit (ADR 0030): `tests/test_kit_microbit.py` runs it on the simulated board in `tests/placa_microbit/`, which needs Node 22.13 or later. The `kit_microbit` exporter uses the same measuring code and the same pin allocation (ADR 0031, `tests/test_kit_microbit_modelo.py`). Sound by pitch, in both kits, does its calculations in `recursos/comun/tonos.h` (ADR 0032, `tests/test_kits_sonido.py`).
- `graficos/`: SVG drawings of the models, made from the portable model (ADR 0027). If a drawing changes, raise `VERSION` so the stored ones are redone. Texts are in `graficos/locales/`; the viewer is `web/js/graficos.js`.
- `auditoria.py` and `rutas/auditoria.py`: activity log in `<data>/registros/auditoria-YYYY-MM.log` and its search (ADR 0018). **When you add a route that changes data**, put it in `auditoria.RUTAS` with its event type (or `None`), and if the type is new add it to `CATEGORIAS` and to `locales/` (`auditoria.tipo.*`); the test suite fails if it is missing. The route fills in the details with `auditoria.anotar(...)`.
- Web: `web/js/vistas/admin.js` (tabs), `admin_paneles.js` and `auditoria.js`. Tables with `paginar()` can already be sorted by column; for the others use `ordenar()` (`web/js/listado.js`). `data-orden` on a cell gives the value to sort by when it isn't its text.
- Browser test: `tests/e2e/recorrido_fase7.mjs` (with optional MariaDB for the migration).

## Translations

Every visible string uses a key from `locales/`. In HTML: `data-i18n="key"` (also `data-i18n-placeholder`, `-title`, `-aria-label`). In JavaScript: `t("key", {value})`. The API returns errors as `{"detail": {"error": "error.key"}}`. The test `tests/test_locales.py` checks that every language has the same keys and that none used in the code is missing; `tests/test_traducciones.py` runs `herramientas/traducir.py comprobar` (translations complete, up to date and with the same placeholders). To change a Spanish text and carry the change to the other languages, review a language or add another, see [translating.md](translating.md).
