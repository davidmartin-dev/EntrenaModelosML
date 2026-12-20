# Fase 0: pruebas de concepto

Resultado: las piezas de riesgo funcionan. La cola soporta 30 proyectos con estimación, pausa y cancelación; el preprocesado y los clasificadores dan el mismo resultado en Python, C++, JavaScript y Java; y entrenar por transferencia en CPU tarda unos 5 s por proyecto. Los sketches compilan para UNO R4, ESP32-S3 y ESP32-P4 (este último sin cámara) y la extensión .aix de App Inventor compila. El servidor del colegio entrena 30 proyectos en 0,7 minutos con 4 trabajadores. Falta probar en placas reales, en el Companion y en TurboWarp.

| Prueba | Carpeta | Resultado |
| --- | --- | --- |
| Cola de trabajos | `cola/` | 30 proyectos y 3 trabajadores: error de hora de inicio 0,13 s en una cola de 22 s; calibración 1,41 frente a 1,40 real; pausa al 10 % y reanudación, cancelación en cola, en ejecución y forzada |
| Audio log-mel | `audio_paridad/` | C++ float32 y JS frente a Python: diferencia máxima 2,0e-3 en escala logarítmica |
| Texto clásico | `texto_clasico/` | NB y RL en C++ y JS iguales a sklearn (error < 6e-7). UNO R4: 1000 palabras y 4 clases ocupan 32,9 KB de flash y 5,0 KB de RAM (estimado) |
| Compilación en placas | `compilacion/` | arduino-cli, esp32 3.3.13. Texto: UNO R4 Minima 44,8 KB flash / 4,4 KB RAM, UNO R4 WiFi 62,4 / 7,2 KB, ESP32-S3 279 / 22 KB (el clasificador añade unos 5 KB). Imagen con cámara en XIAO ESP32-S3: 1086 KB / 36 KB. Inferencia sin cámara en ESP32-P4: 1108 KB, necesita partición de 3 MB. La cámara del P4 (MIPI-CSI) no funciona con esp_camera |
| Imagen | `imagen_micro/` | MobileNetV2 0,35 96 px int8: 631 KB, exactitud 87,8 % (float 88,9 %). Embedding 6 ms/imagen, capa final 3,6 s. CNN desde cero: 51 % con 300 imágenes |
| TurboWarp | `turbowarp/` | Extensión autocontenida de 3,8 MB, 6 bloques; misma clase que Keras en 21 de 21 imágenes (diferencia 5,9e-7) |
| App Inventor | `appinventor/` | Núcleo Java igual a sklearn (2,7e-8). `es.entrenamodelosml.aix` compilada con JDK 11 (13,9 KB), tras añadir la categoría a la propiedad `ArchivoModelo` |
| Medidas del servidor | `medidas/` | Servidor del colegio (i7-6700T, 8 hilos, 15,5 GB, sin GPU): embedding 5,45 ms/imagen a 96 px y 10,3 ms a 224 px, capa final 2,1 s. Recomienda perfil medio, 4 trabajadores, 5,3 s por proyecto de 150 imágenes y 0,7 minutos para 30 proyectos |

Decisiones: ver `docs/adr/`.

## Pendiente para cerrar la fase 0
1. Probar en placa: `imagen_micro/sketch_prueba_inferencia` (ESP32-S3 y ESP32-P4) para medir tiempo por inferencia y arena, `sketch_esp32s3_camara` en la XIAO ESP32S3 Sense y `texto_clasico/arduino_ejemplo.ino` en UNO R4.
2. Probar `es.entrenamodelosml.aix` en el Companion de App Inventor.
3. Probar `flores_turbowarp.js` en TurboWarp con la cámara.

## Notas para la implementación
- `tf.lite.Interpreter` está obsoleto en TensorFlow 2.20+: usar el paquete `ai-edge-litert` para la conversión y las pruebas int8.
- El paquete `tensorflowjs` de PyPI no funciona con Python 3.13 y TF 2.22. No hace falta: la extensión usa la red base publicada de Teachable Machine y solo exporta la capa final en JSON.
- MobileNetV2 int8 necesita una arena de 300 a 600 KB: imprescindible PSRAM en ESP32.
- ESP32-P4: exportar con `FlashSize=16M` y `PartitionScheme=app3M_fat9M_16MB`; la captura de cámara necesita código propio (esp_video), no `esp_camera`.
- arduino-cli exige que la carpeta del sketch se llame como el `.ino`: la exportación debe generar `nombre/nombre.ino`.

## Cómo reproducir
```bash
python3 -m venv venv && venv/bin/pip install numpy scipy scikit-learn tensorflow-cpu pillow
cd fase0/cola && python demo.py
cd ../audio_paridad && ../../venv/bin/python comparar.py        # necesita g++ y node
cd ../texto_clasico && ../../venv/bin/python comparar.py
cd ../imagen_micro && ../../venv/bin/python prueba_imagen.py RUTA/flower_photos
cd ../compilacion && ./compilar.sh RUTA/model_data.h       # necesita arduino-cli con los núcleos
```
