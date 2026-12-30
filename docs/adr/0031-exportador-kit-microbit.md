# ADR 0031: el modelo y las salidas en el kit de micro:bit V2

- Estado: propuesta (2026-12-30), pendiente de probarse en una placa. Fase 5 del plan de los kits aprobado por David.

## Dos módulos nuevos y las cuentas de siempre

- `numeros_kit_microbit` parte de `numeros_microbit`; `kit_microbit`, de `microbit_makecode`. Los dos ya validados no cambian. El destino es `kit_microbit`.
- El programa mide con el `medida.ts` y el `kit.ts` del registro (ADR 0030) y decide con votos enteros (ADR 0020). La receta y los pines salen de las columnas.
- Solo sirve para `numeros_kit_microbit`: los otros algoritmos usan decimales.

## Las salidas usan los pines que sobran

- Se reparten en `kits/microbit.py` (`salidas`): semáforo, zumbador y tira, en ese orden. Sin sensores del kit salen los pines de su manual (14, 15, 16 y 0), salvo la tira, que allí comparte el 16. La que no cabe se quita del programa, para que no haya un bloque que no pueda funcionar.
- **Audio:** la V2 saca el sonido por el altavoz y además por un pin, que de fábrica es P0. Si ahí hay un sensor, se cambia de pin (`setAudioPin`) o se apaga (`setAudioPinEnabled`).
- **Servo:** va en S1 a S8, que mueve un circuito PCA9685 de la placa de expansión. Son cinco órdenes por I2C escritas aquí, con los mismos pulsos que la extensión de DFRobot (0,6 a 2,4 ms). Así el proyecto no depende de una extensión externa.
- **Tira:** `light.sendWS2812Buffer`, que ya trae MakeCode. Los colores llevan el brillo bajo: 30 ledes al máximo gastarían unos 1,8 A.
- El botón A prueba todas las salidas. Separa un fallo de cables de un fallo del modelo.

## Los bloques y el lector

- Los bloques de `microbit_makecode` siguen igual. Se añade **medida de** y se quita **escribir por USB**, porque el programa habla siempre con `lector.html` (ADR 0029).

## Lo que se ha comprobado

- `tests/test_kit_microbit_modelo.py`: mismas respuestas que el servidor en la placa simulada, también en los límites y en los empates.
- A mano: compila con el editor oficial para la V2, funciona en su simulador unido al lector y el CSV da 28 de 28 en *Pruebas*. El simulador ignora el I2C: el servo solo se ha comprobado por las órdenes que recibe.
