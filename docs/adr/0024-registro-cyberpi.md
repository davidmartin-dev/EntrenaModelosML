# ADR 0024: registro de datos con CyberPi

- Estado: aceptada (2026-12-27), validada por David en su placa el 2026-12-27. David pidió que sirva para cualquier combinación de kits y sensores, y, tras las pruebas en su placa, que los datos salgan solo por el cable. El modo de hacerlo son decisiones propias.

## Un catálogo y una receta

- `entrenamodelosml/cyberpi` describe cada sensor: columnas, cómo se lee y cómo se resume un segundo. Añadir un módulo es añadir una entrada.
- Como con micro:bit (ADR 0019), la receta se deduce de los nombres de las columnas y no se guarda. Los nombres son distintos de los de micro:bit en el acelerómetro, porque las unidades también lo son.
- `recursos/medida.py` es la medida. El programa que reconozca con el modelo tiene que usar la misma.
- Cada señal tiene varias formas de leerse, porque los nombres cambian entre versiones del firmware. En la 44.01.016, `mq2.get` falla y `humiture` necesita uno de los nombres antiguos.

## El programa

- Se entrega como proyecto de mBlock (`.mblock`) con el Python dentro. Se abre en cualquier navegador. Una extensión de bloques sin publicar hay que cargarla en cada proyecto.
- Un sensor sin conectar devuelve 0, no un error. No se puede avisar de que falta: el programa enseña los valores antes de grabar.
- No escribe archivos en la placa ni enciende la wifi: la placa de David se reiniciaba en los dos casos. La causa probable, sin confirmar, es que los programas de `@event.start` corren con la pila en la memoria externa.

## La salida por el cable

- Cada fila se envía al medirla, con su número y el identificador del arranque. `lector.html` detecta las que faltan y no mezcla arranques.
- El lector es un archivo que se abre en el ordenador, no una página de la plataforma: Web Serial exige HTTPS, y muchos centros usan la plataforma por HTTP. Un archivo local sí está permitido en Chrome y Edge.
- Abrir el puerto puede reiniciar la placa. Por eso hay que conectar antes de grabar, y no se puede grabar sin cable.
