# Guía de desarrollo

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `entrenamodelosml/` | Servidor Python (FastAPI): configuración, modelo de datos, seguridad y rutas de la API |
| `entrenamodelosml/cola.py` | Cola de entrenamientos y trabajadores |
| `entrenamodelosml/modulos/` | Cargador de módulos de algoritmos, su interfaz (`api.py`), piezas comunes (`comun/`) y los módulos integrados (ver [modulos.md](modulos.md) y [algoritmos.md](algoritmos.md)) |
| `entrenamodelosml/prediccion.py` | Proceso que usa los modelos en la sección de Pruebas y los guarda en memoria |
| `entrenamodelosml/pesos.py` | Redes preentrenadas (MobileNetV2, YAMNet): descarga y comprobación |
| `ejemplos/` | Conjuntos de datos de ejemplo y medida de la exactitud de cada algoritmo |
| `entrenamodelosml/migraciones/` | Migraciones de la base de datos (Alembic), válidas para SQLite y MySQL/MariaDB. Los nombres de tabla van con `t("...")` para que lleven el prefijo |
| `web/` | Interfaz: HTML, CSS y JavaScript nativo (módulos ES), sin frameworks ni compilación |
| `locales/` | Diccionarios clave-valor de la interfaz y de los errores de la API (`es.json`, `en.json`...) |
| `tests/` | Pruebas de la API (pytest) y recorrido en navegador (`tests/e2e`, Playwright) |
| `docs/adr/` | Registro de decisiones de arquitectura |

## Arrancar en local

```bash
python3 -m venv venv
venv/bin/pip install -e ".[pruebas,redes]"   # «redes» (TensorFlow) es opcional: sin él solo hay módulos de scikit-learn
venv/bin/entrenamodelosml descargar-pesos
cp config.ejemplo.toml config.toml     # y cambia `datos` y `cookie_segura = false` para http://localhost
venv/bin/entrenamodelosml servir       # http://127.0.0.1:8000  (API documentada en /api/docs)
```

`servir` arranca también los trabajadores de la cola (`[cola] trabajadores` en `config.toml`, 2 por defecto). En producción conviene ejecutarlos como servicio aparte: `entrenamodelosml servir --sin-trabajadores` para la web y `entrenamodelosml trabajador` para la cola. Así un reinicio de la web no corta los entrenamientos.

La primera vez que se abre la web aparece el asistente para crear el administrador. También se puede crear desde la terminal con `entrenamodelosml crear-admin USUARIO`.

## Pruebas

```bash
venv/bin/pytest -q                                   # SQLite
EMML_PRUEBAS_BD_URL="mysql+pymysql://u:c@localhost/emml_pruebas?charset=utf8mb4" venv/bin/pytest -q   # MySQL
EMML_PRUEBAS_PREFIJO=ml_ venv/bin/pytest -q           # las tablas con prefijo
node tests/e2e/recorrido.mjs http://127.0.0.1:8000 capturas datos   # navegador, con base de datos vacía; «datos» es la carpeta de datos del servidor
python tests/e2e/generar_muestras.py muestras && node tests/e2e/recorrido_fase2.mjs http://127.0.0.1:8000 capturas muestras   # editor de clases, con cámara y micrófono simulados
node tests/e2e/recorrido_fase3.mjs http://127.0.0.1:8000 capturas   # entrenar, pausar, reanudar y cancelar desde la web (servidor con trabajadores)
node tests/e2e/recorrido_fase4.mjs http://127.0.0.1:8000 capturas imagen_flores.zip   # algoritmos de imagen: MobileNet, vecinos y 96 px (necesita el extra «redes»)
node tests/e2e/recorrido_usabilidad.mjs http://127.0.0.1:8000 capturas imagen_flores.zip   # progreso al importar/exportar .zip y «Saber más...»
node tests/e2e/recorrido_fase6.mjs http://127.0.0.1:8000 capturas /tmp/conjuntos   # Descargas de los siete destinos
node tests/e2e/capturas_manual.mjs http://127.0.0.1:8000 docs/img/manual /tmp/conjuntos girasol.jpg   # capturas del manual (base de datos vacía; VIDEO_CAMARA=camara.y4m para la cámara simulada)
node tests/e2e/idiomas.mjs http://127.0.0.1:8000 capturas de,fr,it,pt   # la web en otros idiomas: sin claves a la vista y con el aviso de traducción (base de datos vacía)
SALIDA=capturas node tests/e2e/microbit.mjs   # Registrar con micro:bit y CSV con columna «clase» (base de datos vacía, puerto 8060)
SALIDA=capturas node tests/e2e/cyberpi.mjs [datos.csv]   # Registrar con CyberPi, lector con un puerto simulado y entrenamiento (base de datos vacía, puerto 8060, con trabajadores)
SALIDA=capturas node tests/e2e/kits.mjs   # Registrar con el kit de Arduino, lector con la placa simulada e importación (base de datos vacía, puerto 8060; con g++ y unzip)
SALIDA=capturas node tests/e2e/kit_microbit.mjs   # Registrar con el kit de micro:bit: ventana, descarga y conexiones (base de datos vacía, puerto 8060; con unzip)
SALIDA=capturas node tests/e2e/kit_modelo.mjs numeros_kit_arduino.zip kit_arduino.zip   # el modelo en la placa simulada, el lector y Pruebas (igual)
LC_ALL=C.UTF-8 SALIDA=capturas node tests/e2e/graficos.mjs registro.csv muestras   # gráficos de los modelos y «¿Por qué?» (base de datos vacía, puerto 8060, con trabajadores y TensorFlow; «muestras», de generar_muestras.py)
SALIDA=capturas node tests/e2e/microbit_palabras.mjs audio_palabras.zip microbit_palabras.zip palabra.wav otras.wav   # palabras propias para micro:bit; «palabra.wav»: una palabra repetida 12 veces o más con silencios (base de datos vacía, puerto 8060, con trabajadores y TensorFlow)
SALIDA=capturas node tests/e2e/microbit_algoritmo.mjs numeros_microbit.zip registro.csv [microbit_makecode.zip]   # «Árbol para micro:bit V2» y su exportador (base de datos vacía, puerto 8060, con trabajadores)
node tests/e2e/grupos.mjs http://127.0.0.1:8000 capturas   # cerrar un grupo y mover un proyecto a otro (base de datos vacía)
node tests/e2e/auditoria.mjs http://127.0.0.1:8000 capturas   # Auditoría, tablas ordenables, mensajes, cancelar y versión (base de datos vacía)
node tests/e2e/recorrido_fase5.mjs http://127.0.0.1:8000 capturas /tmp/conjuntos entradas   # Pruebas de texto, imagen y audio con cámara y micrófono simulados; «entradas» tiene margarita.jpg, girasol.jpg, tulipan.jpg, si.wav, no.wav e izquierda.wav que no estén en los zip
```

`tests/test_cola.py` incluye una prueba con trabajadores reales en procesos aparte (unos 5 s). `tests/test_modulos.py` prueba los diez algoritmos (1 a 2 minutos con TensorFlow; sin él, las pruebas de redes se saltan). `tests/test_pruebas.py` prueba la sección de Pruebas y el proceso predictor. `tests/test_exportadores.py` prueba las descargas y la paridad de los motores de Python, JavaScript (si hay node) y C++ (si hay g++) con el servidor.

```bash
python ejemplos/preparar.py /tmp/conjuntos && python ejemplos/evaluar.py /tmp/conjuntos   # exactitud de cada algoritmo → ejemplos/RESULTADOS.md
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
| `modelos/<id modelo>/` | Modelos entrenados (lo que guarda el módulo) y, en la fase 4, sus exportaciones |

Mientras se entrena, el trabajo usa `<datos>/trabajos/<id trabajo>/` (lista de ejemplos, punto de control para la pausa y salida). Se borra al terminar o cancelar.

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
- **Cámara y micrófono**: solo funcionan con HTTPS o en `localhost`. La cámara hace fotos sueltas o en ráfaga (4 por segundo mientras se mantiene pulsado el botón). El micrófono graba en el formato del navegador (webm u ogg con Opus) y el servidor trocea la grabación: cada segundo o, con `por_palabras`, un segundo centrado en cada palabra (`medios.separar_palabras`).

## Cola de entrenamientos y registro de modelos (fase 3)

Ver [ADR 0001](adr/0001-cola-de-trabajos-propia.md) y [modulos.md](modulos.md).

- **Estados**: `en_cola → ejecutando → terminado | fallido`; `ejecutando → pausando → pausado → (reanudar) en_cola`; `ejecutando → cancelando → cancelado`. Un trabajo en cola se puede pausar (sale de la cola) o cancelar sin más.
- **Para entrenar** hacen falta al menos dos clases con 2 ejemplos o más. Las clases con menos se ignoran. Un proyecto solo puede tener un trabajo activo.
- **Estimación**: fórmula de coste del manifiesto × factor de calibración del módulo. `previsiones()` simula el reparto entre los trabajadores para dar a cada trabajo su puesto, su hora de inicio y su hora de fin. La web muestra segundos calculados en el servidor, así que el reloj del equipo del alumnado no influye.
- **Proceso**: cada trabajo se ejecuta en un proceso hijo (`multiprocessing` con `spawn`). El módulo escribe el progreso como mucho cada medio segundo y el supervisor da un latido cada medio segundo.
- **Registro de modelos**: al terminar se crea un modelo («Modelo N») con su ficha: algoritmo y versión, parámetros, clases con su número de ejemplos, métricas (exactitud, aciertos por clase y matriz de confusión), tamaño y duración. Se puede renombrar, añadir notas y borrar. Los modelos cuentan en la cuota del proyecto.
- **API**: `GET /api/proyectos/{id}/algoritmos`, `POST …/estimar`, `POST …/entrenar`, `GET …/trabajos`, `GET|PATCH|DELETE …/modelos[/{id}]`, `GET /api/trabajos/{id}`, `POST /api/trabajos/{id}/pausar|reanudar|cancelar`, `GET /api/cola`, `GET|PATCH /api/admin/modulos[/{id}]` y `POST /api/admin/modulos/{id}/probar`. Los textos de los módulos llegan en el idioma pedido con `?idioma=`.

## Sección de Pruebas (fase 5)

- Paso «3. Pruebas» (`web/js/vistas/pruebas.js`): el alumnado prueba un modelo, o compara dos del mismo proyecto, con archivos, texto escrito (también mientras escribe), fotos de la cámara (una a una o en vivo) y el micrófono (un segundo o en continuo). Cada prueba muestra el porcentaje de cada clase con barras; la clase ganadora va resaltada. Desde el registro de modelos, el icono de la diana abre las pruebas con ese modelo.
- `GET /api/proyectos/{id}/pruebas` lista los modelos que se pueden probar; `POST /api/proyectos/{id}/probar` (multipart: `modelos` con uno o dos ids, `texto` y/o `archivos`) devuelve las probabilidades de cada modelo para cada entrada. Las entradas se normalizan como los ejemplos (`medios.py`): los sonidos largos se prueban segundo a segundo. Se guardan en `datos/tmp/` mientras se usan y se borran después: probar no cambia el proyecto.
- Los modelos se usan en un proceso aparte (`prediccion.py`, ver [ADR 0007](adr/0007-pruebas-en-el-servidor.md)) que guarda los 6 últimos en memoria y se cierra tras `[pruebas] inactividad_minutos` sin uso (10 por defecto). Como máximo se prueban `[pruebas] max_entradas` entradas de una vez (20).
- El micrófono se graba sin comprimir en el navegador (`web/js/sonido.js`) y se envía como WAV de 16 kHz; así «en continuo» puede mandar el último segundo cada 0,6 s.

## Progreso de importar y exportar

Importar o exportar un .zip puede tardar. La web abre una ventana con una barra (`web/js/progreso.js`): primero el progreso de la subida y luego el del servidor, que consulta en `GET /api/operaciones/{op}`. La web inventa el identificador `op` y lo manda con la petición (`op` en el formulario o en `?op=` al exportar); el servidor apunta cuántos ejemplos lleva en `datos/tmp/operaciones/<op>.json` (`entrenamodelosml/operaciones.py`) y lo borra al terminar. Al exportar, la descarga también muestra cuánto lleva.

## Panel de seguimiento

`GET /api/panel` devuelve un resumen según el rol. El docente ve sus grupos y proyectos; el administrador ve todo el centro, el disco del servidor y los accesos fallidos de las últimas 24 horas.
El panel muestra: proyectos con alumnado conectado, actividad reciente, proyectos sin actividad en 14 días, proyectos que más ocupan y recursos totales. Se actualiza solo cada 30 segundos.
Arriba aparece la cola de entrenamientos (los de sus proyectos para el docente, todos para el administrador), con pausar, reanudar y cancelar. Se actualiza cada 3 segundos mientras hay trabajos activos.

## Administración (fase 7)

- `rutas/administracion.py`: API del panel (`/api/admin/estado`, `/ajustes`, `/paquetes`, `/exportadores`, `/caducidad`, `/copias`, `/bd`, `/tareas/{id}`). Las operaciones largas (copias, migración) corren en un hilo; la web consulta `/api/admin/tareas/{id}`. El servidor web es un solo proceso, así que las tareas se guardan en memoria.
- `ajustes.py`: ajustes del panel en la tabla `ajustes` (mandan sobre config.toml; `aplicar()` al arrancar `servir`, `trabajador` y en cada vuelta de las tareas periódicas). Perfiles de recursos y recomendación.
- `sistema.py`: estado del servidor y latido de los trabajadores (tabla `servicios`).
- `paquetes.py`: instalar y eliminar módulos y exportadores desde .zip; `pip` en segundo plano.
- `caducidad.py`, `copias.py` (copias lógicas y migración entre bases de datos) y `periodicas.py` (hilo de `servir`: caducidad cada hora y copia diaria).
- `microbit/`: programas de MakeCode para registrar datos con una micro:bit V2 (ADR 0019). `recursos/medida.ts` se comparte con el exportador `microbit_makecode` (ADR 0021): si cambia una cuenta, los modelos ya entrenados dejan de valer. `modelo.py` genera el código de los árboles enteros y estima lo que ocupan (ADR 0020).
- `cyberpi/`: programa de mBlock para registrar datos con una CyberPi y página que los lee por el cable (ADR 0024). Un sensor nuevo es una entrada en `SENSORES` y su nombre en `locales/` (`cyberpi.sensor.…`). `tests/test_cyberpi.py` ejecuta el programa en una placa simulada; con `EMML_MICROPYTHON`, en MicroPython. `recursos/medida.py` y `pantalla.py` se comparten con el exportador `cyberpi_mblock` (ADR 0025): si cambia una cuenta de la medida, los modelos ya entrenados dejan de valer.
- `kits/`: programa de Arduino para registrar datos con el kit escolar, y el lector común a los kits (ADR 0028). `tests/test_kits.py` compila el programa con `g++` y lo ejecuta en la placa simulada de `tests/placa_r4/`. `recursos/arduino/medida.h` la usa también el exportador `kit_arduino` (ADR 0029, `tests/test_kit_arduino.py`): si cambia una cuenta, los modelos ya entrenados dejan de valer. `kits/microbit.py` hace el proyecto de MakeCode del kit de micro:bit (ADR 0030): `tests/test_kit_microbit.py` lo ejecuta en la placa simulada de `tests/placa_microbit/`, que necesita Node 22.13 o posterior. El exportador `kit_microbit` usa el mismo código de medida y el mismo reparto de pines (ADR 0031, `tests/test_kit_microbit_modelo.py`). El sonido por tonos de los dos kits hace sus cuentas en `recursos/comun/tonos.h` (ADR 0032, `tests/test_kits_sonido.py`).
- `graficos/`: dibujos de los modelos en SVG a partir del modelo portable (ADR 0027). Si cambia un dibujo, sube `VERSION` para que se rehagan los guardados. Los textos van en `graficos/locales/`; el visor, en `web/js/graficos.js`.
- `auditoria.py` y `rutas/auditoria.py`: registro de actividad en `<datos>/registros/auditoria-AAAA-MM.log` y su búsqueda (ADR 0018). **Al añadir una ruta que cambie datos**, ponla en `auditoria.RUTAS` con su tipo de suceso (o `None`), y si el tipo es nuevo añádelo a `CATEGORIAS` y a `locales/` (`auditoria.tipo.*`); la suite falla si falta. Los detalles se completan desde la ruta con `auditoria.anotar(...)`.
- Web: `web/js/vistas/admin.js` (pestañas), `admin_paneles.js` y `auditoria.js`. Las tablas con `paginar()` ya se ordenan por columnas; en las demás, `ordenar()` (`web/js/listado.js`). `data-orden` en una celda da el valor por el que se ordena si no es su texto.
- Prueba en navegador: `tests/e2e/recorrido_fase7.mjs` (con MariaDB opcional para la migración).

## Traducciones

Toda cadena visible usa una clave de `locales/`. En HTML: `data-i18n="clave"` (también `data-i18n-placeholder`, `-title`, `-aria-label`). En JavaScript: `t("clave", {dato})`. La API devuelve errores como `{"detail": {"error": "error.clave"}}`. La prueba `tests/test_locales.py` comprueba que todos los idiomas tienen las mismas claves y que no falta ninguna usada en el código; `tests/test_traducciones.py` ejecuta `herramientas/traducir.py comprobar` (traducciones completas, al día y con los mismos marcadores). Para cambiar un texto en castellano y llevar el cambio a los demás idiomas, revisar un idioma o añadir otro, ver [traducir.md](traducir.md).
