# ADR 0028: registro de datos con el kit de Arduino UNO R4 WiFi

- Estado: propuesta (2026-12-30), pendiente de probarse en una placa. David pidió módulos propios para los kits escolares, con los datos en la memoria de la placa o por el cable. El modo de hacerlo son decisiones propias, a partir de las medidas de la fase 1 en su placa.

## Un puerto fijo para cada módulo

- Los sensores se eligen, pero su puerto no. Caben todos a la vez, y así la hoja de conexiones y el programa no pueden contradecirse.
- La receta se deduce de los nombres de las columnas, como en las ADR 0019 y 0024. Son distintos de los de las otras placas.
- `recursos/arduino/medida.h` es la medida. El programa que reconozca con el modelo tiene que usar la misma.
- Las medidas se redondean a uno o dos decimales **en la placa**, antes de guardarlas y de enviarlas: el modelo aprende los mismos números con los que después decidirá.

## El sonido es el nivel de ruido

- El micrófono del kit da la onda, pero solo media, y se satura con tonos y voces. Se mide cuánto sube y baja en cada ventana de 20 ms. Los tonos quedan para la fase de sonido.
- El zumbador y el led no se usan mientras se mide.

## Las filas viven en la placa

- La R4 conserva 8 KB sin corriente. Las filas se añaden sin borrar, una vez cada una, con una suma de comprobación. Un corte a mitad de una fila solo pierde esa.
- `EEPROM.write` no sirve: reescribe un bloque de 1 KB por cada byte. Se usa `DataFlashBlockDevice`.
- La portada lleva la huella de los sensores y las clases. Las filas de otro programa no se mezclan ni se borran hasta que se graba.
- Cada borrado cambia el identificador. El lector no repite filas al conectar otra vez y pide de nuevo las líneas perdidas.

## Un lector para todos los kits

- `recursos/lector.html` recibe de la placa las clases, las columnas y el estado, y le manda órdenes. Sirve igual para la micro:bit cuando su programa hable el mismo idioma. El de CyberPi se queda como está: ya está validado.
- Solo deja borrar la placa cuando el CSV está guardado.
- Es un archivo que se abre en el ordenador, por lo mismo que en la ADR 0024.
