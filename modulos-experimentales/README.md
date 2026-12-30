# Módulos experimentales

Módulos que **no vienen con la plataforma** porque necesitan mucho espacio o programas aparte. Se
instalan desde *Administración > Módulos* con su .zip y la web los marca como «Experimental»
(ver [ADR 0014](../docs/adr/0014-modulos-experimentales.md)).

| Carpeta | Qué es | Necesita |
|---|---|---|
| `texto_frases` | Algoritmo «Entiende frases» (texto): vectores de frases multilingües + regresión logística. Se descarga para TurboWarp, App Inventor, Python y HTML. | numpy y scikit-learn (ya instalados). Descarga 433 MB de Hugging Face la primera vez (`sentence-transformers/static-similarity-mrl-multilingual-v1`, Apache 2.0). |
| `audio_sonidos` | Algoritmo «Detector de sonidos para placas» (audio): palmas, timbres, golpes, ladridos… Las primeras capas de YAMNet más una capa propia. Necesita pocos ejemplos y cabe en una placa. | TensorFlow (el mismo que YAMNet y las CNN) y los pesos de YAMNet. |
| `numeros_microbit` | Algoritmo «Árbol para micro:bit V2» (números): árbol o bosque pequeño con números enteros, con límites y avisos para la placa. Ver [la guía](../docs/microbit.md). | La plataforma 2.1 o posterior. |
| `microbit_makecode` | Exportador de proyectos de MakeCode (`.mkcd`) para micro:bit V2, con bloques propios. Para los modelos de `numeros_microbit`. | La plataforma 2.1 o posterior. En el aula, internet para abrir MakeCode. |
| `audio_palabras` | Algoritmo «Palabras para micro:bit V2» (audio): de una a tres palabras de activación grabadas por el grupo. Lleva una red de partida y un banco de otras palabras en castellano (7 MB). Ver [ADR 0023](../docs/adr/0023-palabras-propias-microbit.md). | La plataforma 2.1 o posterior y TensorFlow. |
| `microbit_palabras` | Exportador de proyectos de MakeCode (`.mkcd`) que escuchan esas palabras. Solo para los modelos de `audio_palabras`. | La plataforma 2.1 o posterior. En el aula, internet para abrir MakeCode. |
| `cyberpi_mblock` | Exportador de proyectos de mBlock (`.mblock`) para CyberPi, con el modelo en Python, o de una extensión de bloques. Para los modelos de números cuyas columnas ha medido una CyberPi. Ver [la guía](../docs/cyberpi.md). | La plataforma 2.1 o posterior. En el aula, internet para abrir mBlock. |
| `numeros_kit_arduino` | Algoritmo «Árbol para el kit de Arduino» (números): árbol o bosque pequeño que da las mismas respuestas en la placa, con límites y avisos. Ver [la guía](../docs/kit-arduino.md). | La plataforma 2.1 o posterior. |
| `kit_arduino` | Exportador del programa completo para la Arduino UNO R4 WiFi y el kit escolar. Para los modelos de números cuyas columnas ha medido el kit. | La plataforma 2.1 o posterior. En el ordenador, el IDE de Arduino. |
| `numeros_kit_microbit` | Algoritmo «Árbol para el kit de micro:bit» (números): árbol o bosque pequeño con números enteros, con límites y avisos. Ver [la guía](../docs/kit-microbit.md). | La plataforma 2.1 o posterior. |
| `kit_microbit` | Exportador del proyecto de MakeCode para la micro:bit V2 y el kit escolar, con bloques para sus salidas. Para los modelos de «Árbol para el kit de micro:bit». | La plataforma 2.1 o posterior. En el ordenador, un navegador. |
| `espnn` | Exportador de proyectos de ESP-IDF para ESP32-S3, ESP32-S31 y ESP32-P4 con TensorFlow Lite Micro y ESP-NN. Imagen y audio, con cámara o micrófono en escucha continua. | Nada en el servidor. ESP-IDF 5.4 o posterior en el ordenador (6.1 para el ESP32-S31). |
| `espdl` | Lo mismo con el motor ESP-DL: la red se cuantiza en el servidor. | PyTorch (sin CUDA), onnx y onnxruntime: ~1,2 GB (esp-ppq va dentro del .zip). El panel los instala con el botón «Instalar dependencias». ESP-IDF como en `espnn`. |

`comun_idf/` no es un módulo: es el programa de la placa que comparten `espnn` y `espdl`. Se copia
dentro de sus .zip al crearlos. Por qué están estos y no otros:
[ADR 0016](../docs/adr/0016-modelos-espressif.md).

## Crear los .zip

    python modulos-experimentales/empaquetar.py            # todos
    python modulos-experimentales/empaquetar.py espdl      # uno

Quedan en `modulos-experimentales/dist/<id>-<versión>.zip`, listos para adjuntarlos a una release.

## Estado

- «Entiende frases»: probado en el servidor y con los motores de Python, JavaScript y Java
  (mismos porcentajes). Con frases muy cortas en castellano separa peor que en inglés.
- «Detector de sonidos para placas»: 96,8 % de acierto (mediano) y 94,2 % (pequeño) con 10 clases de sonidos reales.
- «Árbol para micro:bit V2»: mismos votos en el servidor y en el código de la placa.
- «micro:bit V2 (MakeCode)»: compila con el compilador oficial (9.1.3), se importa en el editor y en el simulador responde
  lo mismo que el modelo. Validado en la fase 4 de la 2.1.
- «Palabras para micro:bit V2» y su exportador: prototipo validado en una placa (19 de 20). Los módulos compilan con el
  compilador oficial y David los ha probado en su placa sin problemas.
- «CyberPi (mBlock)»: mismas respuestas que el servidor en una placa simulada y en MicroPython 1.11. El programa de
  Python y los bloques están validados por David en su placa.
- «Árbol para el kit de Arduino» y su exportador: el programa compila con el núcleo 1.6.0 de Arduino y en una placa simulada
  responde lo mismo que el servidor. Validado por David en su placa.
- «Árbol para el kit de micro:bit» y su exportador: compila con el editor oficial y responde lo mismo que el servidor en
  su simulador. Validado por David en su placa, con las cuatro salidas.
- El sonido por tonos de los dos kits (0.2.0): compila para las dos placas; la Arduino simulada responde lo mismo que el
  servidor. Validado por David en sus placas.
- `espnn` y `espdl`: compilan con ESP-IDF 6.1.1 para los tres chips. Ejecutado en un ESP32-S3 simulado.
  **Sin probar en una placa real.**
- `espdl` 0.1.0 reiniciaba la placa al cargar la red: usa la 0.2.1. La 0.2.0 no puede instalar sus paquetes con Python 3.14 (Ubuntu 26.04).
