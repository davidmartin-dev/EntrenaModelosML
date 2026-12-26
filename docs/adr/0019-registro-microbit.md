# ADR 0019: registro de datos con micro:bit V2

- Estado: propuesta (2026-12-25), pendiente de que David la valide. David pidió registrar datos con una
  placa («Data logging») o con una pareja por radio, y todos los sensores. El modo de hacerlo son
  decisiones propias.

## Una receta compartida

- Los sensores elegidos forman una «receta» (`entrenamodelosml/microbit`): decide las columnas y el código que
  las calcula. El programa que registra y el que reconozca después usan el mismo `medida.ts`, para que
  la placa mida igual al aprender y al usar el modelo.
- La receta no se guarda en el proyecto: se deduce de los nombres de las columnas (`sensores_de`). Así
  no hay migración y se conserva al exportar e importar el proyecto.
- Una fila resume un segundo en enteros. Los umbrales de los árboles se comparan sin decimales, y 9 enteros
  de 16 bits caben en un mensaje de radio. Todos los sensores juntos ocupan 3 mensajes.

## Los programas

- Se descargan como proyecto de MakeCode (`.mkcd`), no como `.hex`: el servidor no compila (ADR 0009) y el
  alumnado ve y puede cambiar el programa. El `.mkcd` necesita `cloudId` para que la web lo importe.
- El estado se crea al primer uso y `main.ts` va el último. Con variables globales iniciadas, el programa
  podía empezar antes de que existieran y fallaba en la web de MakeCode.
- Con una placa, los botones A y B controlan la grabación, así que no se ofrecen como sensores.
- No se guarda la hora: sería una columna que el modelo podría aprender por error.
- Las clases van escritas en ASCII, porque la pantalla y el registro no admiten otros signos. Al importar
  se busca la clase por su nombre y, si no, por esa etiqueta.

## El CSV

- Una columna «clase» reparte las filas al importar, al pegarlas o al subirlas dentro de una clase. Si el
  proyecto ya tiene una columna de números con ese nombre, no se trata como clase.
- Se admiten cabeceras repetidas y líneas cortadas, porque la consola USB puede empezar a mitad.
- Las filas repetidas se siguen descartando. Gracias a eso, importar dos veces el registro de una placa no
  duplica nada.
