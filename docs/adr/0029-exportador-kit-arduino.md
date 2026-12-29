# ADR 0029: el modelo en el kit de Arduino UNO R4 WiFi

- Estado: propuesta (2026-12-30), pendiente de probarse en una placa. David pidió módulos propios para el kit, a partir de los ya validados. El modo de hacerlo son decisiones propias.

## Dos módulos nuevos y las cuentas de siempre

- `numeros_kit_arduino` parte de `numeros_microbit`; `kit_arduino`, del exportador `arduino`, que no cambia: usa su generador (`modelo.h`) y su motor (`emml.h`). El destino es `kit_arduino`.
- El programa mide con `kits/recursos/arduino/medida.h`, igual que al grabar. La receta se deduce de las columnas: si no son las del kit, la descarga da un error.
- Vale para los cinco algoritmos de números.

## Las mismas respuestas

- La placa redondea a uno o dos decimales antes de decidir. El árbol aprende con esos números en enteros y cada límite queda a medio camino entre dos valores posibles: ningún redondeo puede cambiar de lado una medida.
- Cada hoja reparte 128 votos. 1/128 es exacto en coma flotante, así que los empates de un bosque también se resuelven igual. Con los 100 votos de la micro:bit no pasaría, porque aquí se suman decimales.

## Lo que ocupa

- Se compilaron siete modelos con el núcleo 1.6.0. El programa con todos los sensores ocupa 86 KB de 245. Cada árbol, 28 bytes; cada pregunta, 22,5; cada número de una hoja distinta, 4. El error es menor de 200 bytes. Avisa con más de 60 KB y para con más de 120 KB.

## El programa

- En el `.ino` solo está lo que puede cambiar el alumnado. El resto va en `reconocer.h`.
- El zumbador pita entre dos medidas, porque el micrófono lo oiría.
- «No lo sé» con menos del 60 %, como en las otras placas.

## El mismo lector

- El programa habla el mismo idioma que el de registro y añade `EMML|P|` (probabilidades) y `modelo=1` en el estado. `lector.html` enseña entonces la clase y los porcentajes, y oculta grabar y borrar.
- Cada medida es un bloque con su cabecera y la clase elegida por la placa. El CSV sirve en *Pruebas* para comprobar que las dos cuentas coinciden (como en la ADR 0025).
