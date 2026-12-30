# Exportadores y formato portable

La sección **4. Descargas** lleva un modelo entrenado a otros sitios. Cada destino lo genera un
*exportador*; todos parten del mismo **formato portable** del modelo, que se ejecuta con un motor
propio en cada lenguaje (Python, JavaScript, Java y C++). Las pruebas comprueban que todos dan la
misma respuesta que el servidor.

| Destino | Exportador | Qué se descarga | Motor |
|---|---|---|---|
| `turbowarp` | `turbowarp` | `.zip`: extensión `.js` autocontenida + proyecto `.sb3` de ejemplo | `motor.js` |
| `appinventor` | `appinventor` | `.zip`: extensión `.aix` (según el idioma) + modelo `.json` + app `.aia` de ejemplo | `Motor.java` |
| `esp32s3`, `esp32p4`, `unor4` | `arduino` | `.zip`: sketch de Arduino + `enviar.py` + `LEEME.md` con cómo compilarlo | `emml.h` (C++) y TensorFlow Lite Micro |
| `micropython` | `micropython` | `.zip`: módulo de Python puro, `main.py` y `LEEME.md` para Thonny | el propio módulo |
| `python` | `python` | `.zip`: paquete importable con el modelo y `motor.py`, ejemplos | `motor.py` (numpy) |
| `html` | `html` | `.html` único que funciona sin conexión (cámara, micrófono, texto) | `motor.js` |

Lo exportado sale en el idioma de quien descarga: los nombres de los bloques, los comentarios
del sketch, los textos de la página, etc. están en `locales/` de cada exportador. Están los nueve
idiomas de la plataforma (ver [traducir.md](traducir.md)).

Cada `LEEME.md` termina con un **resumen técnico** del modelo (`e.resumen()`, textos en
`exportadores/locales/`): proyecto, tipo de datos, algoritmo y versión, preparación de la entrada,
fecha, exactitud y, por clase, los ejemplos que había al entrenar, cuántos usó para aprender y
cuántos apartó para validar. Los datos del registro llegan al exportador en `e.ficha`. La página
HTML lo muestra en una sección propia (`e.resumen_html()`).

## Formato portable (versión 1)

`Algoritmo.portable(carpeta)` devuelve un diccionario JSON. El proceso predictor lo calcula y lo
guarda en la carpeta del modelo (`portable.json`) la primera vez que se descarga.

```json
{"formato": "entrenamodelosml", "version": 1, "tipo": "imagen", "algoritmo": "mobilenet_v2_0.35",
 "clases": ["margarita", "girasol"], "rasgos": {...}, "red": {...}, "cabeza": {...},
 "tflite": {"archivo": "modelo_int8.tflite", "rasgos": {...}}}
```

Un módulo experimental puede usar un formato propio que solo entienda su exportador (`audio_palabras` y
`microbit_palabras`). Entonces lleva `"motor": false` y la plataforma no lo compara con el motor de Python al instalarlo.

Las matrices son `{"tipo": "f32"|"f16"|"i32"|"i16"|"i8"|"u8", "forma": [...], "b64": "..."}` (little-endian).
Con más de un millón de pesos (YAMNet) se guardan en `f16`.

**Rasgos** (de la entrada al vector que recibe la red o la cabeza):

- `bolsa`: `vocabulario` (lista), `idf` (o `null`), `norma_l2`. Cuenta las palabras del vocabulario.
- `secuencia`: `vocabulario` (palabra → número), `largo`, `desconocida`, `relleno`.
- `imagen`: `lado`, `gris`, `escala`, `desplazamiento`. Recorte cuadrado centrado y reducción bicúbica
  de Pillow (`ImageOps.fit`); los motores de JavaScript y Java la reproducen en aritmética entera.
- `log_mel`: `ventana`, `salto`, `fft`, `bandas`, `fmin`, `fmax`, `eps` y, si la red lo espera, `media` y `desviacion`.
- `mfcc`: lo mismo + `coeficientes` y `segmentos` (media, desviación y medias por tramos: 78 valores).
- `yamnet`: parches log-mel de YAMNet con su matriz mel.
- `frases` (2.0, módulo experimental «Entiende frases»): `vocabulario` (subpalabras WordPiece; las
  que siguen a otra empiezan por `##`), `desconocida` (número de `[UNK]`), `max_caracteres` (100),
  `dimension`, `vectores` (`i8`, una fila por subpalabra) y `escalas` (`f32`, una por fila). El texto
  se trocea como el `BertTokenizer` sin mayúsculas (minúsculas, sin tildes, la puntuación y los
  caracteres chinos o japoneses van aparte), cada palabra se parte en el trozo más largo del
  vocabulario y, si no se puede, cuenta como `[UNK]`. El vector de la frase es la media de
  `vectores[i] · escalas[i]` de sus subpalabras, normalizada a longitud 1 (ceros si no hay ninguna).
- `vector` (2.0, proyectos de números): `dimension`, `columnas` (nombres), `media` y `escala`. La entrada es una fila de números (lista, texto «1.5,2,3» o «1,5;2;3», o un .csv de una línea); se normaliza como `(x - media) / escala`.

Al tokenizar el texto se pasa a minúsculas, las vocales con tilde, la ü, la ñ y la ç pasan a su letra
base y cualquier otro carácter que no sea letra o cifra ASCII separa palabras.

**Red** (`red`, opcional): `{"entrada": [forma], "nodos": [...]}`. El nodo 0 es la entrada y cada nodo
dice de qué nodos sale (`x`). Operaciones: `conv`, `dwconv`, `densa`, `suma`, `media`, `maxpool`,
`relleno`, `afin`, `embedding`, `forma`, `act`; cada una puede llevar `act` (`relu`, `relu6`,
`softmax`, `sigmoide`, `tanh`). El relleno es explícito (arriba, abajo, izquierda, derecha). Las
BatchNormalization, activaciones y ZeroPadding de Keras se integran en las capas al exportar
(`modulos/comun/portable.py`).

**Cabeza**: `ninguna` (la red ya da probabilidades), `lineal` (`w`, `b` y softmax), `knn` (memoria
normalizada, etiquetas y k; con `"metrica": "euclidea"`, distancia euclídea y voto de los k más cercanos con peso
`1 / (d + 1e-6)`), `bosque` (árboles de sklearn) o `svm` (SVC con probabilidades de libsvm).

**tflite** (opcional): modelo int8 para las placas y los rasgos que espera (pueden diferir de los de la
red en float: p. ej. MobileNet 96 recibe los píxeles de 0 a 255 y el reescalado va dentro).

## Exportadores

Cada exportador es una carpeta en `entrenamodelosml/exportadores/integrados/<id>/` (o en
`<datos>/exportadores/<id>/`, que sustituye a uno integrado con el mismo id):

```toml
# manifest.toml
id = "arduino"
api = 1
version = "1.0.0"
destinos = ["esp32s3", "esp32p4", "unor4"]
tipos = ["texto", "imagen", "audio", "numeros"]
extension = "zip"
orden = 30
formatos = ["rasgos:bolsa", "cabeza:lineal", "red", ...]   # vacío: admite cualquier modelo

[[opciones]]
nombre = "entrada"
tipo = "opcion"            # opcion, booleano o texto
defecto = "serie"
opciones = [{ valor = "serie" }, { valor = "camara", destinos = ["esp32s3"], tipos = ["imagen"] }]
```

`destinos` y `tipos` en una opción o en un valor limitan dónde aparece. La web oculta las opciones
que no dejan elegir (un solo valor).

`locales/<idioma>.json`: `nombre`, `descripcion` (o `destino.<d>.nombre`/`descripcion`),
`saber_mas` o `destino.<d>.saber_mas` (instrucciones en Markdown, botón «Instrucciones»),
`opcion.<nombre>.etiqueta`/`ayuda`/`opcion.<valor>` y los textos que van dentro de lo exportado.

```python
# exportador.py
from entrenamodelosml.exportadores.api import Base, ErrorExportacion, motor

class Exportador(Base):
    def exportar(self, e):            # e: Exportacion
        ruta = e.salida / f"{e.nombre_archivo}_{e.destino}.zip"
        ...                           # e.modelo (portable), e.opciones, e.t("clave", var=valor)
        e.avance(1, 3, "empaquetando")
        return ruta
```

- `e.carpeta_modelo`: carpeta del modelo (para leer `modelo_int8.tflite` o `calibracion.npz`).
- Claves opcionales del manifiesto (2.0): `experimental = true` (etiqueta y aviso en la web),
  `dependencias` (módulos de Python; sin ellos el exportador no atiende sus destinos),
  `paquetes_pip`, `pip_indice`, `pip_ignorar_version_python` y `espacio_dependencias_mb` (para el
  botón «Instalar dependencias» del panel). Ver ADR 0014.
- `ErrorExportacion("mensaje")` se muestra al usuario tal cual (p. ej. «el modelo no cabe en la placa»).
- `motor("motor.js")` devuelve el código del motor de un lenguaje (`exportadores/motor/`).

## Placas (exportador `arduino`)

El sketch lleva `modelo.h` (generado: macros, tablas en flash y, si hay red en float, una función
`red()` con las capas en orden), `emml_nucleo.h` (tokenizador, log-mel, MFCC, capas, árboles, SVM),
`emml.h` (`clasificarTexto/Imagen/Audio/Numeros` y `leerNumeros`) y, para las redes int8, `emml_tflite.h` (librería
Chirale_TensorFlowLite, arena en PSRAM). Las operaciones de TensorFlow Lite que se registran salen
del propio `.tflite`.

- Entradas: **serie** (frases en el monitor serie; fotos y sonidos con `enviar.py`, que hace en el
  ordenador el mismo recorte que la plataforma), **cámara** (ESP32-S3 con cámara: XIAO ESP32S3 Sense,
  ESP32-S3-EYE/Freenove), **micrófono** (PDM de la XIAO, I2S de la S3-EYE o un INMP441) o, en los
  modelos de números, **sensores**: `sensores.h` con `iniciarSensores()` y `leerSensores(valores)`, que
  completa el alumnado (trae comentado un ejemplo con un acelerómetro MPU6050 que no se compila en las
  pruebas porque necesita su librería).
- UNO R4: texto clásico y números (tablas de hasta unos 180 KB; el bosque de 50 árboles del ejemplo ocupa 59 KB de programa). ESP32: hasta unos 2,4 MB de tablas.
- FQBN (los del comando de compilación del LEEME): `esp32:esp32:XIAO_ESP32S3:PSRAM=opi,PartitionScheme=huge_app`,
  `esp32:esp32:esp32s3:PSRAM=opi,FlashSize=8M,PartitionScheme=huge_app[,CDCOnBoot=cdc]`,
  `esp32:esp32:esp32p4:PSRAM=enabled,FlashSize=16M,PartitionScheme=app3M_fat9M_16MB`,
  `arduino:renesas_uno:minima` y `arduino:renesas_uno:unor4wifi`.

**El servidor no compila los sketches** (decisión de David, 2026-12-22): el resultado depende de
demasiadas cosas que la plataforma no controla (placa, procesador, PSRAM, flash, particiones,
sensores, versiones del IDE y de las librerías). En su lugar, el `LEEME.md` de cada descarga trae la
sección «Compilar y cargar en tu ordenador», generada para la placa y las opciones elegidas:
programas, paquete de placas (esp32 3.x, probado con 3.3.13; Arduino UNO R4 Boards), librerías que
usa ese sketch (Chirale_TensorFlowLite 2.0.0 si hay red int8; ESP_I2S y esp_camera vienen con el
paquete esp32), una tabla con los ajustes del menú *Herramientas*, los comandos de arduino-cli y los
problemas habituales (particiones, PSRAM, puerto, monitor serie, Chip Variant del P4).

Las pruebas de desarrollo sí compilan con arduino-cli todas las combinaciones (ver
`fase0/compilacion/` en la rama `fase0-pruebas-concepto` y las pruebas de paridad en C++ de `tests/test_exportadores.py`).

## TurboWarp

La extensión se carga sin sandbox y lleva dentro el modelo, `motor.js` y `captura.js`.

- Cámara: usa `runtime.ioDevices.video`, el mismo dispositivo que la extensión **Detección de vídeo**
  de Scratch/TurboWarp, así que los bloques de ambas se combinan.
- Micrófono: ninguna extensión de TurboWarp entrega el sonido en crudo (Detección de sonido solo
  da el volumen), así que la extensión lo captura con `getUserMedia`.
- Compatibles con lo que ya tiene TurboWarp: «reconocer el sonido (nombre) de este objeto» decodifica
  un sonido del objeto (grabado con el editor de sonidos o subido); «reconocer la imagen del
  escenario» usa `renderer.requestSnapshot`; «reconocer la imagen (dirección)» acepta los
  `data:image/...` que devuelven otras extensiones.
- El proyecto de ejemplo gira 10 × 36° con esperas de 0,1 s al reconocer la primera clase.

Se probó en Chromium con `scratch-vm` y `scratch-render` reales (los de TurboWarp derivan de ellos).

## C++ a medida (2.0)

Con la opción «a medida» (por defecto), `modelo.h` lleva el cálculo del modelo escrito en C++
(`exportadores/integrados/arduino/a_medida.py`, ADR 0012): árboles como `if/else` con hojas sin
repetir, capas densas y cabezas lineales con tamaños fijos. Convoluciones, SVM, k vecinos y texto
con bolsa de palabras siguen con el generador genérico.

Medidas con el conjunto `numeros_movimiento` (5 columnas, 4 clases, 160 filas), compilando con
arduino-cli (UNO R4 Minima con ArduinoCore-renesas; XIAO ESP32S3 con esp32 3.3.13). «Programa» es lo
que ocupa el sketch entero en la flash; el núcleo de Arduino y el código del puerto serie ya ocupan
unos 52 KB en el UNO R4 y unos 280 KB en la ESP32-S3. El tiempo es en un PC (x86, g++ -O2), solo
para comparar los dos generadores: en la placa, el sketch muestra lo que tarda cada reconocimiento.

| Modelo | UNO R4 genérico | UNO R4 a medida | ESP32-S3 genérico | ESP32-S3 a medida | Tiempo genérico → a medida |
|---|---|---|---|---|---|
| Árbol (profundidad 4) | 54 308 B | 54 132 B | 282 133 B | 281 961 B | 0,018 → 0,008 µs |
| Bosque (50 árboles, profundidad 8) | 88 532 B | 68 756 B | 316 293 B | 294 937 B | 0,25 → 0,09 µs |
| Bosque (200 árboles, profundidad 12) | 173 212 B | 107 668 B | 400 965 B | 327 109 B | 1,05 → 0,39 µs |
| Red (16 neuronas) | 55 612 B | 55 596 B | 283 385 B | 283 369 B | 0,135 → 0,096 µs |
| k vecinos (sin cambio: genérico) | 58 404 B | 58 404 B | 286 233 B | 286 233 B | 0,72 µs |

La memoria RAM global apenas cambia (4,9 KB en el UNO R4; 22,6 KB en la ESP32-S3). Falta medir el
tiempo en las placas reales.

## Números (2.0)

Todos los destinos aceptan los modelos de números (rasgos `vector`; cabezas `bosque` para el árbol y
el bosque, `knn` euclídea para los vecinos y `ninguna` con red de densas para el MLP):

| Destino | Entrada |
|---|---|
| TurboWarp | «reconocer la lista (lista)» (una lista de Scratch, un número por columna), «clase de los números (1.5, 2, 3)», «reconocer los números» y «columnas del modelo». El ejemplo trae una lista «medidas» con la fila media |
| App Inventor | `ReconocerNumeros(lista)` y la propiedad `Columnas`; la app de ejemplo parte por comas lo escrito |
| Placas | fila escrita en el monitor serie, `enviar.py PUERTO filas.csv` (cada fila con `#NUM`) o `leerSensores()` |
| Python | `predecir([1.5, 2, 3])` o `predecir("1,5; 2; 3")`; `ejemplo.py filas.csv` |
| HTML | una casilla por columna, la fila pegada o un .csv (tabla con cada fila) |

La lectura de una fila de texto es la misma en los cuatro motores: con `;` o tabulador, la coma es
decimal; si no, separan comas o espacios.

## MicroPython (2.0)

El exportador `micropython` (destino «MicroPython», para ESP32 y Raspberry Pi Pico) escribe el
modelo como un módulo de Python puro, `<nombre>.py`, más `main.py` (bucle que pide una fila o una
frase en la consola de Thonny y escribe la clase y los milisegundos; en números, ejemplo comentado de
un MPU6050 leído por I2C sin librerías) y un LEEME con los pasos en Thonny (ADR 0013).
`main.py` lee con `sys.stdin.readline()` y no con `input()`, porque el `input()` de MicroPython
se salta los caracteres que no son ASCII (las tildes y la ñ).

- Admite números (árbol, bosque, k vecinos y red de densas) y texto con bolsa de palabras y cabeza
  lineal (Naive Bayes y regresión logística). Las redes de texto, las imágenes y el sonido no.
- Los pesos van en base64 y se cargan con `array('f', a2b_base64(...))`: float32, como en la placa.
- Árboles con hasta 100 preguntas en total: `if/else` legibles, con la columna y el umbral en sus
  unidades. Con más, tablas (`array('h')` y `array('f')`): al importar un `.py`, MicroPython lo
  compila en la placa y cada pregunta escrita gasta unos 0,4 KB de RAM.
- Límite de 96 KB de tablas, para que quepa en una Pico o un ESP32 sin PSRAM.
- Opción «Motor» (solo árboles y bosques de números): «Python puro» o «emlearn-micropython»
  (experimental). Con emlearn el modelo va en `<nombre>.csv` (formato de `emlearn_trees.load_model`):
  los rasgos normalizados × 1024 en int16 y una hoja por clase ganadora, porque emlearn hace votar a
  cada árbol. La clase coincide casi siempre; los porcentajes son votos.

Medidas con `numeros_movimiento` (5 columnas, 4 clases) en el MicroPython de Unix compilado con
floats de 32 bits (como ESP32 y Pico). «RAM mínima» es el menor `-X heapsize` con el que importa el
módulo y reconoce; el tiempo, en un PC, solo sirve para comparar.

| Modelo | `.py` | RAM mínima | Tiempo (PC) |
|---|---|---|---|
| Árbol | 4,2 KB | 32 KB | 20 µs |
| Árbol con emlearn | 2,4 KB + .csv | 16 KB | 17 µs |
| Bosque (50 árboles, en tablas) | 19,5 KB | 64 KB | 111 µs |
| Bosque con emlearn | 2,4 KB + .csv | 24 KB | 19 µs |
| Red (16 neuronas) | 4,0 KB | 24 KB | 47 µs |
| k vecinos (160 ejemplos) | 7,2 KB | 32 KB | 273 µs |

`tests/test_micropython.py` ejecuta los módulos generados con CPython y, si existe
`EMML_MICROPYTHON` (ruta al ejecutable de MicroPython), también con él: mismos porcentajes que el
servidor (< 1e-5). Con `EMML_EMLEARN_MPY` (un `emlearn_trees.mpy` compilado para x64) prueba además
el motor emlearn de verdad. Para compilar ambos:

```sh
git clone https://github.com/micropython/micropython && cd micropython
make -C mpy-cross && make -C ports/unix submodules
make -C ports/unix BUILD=build-f32 PROG=micropython-f32 \
     CFLAGS_EXTRA="-DMICROPY_FLOAT_IMPL=MICROPY_FLOAT_IMPL_FLOAT" MICROPY_PY_FFI=0
# emlearn_trees.mpy (pip install emlearn pyelftools): compilar src/emlearn_trees con
# make MPY_DIR=... ARCH=x64 EMLEARN_DIR=<site-packages>/emlearn y unir el .py con
# mpy-cross -march=x64 emlearn_trees.py; tools/mpy-tool.py --merge -o emlearn_trees.mpy nativo.mpy py.mpy
```

## App Inventor

La `.aix` es genérica (no lleva el modelo): `java/construir_aix.py` la compila con appinventor-sources
y JDK 11 para cada idioma (los nombres de bloques salen de `locales/`) y deja
`recursos/aix/entrenamodelosml-<idioma>.aix`. Hay que reconstruirla solo si cambia `Motor.java`,
la plantilla del componente o sus textos. Las claves `aix.*` son nombres de bloques y de
parámetros, así que sus traducciones deben ser identificadores de Java válidos (sin espacios ni
tildes: en alemán `EineSekundeZuhoeren`, en portugués `confianca`).

## Paridad

`tests/test_exportadores.py` comprueba con modelos reales que el motor de Python, el de JavaScript
(si hay node) y el de C++ (compilado con g++) dan las mismas probabilidades; `tests/test_numeros_exportadores.py`
hace lo mismo con los cuatro algoritmos de números y añade Java (con `EMML_JSON_JAR`) que la sección de Pruebas
(diferencia < 1e-5 en texto; misma clase y < 0,02 en audio). Resultados medidos al cerrar la fase 6:

| Motor | Comparado con el servidor |
|---|---|
| Python (`motor.py`) | diferencia máxima ≤ 3e-7 en los 10 algoritmos (YAMNet 1,3e-3 por los pesos f16) |
| JavaScript | ≤ 5e-7 (YAMNet 1,3e-3); fotos reales: misma clase en el 100 % |
| Java (App Inventor) | ≤ 3,7e-7 (YAMNet 1,3e-3) |
| C++ en float (texto, red de texto, MFCC + bosque/SVM, CNN) | ≤ 1,5e-7 |
| C++ + TensorFlow Lite int8 (rasgos) | rasgos ≤ 2,5e-5; int8 frente a float: misma clase en el 100 % |

## ESP-NN y ESP-DL (2.0, experimentales)

No vienen con la plataforma: se instalan con los `.zip` de `modulos-experimentales/` (ADR 0014 y 0016).

| | `espnn` | `espdl` |
|---|---|---|
| Destinos | `esp32s3_espnn`, `esp32s31_espnn`, `esp32p4_espnn` | `esp32s3_espdl`, `esp32s31_espdl`, `esp32p4_espdl` |
| Motor en la placa | TensorFlow Lite Micro + ESP-NN | ESP-DL 3 |
| Red | `modelo_int8.tflite`, el de Arduino | `.espdl`, cuantizada en el servidor (8 o 16 bits) |
| Dependencias en el servidor | ninguna | PyTorch sin CUDA, onnx, onnxruntime (~1,2 GB); esp-ppq va en el módulo |

- Algoritmos: «CNN de imagen», «MobileNet 96», «Reconocedor de sonidos (espectrograma)» y «Detector de sonidos para placas». Los de
  imagen y audio guardan `calibracion.npz` al entrenar.
- `cuantizar.py` de `espdl` (proceso aparte): red portable → ONNX (opset 13, NCHW) → comprobación con
  onnxruntime → `esp_ppq.api.espdl_quantize_onnx` (si a 8 bits coincide menos del 90 %, las
  convoluciones en profundidad pasan a 16 bits) → `informe.json`. Se guarda en
  `<modelo>/espdl/<chip>_<bits>/` con una huella del modelo y del propio `cuantizar.py`.
- Programa común (`modulos-experimentales/comun_idf/`): `app_main.cpp`, `red_espnn.cpp` o
  `red_espdl.cpp`, `espectro.*` (mel trama a trama, FFT de esp-dsp), `microfono.h` (I2S o PDM),
  `detector.h`, `camara.h` (solo ESP32-S3) y `prueba.h` (autocomprobación al arrancar).
- Entradas: puerto serie (`enviar.py`, con `#IMG` y sonidos `.wav`), cámara (ESP32-S3) y micrófono.
- ESP-IDF 5.4 o posterior; 6.1 para el ESP32-S31. En el ESP32-P4 hay que elegir la revisión del chip.
- La consola va por USB Serial/JTAG en la XIAO ESP32S3 y la ESP32-S3-EYE, y por la UART0 en las demás.
- Comprobado con ESP-IDF 6.1.1 (compila): ESP32-S3 con micrófono, puerto serie y cámara; ESP32-S31 y
  ESP32-P4 con micrófono. Ejecutado en un ESP32-S3 simulado. **Sin probar en placa.**

Pruebas: `tests/test_experimentales.py` (las de cuantizar se saltan sin `torch` y `esp_ppq`).

