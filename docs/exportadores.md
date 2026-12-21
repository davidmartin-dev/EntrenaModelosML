# Exportadores y formato portable

La sección **4. Descargas** lleva un modelo entrenado a otros sitios. Cada destino lo genera un
*exportador*; todos parten del mismo **formato portable** del modelo, que se ejecuta con un motor
propio en cada lenguaje (Python, JavaScript, Java y C++). Las pruebas comprueban que todos dan la
misma respuesta que el servidor.

| Destino | Exportador | Qué se descarga | Motor |
|---|---|---|---|
| `turbowarp` | `turbowarp` | `.zip`: extensión `.js` autocontenida + proyecto `.sb3` de ejemplo | `motor.js` |
| `appinventor` | `appinventor` | `.zip`: extensión `.aix` (según el idioma) + modelo `.json` + app `.aia` de ejemplo | `Motor.java` |
| `esp32s3`, `esp32p4`, `unor4` | `arduino` | `.zip`: sketch de Arduino + `enviar.py` (+ `compilacion.txt`) | `emml.h` (C++) y TensorFlow Lite Micro |
| `python` | `python` | `.zip`: paquete importable con el modelo y `motor.py`, ejemplos | `motor.py` (numpy) |
| `html` | `html` | `.html` único que funciona sin conexión (cámara, micrófono, texto) | `motor.js` |

Lo exportado sale en el idioma de quien descarga: los nombres de los bloques, los comentarios
del sketch, los textos de la página, etc. están en `locales/` de cada exportador.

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

Las matrices son `{"tipo": "f32"|"f16"|"i32"|"i16"|"u8", "forma": [...], "b64": "..."}` (little-endian).
Con más de un millón de pesos (YAMNet) se guardan en `f16`.

**Rasgos** (de la entrada al vector que recibe la red o la cabeza):

- `bolsa`: `vocabulario` (lista), `idf` (o `null`), `norma_l2`. Cuenta las palabras del vocabulario.
- `secuencia`: `vocabulario` (palabra → número), `largo`, `desconocida`, `relleno`.
- `imagen`: `lado`, `gris`, `escala`, `desplazamiento`. Recorte cuadrado centrado y reducción bicúbica
  de Pillow (`ImageOps.fit`); los motores de JavaScript y Java la reproducen en aritmética entera.
- `log_mel`: `ventana`, `salto`, `fft`, `bandas`, `fmin`, `fmax`, `eps` y, si la red lo espera, `media` y `desviacion`.
- `mfcc`: lo mismo + `coeficientes` y `segmentos` (media, desviación y medias por tramos: 78 valores).
- `yamnet`: parches log-mel de YAMNet con su matriz mel.

Al tokenizar el texto se pasa a minúsculas, las vocales con tilde, la ü, la ñ y la ç pasan a su letra
base y cualquier otro carácter que no sea letra o cifra ASCII separa palabras.

**Red** (`red`, opcional): `{"entrada": [forma], "nodos": [...]}`. El nodo 0 es la entrada y cada nodo
dice de qué nodos sale (`x`). Operaciones: `conv`, `dwconv`, `densa`, `suma`, `media`, `maxpool`,
`relleno`, `afin`, `embedding`, `forma`, `act`; cada una puede llevar `act` (`relu`, `relu6`,
`softmax`, `sigmoide`, `tanh`). El relleno es explícito (arriba, abajo, izquierda, derecha). Las
BatchNormalization, activaciones y ZeroPadding de Keras se integran en las capas al exportar
(`modulos/comun/portable.py`).

**Cabeza**: `ninguna` (la red ya da probabilidades), `lineal` (`w`, `b` y softmax), `knn` (memoria
normalizada, etiquetas y k), `bosque` (árboles de sklearn) o `svm` (SVC con probabilidades de libsvm).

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
tipos = ["texto", "imagen", "audio"]
extension = "zip"
orden = 30
formatos = ["rasgos:bolsa", "cabeza:lineal", "red", ...]   # vacío: admite cualquier modelo

[[opciones]]
nombre = "entrada"
tipo = "opcion"            # opcion, booleano o texto
defecto = "serie"
opciones = [{ valor = "serie" }, { valor = "camara", destinos = ["esp32s3"], tipos = ["imagen"] }]

[[opciones]]
nombre = "comprobar"
tipo = "booleano"
defecto = true
herramienta = "arduino_cli"   # la web la oculta si el servidor no tiene la herramienta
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

- `e.carpeta_modelo`: carpeta del modelo (para leer `modelo_int8.tflite`).
- `e.herramientas["arduino_cli"]`: ruta de arduino-cli si el servidor lo tiene (`[exportar] arduino_cli`
  en `config.toml` o en el PATH).
- `ErrorExportacion("mensaje")` se muestra al usuario tal cual (p. ej. «el modelo no cabe en la placa»).
- `motor("motor.js")` devuelve el código del motor de un lenguaje (`exportadores/motor/`).

## Placas (exportador `arduino`)

El sketch lleva `modelo.h` (generado: macros, tablas en flash y, si hay red en float, una función
`red()` con las capas en orden), `emml_nucleo.h` (tokenizador, log-mel, MFCC, capas, árboles, SVM),
`emml.h` (`clasificarTexto/Imagen/Audio`) y, para las redes int8, `emml_tflite.h` (librería
Chirale_TensorFlowLite, arena en PSRAM). Las operaciones de TensorFlow Lite que se registran salen
del propio `.tflite`.

- Entradas: **serie** (frases en el monitor serie; fotos y sonidos con `enviar.py`, que hace en el
  ordenador el mismo recorte que la plataforma), **cámara** (ESP32-S3 con cámara: XIAO ESP32S3 Sense,
  ESP32-S3-EYE/Freenove) o **micrófono** (PDM de la XIAO, I2S de la S3-EYE o un INMP441).
- UNO R4: solo texto clásico (tablas de hasta unos 180 KB). ESP32: hasta unos 2,4 MB de tablas.
- FQBN usados al compilar: `esp32:esp32:XIAO_ESP32S3:PSRAM=opi,PartitionScheme=huge_app`,
  `esp32:esp32:esp32s3:PSRAM=opi,FlashSize=8M,PartitionScheme=huge_app[,CDCOnBoot=cdc]`,
  `esp32:esp32:esp32p4:PSRAM=enabled,FlashSize=16M,PartitionScheme=app3M_fat9M_16MB`,
  `arduino:renesas_uno:minima` y `arduino:renesas_uno:unor4wifi`.

### Comprobar que compila: el servicio de compilación

Compilar un sketch con TensorFlow Lite para un ESP32 tarda de 1 a 3 minutos y ocupa varios
núcleos: pesa más que entrenar muchos modelos. Por eso la descarga nunca espera a compilar
(ADR 0009). Con la opción «Comprobar que compila», el sketch descargado se copia a
`datos/compilaciones/<id>/` y entra en la cola de un servicio aparte,
`entrenamodelosml compilador`, que lo compila con arduino-cli, con su propia prioridad (`nice`) y
su número de compilaciones a la vez. El resultado (tamaños y mensajes) aparece en la página de
Descargas, en «Comprobaciones de compilación», que se actualiza sola.

La casilla solo se puede marcar si el servicio está en marcha (da señales de vida cada 5 s en la
tabla `servicios`) y tiene lo que necesita la placa. El servicio publica al arrancar, y cada
`revisar_minutos`, qué tiene instalado:

- `arduino-cli` (ruta en `[compilacion] arduino_cli` o en el PATH);
- los núcleos `esp32:esp32` ≥ 3.0 (con las placas ESP32-S3 y ESP32-P4; trae `ESP_I2S` y
  `esp_camera`) y `arduino:renesas_uno`;
- las librerías que incluye cada sketch (`#include <...>`): `Chirale_TensorFlowLite` para las
  redes int8 y `ESP_I2S` para el micrófono. Se miran al descargar; si falta alguna, el sketch se
  descarga igual y un aviso dice qué falta.

Instalación (con el mismo usuario que ejecuta el servicio, o con `config_arduino` apuntando a un
`arduino-cli.yaml` propio):

```sh
arduino-cli core update-index --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core install esp32:esp32 --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core install arduino:renesas_uno
arduino-cli lib install Chirale_TensorFlowLite
entrenamodelosml compilador --revisar   # dice, placa a placa, si está listo o qué falta
entrenamodelosml compilador             # el servicio (systemd: un servicio aparte; Docker: otro contenedor)
```

El servicio comparte con el servidor web la base de datos y la carpeta de datos. Opciones en
`[compilacion]` de `config.toml`: `procesos` (compilaciones a la vez, 1), `hilos` (`--jobs`, 2),
`prioridad` (`nice`, 10), `tiempo_max` (900 s) y `max_por_proyecto` (3 pendientes por proyecto).
Si se para el servicio, la compilación en curso vuelve a la cola; si se cancela desde la página,
se detiene y se borra su carpeta.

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

## App Inventor

La `.aix` es genérica (no lleva el modelo): `java/construir_aix.py` la compila con appinventor-sources
y JDK 11 para cada idioma (los nombres de bloques salen de `locales/`) y deja
`recursos/aix/entrenamodelosml-<idioma>.aix`. Hay que reconstruirla solo si cambia `Motor.java`,
la plantilla del componente o sus textos.

## Paridad

`tests/test_exportadores.py` comprueba con modelos reales que el motor de Python, el de JavaScript
(si hay node) y el de C++ (compilado con g++) dan las mismas probabilidades que la sección de Pruebas
(diferencia < 1e-5 en texto; misma clase y < 0,02 en audio). Resultados medidos al cerrar la fase 6:

| Motor | Comparado con el servidor |
|---|---|
| Python (`motor.py`) | diferencia máxima ≤ 3e-7 en los 10 algoritmos (YAMNet 1,3e-3 por los pesos f16) |
| JavaScript | ≤ 5e-7 (YAMNet 1,3e-3); fotos reales: misma clase en el 100 % |
| Java (App Inventor) | ≤ 3,7e-7 (YAMNet 1,3e-3) |
| C++ en float (texto, red de texto, MFCC + bosque/SVM, CNN) | ≤ 1,5e-7 |
| C++ + TensorFlow Lite int8 (rasgos) | rasgos ≤ 2,5e-5; int8 frente a float: misma clase en el 100 % |
