# Kit de micro:bit V2 (experimental)

La micro:bit V2, con su placa de expansión y los módulos del kit escolar, puede medir y crear las filas de un proyecto de **Números (sensores)**. No hace falta programar. Se pueden mezclar los módulos del kit con los sensores que ya lleva la placa.

![Ventana «Registrar con el kit de micro:bit»](img/manual/33-kit-microbit.png)

Necesitas un ordenador con Chrome o Edge, un cable USB de datos y las pilas de la placa de expansión. Si solo vas a usar los sensores de la propia placa, también sirve [Registrar con micro:bit](microbit.md).

## Registrar los datos

1. Crea las clases del proyecto. El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa **Registrar con el kit de micro:bit**, marca los módulos y los sensores, y descarga el `.zip`. Descomprímelo.
3. Abre `conexiones.html` y conecta cada módulo como dice la tabla, con la placa de expansión apagada y sin el cable USB. Se puede imprimir.
4. Enciende la placa de expansión con sus pilas.
5. En [makecode.microbit.org](https://makecode.microbit.org), pulsa **Importar > Importar archivo**, elige el `.mkcd` y descárgalo a la placa. Después **cierra esa pestaña**: si sigue abierta, se queda con los datos del cable.
6. Abre `lector.html` con doble clic y pulsa **Conectar**. Usa cada sensor y mira si cambia en la gráfica.
7. Elige la clase y graba. Cada grabación son 10 filas, una por segundo. Se puede hacer desde la página o con los botones:

   | Botón | Qué hace |
   | --- | --- |
   | **B** | Cambia de clase. La pantalla enseña su número |
   | **A** | Graba 10 filas. Si lo pulsas otra vez, para |
   | **A+B**, dos veces seguidas | Borra lo guardado en la placa |

8. Pulsa **Guardar CSV**. En el proyecto, pulsa **Importar** y elige ese archivo. Cada fila va a su clase.

## Medir lejos del ordenador

Con las pilas basta. Las filas se guardan en la placa y siguen ahí aunque se apague. Al volver, conecta el cable y abre `lector.html`: aparecen solas. También están en el archivo `MY_DATA.HTM` de la unidad MICROBIT.

- La ventana de descarga dice cuántas filas caben, más o menos: unas 1.900 con nueve columnas.
- **Cargar otro programa en la placa borra las filas.** Guárdalas antes.

## Dónde va cada módulo

Con la pantalla encendida, la micro:bit deja libres tres pines analógicos (P0, P1 y P2) y cinco digitales (P16, P15, P14, P13 y P8). El programa los reparte por orden. Si no caben todos, la ventana lo dice.

- La señal va al pin de la tabla, **VCC a 3V3** y **GND a GND**. No uses 5 V: puede estropear la micro:bit.
- **Pon las pilas** también cuando la placa esté conectada por USB. En las pruebas, los módulos solo medían bien con ellas.
- Usa la misma alimentación al grabar y al reconocer.

## Qué mide cada módulo

Cada fila resume un segundo, con 50 lecturas (10 en los ultrasonidos).

| Módulo | Pines | Columnas |
| --- | --- | --- |
| Joystick (sin su botón) | 2 analógicos | Por cada eje: media, variación, mínimo y máximo (`joystick_x_media`...) |
| Humedad de tierra, luz LDR, temperatura NTC, luz ambiente, ultravioleta, nivel de agua, vapor, potenciómetro | 1 analógico | `_media` y `_var`, de 0 a 1023 (`tierra_media`, `ldr_var`...) |
| Vibración y fuerza | 1 analógico | `_media`, `_var` y `_max`, de 0 a 1023 (`vibracion_max`, `apriete_media`...) |
| Ultrasonidos | 2 digitales | `eco_media`, `eco_min` y `eco_max`, en centímetros, y `eco_cambio`: negativo si algo se acerca. Sin eco, 400 |
| Reed, barrera, táctil, Hall, siguelíneas, obstáculo, presencia, final de carrera | 1 digital | `_si`: tanto por ciento del segundo con señal. `_cambios`: cuántas veces ha cambiado |

Los sensores de la placa dan las mismas columnas que en [Registrar con micro:bit](microbit.md).

- **La placa no sabe si un módulo está conectado.** Un pin suelto da números que bailan. Compruébalos en la gráfica antes de grabar.
- **En algunos módulos de sí o no la señal va al revés** (100 cuando no pasa nada). Al modelo le da igual.
- **Un módulo de sí o no, solo, no necesita un modelo:** basta un «si... entonces». Úsalo junto a otros sensores.
- **Faltan a propósito** la temperatura LM35 y el gas MQ-2, que piden más de 3,3 V, la llama, por seguridad, y el micrófono del kit, porque el de la placa es mejor.

## Si algo falla

| Qué pasa | Qué hacer |
| --- | --- |
| La placa no contesta | Comprueba que has cargado el programa del proyecto y que has elegido su puerto |
| No se puede abrir el puerto, o faltan muchas líneas | Cierra la pestaña de MakeCode y las otras pestañas con el lector |
| Un módulo no cambia en la gráfica | Mira las pilas de la placa de expansión y los tres cables del módulo |
| La pantalla enseña una calavera | La memoria está llena: guarda el CSV y borra la placa |
| Faltan líneas | Pulsa **Leer otra vez** |

## Qué se ha probado

El programa funciona en el simulador de MakeCode junto con el lector. En una micro:bit real está por probar. Antes, con un programa de prueba, midieron bien en una placa la humedad de tierra, la LDR, la vibración, la fuerza, los ultrasonidos y el joystick. El Reed no dio señal y la NTC apenas cambió: este programa lee el Reed de otra forma, y hay que comprobar los dos. Los demás módulos están sin probar.
