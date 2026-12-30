# ADR 0003: Especificación única del preprocesado y pruebas de paridad

- Estado: aceptada (en uso desde la 1.0)
- Fecha: 2026-12-20

## Contexto
El mismo modelo se ejecuta en Python (servidor), C++ (placas), JavaScript (TurboWarp) y Java (App Inventor). Si el preprocesado difiere, el modelo falla fuera del servidor sin avisar.

## Decisión
- Cada tipo de dato tiene una especificación escrita y una implementación de referencia en Python.
- Las constantes (ventana de Hann, banco de filtros mel) las genera Python y se incrustan en el código exportado.
- Cada exportador tiene una prueba automática que compara su salida con la referencia.

## Resultados de la fase 0
| Prueba | Diferencia máxima |
| --- | --- |
| log-mel C++ float32 frente a Python | 2,0e-3 (escala logarítmica) |
| log-mel JavaScript frente a Python | 2,2e-4 |
| Texto C++ frente a sklearn | 5,1e-7 (probabilidad) |
| Texto JavaScript frente a sklearn | 2,7e-8 |
| Texto Java frente a sklearn | 2,7e-8 |
| Imagen TensorFlow.js frente a Keras | 5,9e-7, misma clase en 21 de 21 |
