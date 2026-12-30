# ADR 0004: Formato de los paquetes exportados

- Estado: aceptada con cambios (fase 6, ver ADR 0008)
- Fecha: 2026-12-20

## Decisión
- **TurboWarp**: un único .js autocontenido (TensorFlow.js 4.22 + red base + capa final, 3,8 MB) que se carga desde archivo sin sandbox. Funciona sin conexión.
- **Arduino/ESP32**: carpeta de sketch con `model_data.h` (modelo TFLite int8), `clases.h`, pines de la cámara de la placa elegida y la librería Chirale_TensorFlowLite. Los modelos de texto clásicos se exportan a C++ puro, sin TensorFlow.
- **Arduino UNO R4** (32 KB SRAM): solo modelos de texto clásicos. Un modelo de 1000 palabras y 4 clases ocupa 32,9 KB de flash y 5,0 KB de RAM.
- **App Inventor**: una extensión .aix genérica publicada en el repositorio que carga el modelo (.json) desde los Medios de la app. Texto en Java puro; imagen y audio con TensorFlow.js en un WebViewer oculto (fase 6).

## Pendiente en su momento
Hecho desde entonces: los sketches se compilan y la .aix se entrega con su .aia de ejemplo.

Compilar los sketches con arduino-cli para ESP32-S3, ESP32-P4 y UNO R4, probarlos en placa y compilar la .aix.

## Ampliación (2026-12-21, antes de la fase 6)
A petición de David:

- **Dos destinos nuevos**:
  - **Librería Python 3**: un paquete con el modelo, el preprocesado y una función `predecir()`. Sirve para usar el modelo en un ordenador o en una Raspberry Pi, en un script o en un cuaderno. Necesita numpy y, para las redes, `ai-edge-litert`.
  - **Documento HTML5/CSS/JavaScript único**: una sola página que funciona sin conexión y sin servidor (doble clic). Lleva el modelo incrustado y prueba con cámara, micrófono o texto, como la sección de Pruebas. Las redes van con TensorFlow.js incrustado, igual que en TurboWarp.
  - En los manifiestos se llaman `python` y `html` (`DESTINOS` en `entrenamodelosml/modulos/__init__.py`).
- **Exportadores como módulos con textos traducibles**: cada destino será una carpeta `entrenamodelosml/exportadores/integrados/<id>/` con `manifest.toml` (destino, tipos de proyecto, opciones), `exportador.py` y `locales/<idioma>.json`. Los textos usan el mismo mecanismo que los módulos de algoritmos (`entrenamodelosml/textos.py`): nombre, descripción, etiquetas de las opciones, instrucciones de uso en Markdown («saber_mas») y los textos que van **dentro** de lo exportado (nombres de los bloques de TurboWarp y App Inventor, comentarios del sketch, la página HTML), para que la descarga salga en el idioma del alumnado.

## Resultado (fase 6)
- TurboWarp, la página HTML y App Inventor no usan TensorFlow.js: usan motores propios en JavaScript y Java (ADR 0008).
- La librería de Python no necesita `ai-edge-litert`: el motor de numpy ejecuta también las redes.
- Las placas reciben un sketch con el modelo en `modelo.h`: C++ puro para texto, MFCC y redes pequeñas, y TensorFlow Lite Micro int8 para las redes de imagen y sonido. Se compilaron las doce combinaciones de placa y entrada con arduino-cli (esp32 3.3.13 y renesas_uno).
- Detalles en `docs/exportadores.md`.
