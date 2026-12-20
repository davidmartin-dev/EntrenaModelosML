# Fase 0: pruebas de concepto

Resultado: las piezas de riesgo funcionan. La cola soporta 30 proyectos con estimación, pausa y cancelación; el preprocesado y los clasificadores dan el mismo resultado en Python, C++, JavaScript y Java; y entrenar por transferencia en CPU tarda unos 5 s por proyecto. Falta compilar y probar en placas reales y compilar la .aix de App Inventor.

| Prueba | Carpeta | Resultado |
| --- | --- | --- |
| Cola de trabajos | `cola/` | 30 proyectos y 3 trabajadores: error de hora de inicio 0,13 s en una cola de 22 s; calibración 1,41 frente a 1,40 real; pausa al 10 % y reanudación, cancelación en cola, en ejecución y forzada |
| Audio log-mel | `audio_paridad/` | C++ float32 y JS frente a Python: diferencia máxima 2,0e-3 en escala logarítmica |
| Texto clásico | `texto_clasico/` | NB y RL en C++ y JS iguales a sklearn (error < 6e-7). UNO R4: 1000 palabras y 4 clases ocupan 32,9 KB de flash y 5,0 KB de RAM |
| Imagen | `imagen_micro/` | MobileNetV2 0,35 96 px int8: 631 KB, exactitud 87,8 % (float 88,9 %). Embedding 6 ms/imagen, capa final 3,6 s. CNN desde cero: 51 % con 300 imágenes |
| TurboWarp | `turbowarp/` | Extensión autocontenida de 3,8 MB, 6 bloques; misma clase que Keras en 21 de 21 imágenes (diferencia 5,9e-7) |
| App Inventor | `appinventor/` | Núcleo Java igual a sklearn (2,7e-8). Componente escrito; compilación .aix pendiente |
| Medidas del servidor | `medidas/` | Script para ejecutar en el servidor del colegio; aquí recomienda 2 trabajadores y 1,3 minutos para 30 proyectos |

Decisiones: ver `docs/adr/`.

## Pendiente para cerrar la fase 0
1. Compilar los sketches con arduino-cli (ESP32-S3, ESP32-P4, UNO R4) y probarlos en placa: tiempo por inferencia y memoria real.
2. Compilar la extensión .aix y probarla en el Companion de App Inventor.
3. Probar `flores_turbowarp.js` en TurboWarp con la cámara.
4. Ejecutar `medidas/medir_servidor.py` en el servidor del colegio.

## Notas para la implementación
- `tf.lite.Interpreter` está obsoleto en TensorFlow 2.20+: usar el paquete `ai-edge-litert` para la conversión y las pruebas int8.
- El paquete `tensorflowjs` de PyPI no funciona con Python 3.13 y TF 2.22. No hace falta: la extensión usa la red base publicada de Teachable Machine y solo exporta la capa final en JSON.
- MobileNetV2 int8 necesita una arena de 300 a 600 KB: imprescindible PSRAM en ESP32.

## Cómo reproducir
```bash
python3 -m venv venv && venv/bin/pip install numpy scipy scikit-learn tensorflow-cpu pillow
cd fase0/cola && python demo.py
cd ../audio_paridad && ../../venv/bin/python comparar.py        # necesita g++ y node
cd ../texto_clasico && ../../venv/bin/python comparar.py
cd ../imagen_micro && ../../venv/bin/python prueba_imagen.py RUTA/flower_photos
```
