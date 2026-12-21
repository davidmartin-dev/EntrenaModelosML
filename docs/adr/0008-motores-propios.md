# ADR 0008: Formato portable y motores propios en cada lenguaje

- Estado: aceptada (fase 6)
- Fecha: 2026-12-21

## Contexto
La fase 0 (ADR 0004) proponía TensorFlow.js para TurboWarp, la página HTML y App Inventor (en un
WebViewer oculto), y TensorFlow Lite para las placas. Al empezar la fase 6 había diez algoritmos con
cuatro familias de modelos (texto clásico, redes de Keras, vecinos sobre MobileNet, bosque/SVM sobre
MFCC) y la exigencia de que lo descargado reconozca igual que la sección de Pruebas.

## Decisión
- Cada algoritmo describe su modelo en un **formato portable** común (`Algoritmo.portable()`, ver
  `docs/exportadores.md`): preparación de la entrada, grafo de capas sencillo y cabeza.
- Hay un **motor propio** pequeño en cada lenguaje que ejecuta ese formato: `motor.py` (numpy, la
  referencia), `motor.js` (sin dependencias), `Motor.java` (App Inventor, sin dependencias) y
  `emml_nucleo.h`/`emml.h` (C++ para las placas, sin memoria dinámica). Las redes int8 de las placas
  siguen yendo con TensorFlow Lite Micro.
- Los motores reproducen también la preparación de la entrada del servidor, incluida la reducción
  bicúbica de Pillow, para que la paridad sea exacta.
- App Inventor usa una **.aix genérica por idioma** que lee el modelo de los Medios de la app; no se
  compila nada al descargar.

## Por qué no TensorFlow.js
- Pesa 3,8 MB en cada extensión o página y no cubre los bosques, SVM ni vecinos.
- En App Inventor obligaba a un WebViewer oculto, lento y frágil en los móviles del aula.
- Con un motor propio las pruebas comparan número a número con el servidor (diferencias de 1e-7).
- Rendimiento suficiente: MobileNet de 224 px tarda unos 120 ms en JavaScript y 55 ms en Java; YAMNet
  unos 120 ms y 63 ms.

## Consecuencias
- Un algoritmo nuevo que use capas que el formato no tiene necesita ampliar los motores (o se
  exporta solo a los destinos que puedan con él). `formatos` en el manifiesto de cada exportador
  dice qué admite.
- Las pruebas de paridad (`tests/test_exportadores.py`) se ejecutan en la integración continua.
