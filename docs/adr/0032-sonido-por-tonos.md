# ADR 0032: sonido por tonos en los kits, como un sensor más

- Estado: propuesta (2026-12-30), pendiente de probarse en las dos placas. Fase 6 del plan de los kits aprobado por David.

## Un sensor y no un módulo de audio

El plan hablaba de un módulo nuevo, `audio_kits`, que entrenara con grabaciones. En su lugar, el programa de registro gana un sensor, `bandas` (Arduino) o `tonos` (micro:bit), que resume cada segundo en diez números.

- **Aprende con el mismo micrófono con el que reconoce.** El del kit de Arduino solo da media onda y se satura: un modelo entrenado con el micrófono del ordenador oiría otra cosa.
- **No se graban voces.** El sonido se descarta en la placa.
- **Se aprovecha lo validado:** registro, lector, árboles enteros, exportadores y la comprobación del 100 % en *Pruebas*. Se puede mezclar con otros sensores. No hace falta TensorFlow.
- **Lo que se pierde:** no distingue palabras. En la micro:bit ya están `audio_palabras` y `microbit_palabras`; en Arduino no se ofrecen, por el micrófono.

## Las cuentas

- `kits/recursos/comun/tonos.h` es el mismo archivo en las dos placas: ventana de Hann, FFT, seis bandas, fuerza en decibelios y parte del segundo que suena.
- Arduino: 8000 Hz y tramas de 64, una o dos cada 20 ms. micro:bit: 11111 Hz y tramas de 128 seguidas, desde `rawSplitter` (ADR 0022).
- Las bandas llevan nombres distintos en cada placa porque la receta sale de los nombres, y las medidas de un micrófono no valen para el otro.
- Con C++, el proyecto de MakeCode deja fuera la V1 (`disablesVariants`). MakeCode incluye los `.h` por su cuenta: `tonos.h` está vacío si no se define `TONOS_N`.
- El programa de Arduino con el modelo no pita si usa este sensor: se oiría y podría cambiar de clase por su propio pitido.

## Lo que se ha comprobado

- Con ESC-50 (grabaciones de internet, partidas de forma que ninguna está a la vez en el entrenamiento y en la prueba) y los dos micrófonos imitados en el ordenador, un bosque de 20 árboles acierta de media entre el 87 y el 92 % con cuatro clases y entre el 83 y el 87 % con cinco. Solo con el nivel de ruido, entre el 66 y el 78 %. Ocho bandas no mejoran a seis.
- `tests/test_kits_sonido.py`: las cuentas coinciden con NumPy, y en la Arduino simulada el camino completo (registrar, entrenar y reconocer) da lo mismo que el servidor.
- A mano: compila para la UNO R4 (núcleo 1.6.0) y para la micro:bit V2 con el compilador oficial.
- Se dará por bueno con 20 repeticiones por sonido y diez minutos de ruido normal de clase en cada placa.
