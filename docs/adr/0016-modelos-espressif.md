# ADR 0016: módulos para ESP32-S3, ESP32-S31 y ESP32-P4 con las librerías de Espressif

- Estado: propuesta (2026-12-24), pendiente de que David la valide y la pruebe en una placa. David
  pidió evaluar las librerías de Espressif y añadir como módulos experimentales lo viable, con
  interés especial en los sonidos que no son voz. Qué entra y qué no son decisiones propias.

## Contexto

La plataforma ya llevaba sonidos a la placa con una red pequeña entrenada desde cero («CNN de
espectrograma») o con MFCC y scikit-learn, ambos con el sketch de Arduino. Ese sketch usa
TensorFlow Lite Micro sin las funciones optimizadas de Espressif. ESP-DL (ADR 0014) solo servía para
imágenes, en ESP32-S3 y ESP32-P4.

## Qué se ha evaluado

| Pieza | Decisión | Motivo |
|---|---|---|
| TFLM + ESP-NN (`esp-tflite-micro`) | **Entra**: exportador `espnn` | Usa el `modelo_int8.tflite` que la plataforma ya genera; el servidor no instala nada. |
| ESP-DL + ESP-PPQ | **Se amplía**: `espdl` 0.2.0 | Ahora también audio, micrófono y ESP32-S31. ESP-PPQ es el cuantizador. |
| ESP-DSP | **Entra** en los dos | La FFT del espectrograma. |
| YAMNet recortada | **Entra**: algoritmo `audio_sonidos` | Más acierto con pocos ejemplos (tabla de abajo). |
| ESP-SR | No | Palabras de activación, órdenes de voz y limpieza de voz con modelos ya hechos: no se entrena con los ejemplos de la clase ni reconoce sonidos que no son voz. Licencia solo para chips de Espressif. |
| `esp_apa_cry_detection` | No | Detector de llanto de bebé cerrado: no se puede entrenar. |
| ESP-WHO y detectores de ESP-DL (YOLO, peatones, manos) | No | Modelos ya entrenados. Entrenar uno propio exige marcar recuadros y una GPU. |
| Reconocimiento de caras de ESP-WHO | No | Datos biométricos de menores. |
| Dirección del sonido, verificación de hablante, detección de movimiento | No | Varios micrófonos, biometría de voz o sin entrenamiento. |
| Detección de anomalías (autocodificador) | Más adelante | Aprende solo de lo «normal»: no encaja en proyectos de dos o más clases. |

Tiempos que publica Espressif (no medidos aquí), del ejemplo `person_detection` sin y con ESP-NN:
ESP32-S3 2300 → 54 ms, ESP32-P4 1395 → 73 ms, ESP32-S31 1669 → 72 ms. Fuente:
[esp-tflite-micro](https://github.com/espressif/esp-tflite-micro). Otras fuentes:
[ESP-NN](https://github.com/espressif/esp-nn), [ESP-DL](https://github.com/espressif/esp-dl),
[ESP-PPQ](https://github.com/espressif/esp-ppq), [ESP-DSP](https://github.com/espressif/esp-dsp),
[ESP-SR](https://github.com/espressif/esp-sr), [ESP-WHO](https://github.com/espressif/esp-who).

### Comparación con sonidos reales

400 grabaciones de ESC-50 (10 clases sin voz, los 5 grupos oficiales; CC BY-NC, solo para evaluar, no
se distribuyen). Acierto medio con datos no vistos:

| Algoritmo | Con todos los ejemplos | Con 8 por clase | Tamaño |
|---|---|---|---|
| MFCC + bosque | 79,5 % | 68,5 % | – |
| CNN de espectrograma (la que había) | 87,0 % | 74,0 % | 12 KB |
| YAMNet recortada en la capa 6 («pequeño») | 93,0 % | 88,5 % | 180 KB |
| YAMNet recortada en la capa 9 («mediano») | 96,5 % | 94,5 % | 915 KB |
| YAMNet entera | 95,7 % | 92,7 % | – |

El módulo terminado, con aumento de datos: 96,8 % (mediano) y 94,2 % (pequeño) ya en 8 bits. La capa
de corte se eligió con estos mismos datos, así que las cifras son algo optimistas.

## Decisión

- **`audio_sonidos`** («Detector de sonidos para placas»): las primeras capas de YAMNet (Apache 2.0) y una
  regresión logística convertida en la última capa. Se descarga para
  TurboWarp, App Inventor, Python, HTML y los dos exportadores de abajo (no para el sketch de Arduino).
- **`espnn`**: proyecto de ESP-IDF para los tres chips, con imagen y audio, sin dependencias en el
  servidor. Es la opción recomendada para empezar.
- **`espdl` 0.2.0**: la misma red con el motor ESP-DL; necesita PyTorch en el servidor.
- Los dos comparten el programa (`modulos-experimentales/comun_idf/`), que `empaquetar.py` copia
  dentro de cada `.zip` para que se instalen por separado.
- **Escucha continua**: micrófono I2S o PDM, espectrograma trama a trama, una clasificación cada
  250 ms, umbral de volumen y detector con aviso de comienzo y final. `alDetectar()` es el sitio donde
  el alumnado pone lo suyo (un LED, un relé).
- **Autocomprobación**: al arrancar, la placa reconoce un ejemplo de calibración y lo compara con el
  resultado de la plataforma; si no coincide, escribe `#ERROR`.
- **ESP32-P4**: opción «revisión del chip». ESP-IDF reciente compila por defecto para la revisión 3,
  que no arranca en los chips 1.x; por defecto generamos para 1.x.
- **ESP32-S31**: necesita ESP-IDF 6.1; las instrucciones de IA solo están en el núcleo 1, así que la
  red va ahí y el micrófono en el 0.

## Fallos encontrados

- **`espdl` 0.1.0 reiniciaba la placa**: el ONNX no decía `dilations` en las convoluciones y ESP-DL
  leía un 0. Corregido en 0.2.0; los modelos ya cuantizados se rehacen solos.
- **QEMU 9.2.2 (esp32s3)** calcula mal `EE.LD.ACCX` con valores negativos. Con él fallan ESP-NN 1.6 y
  algunas capas de ESP-DL aunque estén bien. No sirve para dar por malo ni por bueno ese código SIMD.

## Qué está comprobado y qué no

- Compila con ESP-IDF 6.1.1 en los tres chips y con los dos motores (detalle en
  [exportadores.md](../exportadores.md)).
- ESP32-S3 simulado, 8 sonidos reales, ESP-NN: la misma clase que la plataforma en todos, diferencia
  máxima 0,013. MobileNet 96 con ESP-NN también pasa la autocomprobación en el simulador
  (núcleos en C, por el fallo de QEMU). ESP-DL: la red «pequeño» pasa su prueba exacta capa por capa.
- Motores de Python y JavaScript con el modelo «mediano»: misma clase que el servidor, diferencia
  máxima 4e-4. El de Java usa el mismo formato, pero no se ha ejecutado con este modelo.
- **Sin probar en ninguna placa real**: ni tiempos, ni micrófonos, ni cámaras. Tampoco con ESP-IDF 5.4.
