# ADR 0013: destino MicroPython en Python puro, con emlearn como opción

- Estado: aceptada (decisión propia, 2.0 fase 4, 2026-12-23)

## Contexto

El plan de la 2.0 pide llevar los modelos a placas con MicroPython (ESP32 y Raspberry Pi Pico), que
el alumnado programa con Thonny. MicroPython no tiene numpy; sus números con decimales son de 32 bits
en estas placas y la RAM libre va de unos 110 KB (ESP32 sin PSRAM) a unos 190 KB (Pico).
[emlearn-micropython](https://github.com/emlearn/emlearn-micropython) ofrece módulos en C
(`emlearn_trees`, etc.) que se instalan como `.mpy` nativos, uno por placa y versión de MicroPython.

## Decisión

- Exportador nuevo `micropython` (destino «MicroPython»): un módulo `<nombre>.py` en Python puro, sin
  dependencias, con la misma API que la librería de Python (`predecir`, `probabilidades`, `CLASES`).
  Admite lo que se puede calcular sin numpy en poco tiempo: números (árbol, bosque, k vecinos, red de
  densas) y texto con bolsa de palabras y cabeza lineal.
- Pesos en base64 dentro del `.py` y cargados en `array('f')` / `array('h')`: un solo archivo, float32
  como en la placa y mucha menos RAM que listas de Python.
- Árboles como `if/else` hasta 100 preguntas (se pueden leer, como en el C++ a medida de la fase 3);
  con más, tablas. Medido en el MicroPython de Unix: compilar un `.py` con un `if` por pregunta gasta
  unos 0,4 KB de RAM por pregunta, y un bosque de 50 árboles no se podría importar en un ESP32.
- emlearn-micropython es una **opción** («Motor: emlearn», experimental), solo para árboles y bosques
  de números, y no una dependencia: el `.csv` se escribe sin instalar emlearn en el servidor. emlearn
  vota la clase de cada árbol con rasgos enteros de 16 bits, así que sus porcentajes no son los de la
  plataforma; por eso el motor por defecto es Python puro.

## Consecuencias

- La paridad se prueba con un MicroPython de Unix compilado con floats de 32 bits
  (`EMML_MICROPYTHON`) y emlearn con su `.mpy` para x64 (`EMML_EMLEARN_MPY`); sin ellos, las pruebas
  usan CPython y un lector del `.csv` en Python.
- Falta medir en placas reales (tiempo y RAM). Las imágenes y el sonido quedan fuera (sin numpy,
  una MobileNet no es razonable); para ellos siguen los sketches de Arduino.
- El `.mpy` de emlearn depende de la versión de MicroPython de la placa: el LEEME remite a sus
  instrucciones en vez de incluirlo.
