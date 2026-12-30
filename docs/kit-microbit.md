# Kit de micro:bit V2 (experimental)

La micro:bit V2, con su placa de expansión y los módulos del kit escolar, puede medir y crear las filas de un proyecto de **Números (sensores)**. No hace falta programar. Se pueden mezclar los módulos del kit con los sensores que ya lleva la placa.

![Ventana «Registrar con el kit de micro:bit»](img/manual/33-kit-microbit.png)

Necesitas un ordenador con Chrome o Edge, un cable USB de datos y las pilas de la placa de expansión. Si solo vas a usar los sensores de la propia placa, también sirve [Registrar con micro:bit](microbit.md).

Hay [cinco actividades preparadas](actividades/kit-microbit/README.md) para ESO y Bachillerato.

## Registrar los datos

1. Crea las clases del proyecto. El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa el icono de la placa con «+kit», **Registrar con el kit de micro:bit**, marca los módulos y los sensores, y descarga el `.zip`. Descomprímelo.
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

## Reconocer sonidos

**Micrófono, por tonos (grave o agudo)** está entre los sensores de la propia placa y no gasta pines. Cada segundo mide qué parte de lo que suena es grave y qué parte es aguda. No graba ni guarda el sonido: en la placa y en el CSV solo quedan estos números, de 0 a 100.

| Columnas | Qué dicen |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Tanto por ciento del sonido en cada zona. Los cortes están cerca de 400, 750, 1400, 2200 y 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Fuerza media, máxima y variación, en decibelios de la placa (no son los de un sonómetro) |
| `tonos_sonando` | Tanto por ciento del segundo que suena casi tan fuerte como el máximo: poco en una palmada, mucho en un pitido largo |

Para que funcione bien:

- **Elige sonidos distintos entre sí**, como palmada, silbato, voz y silencio. Para palabras están [las palabras propias](microbit.md#vuestras-propias-palabras), que son otro tipo de proyecto.
- **Repite el sonido durante toda la grabación.** Son 10 filas, una por segundo: da una palmada o más en cada segundo.
- **Graba 30 filas o más por clase**, cerca y lejos, y con más de una persona.
- **Añade una clase «ruido de clase»** con lo que se oye normalmente: sillas, pasos y gente hablando. Sin ella, la placa confunde el ruido con alguno de los sonidos.
- **La respuesta llega entre uno y dos segundos después.** Un sonido muy corto puede quedar partido entre dos medidas.
- **El simulador de MakeCode da 0 en estas columnas.** Pruébalo en la placa.

## Llevar el modelo a la placa

La placa mide, decide y mueve las salidas del kit sola, sin ordenador ni internet. Hacen falta dos módulos experimentales, que instala la administración en *Administración > Módulos*: **Árbol para el kit de micro:bit** (`numeros_kit_microbit`) y **Kit de micro:bit V2** (`kit_microbit`).

1. En **2. Generar modelo**, entrena con **Árbol para el kit de micro:bit**. La ficha dice cuánto ocupa en la placa y avisa de los problemas de los datos. Los otros algoritmos usan decimales y no sirven para esta descarga.
2. En **4. Descargas**, descarga **Kit escolar de micro:bit** y descomprímelo.
3. Abre `conexiones.html`. Deja los sensores en los mismos pines y añade las salidas que quieras.
4. Importa el `.mkcd` en MakeCode, descárgalo a la placa y enciende las pilas.
5. Pulsa el botón **A**: la placa prueba las salidas una por una.

La pantalla enseña el número de la clase, o «?» si la seguridad es menor del 60 %. Las tres primeras clases encienden además el rojo, el amarillo y el verde del semáforo.

### Las salidas

Usan los pines que dejan libres los sensores, así que cambian de un proyecto a otro. La tabla de `conexiones.html` dice cuáles son.

| Salida | Pines | Corriente (cable rojo) | Bloque |
| --- | --- | --- | --- |
| Servo | Conectores S1 a S8 de la placa de expansión | VIN | **mover servo** a unos grados |
| Semáforo | 3 | No lleva | **semáforo**: una luz |
| Tira de 30 ledes | 1 | VIN | **tira**: encender ledes de un color |
| Zumbador pasivo | 1 | 3V3 | **pitar**, y los bloques de música de MakeCode |

- Primero se reserva sitio para el semáforo, después para el zumbador y al final para la tira. Si una no cabe, su bloque no aparece: usa menos sensores.
- **pitar** suena también en el altavoz de la placa, aunque no haya zumbador.
- Si el modelo usa el micrófono, la placa oye sus propios pitidos y el ruido del servo.

### Los bloques del modelo

En **Mi modelo** están **al empezar** y **al terminar** una clase, **se detecta**, **clase reconocida**, **votos**, **medida de** una columna, **seguridad mínima** y **cambiar de clase tras 2 medidas iguales**. Por ejemplo, para abrir una puerta: **al empezar** «cerca», **mover servo** S8 a 90 grados.

### Comprobar que responde igual que la plataforma

![Página que enseña lo que reconoce la placa](img/manual/34-kit-microbit-modelo.png)

1. Cierra la pestaña de MakeCode, abre el `lector.html` de esa descarga y conecta la placa. Verás la clase, los porcentajes y las medidas.
2. Cambia lo que miden los sensores durante un minuto y guarda el CSV. Lleva la clase que ha elegido la placa.
3. Súbelo en **3. Pruebas**: el total tiene que ser del 100 %. Ese porcentaje dice que las dos cuentas son iguales, no que el modelo acierte.

## Si algo falla

| Qué pasa | Qué hacer |
| --- | --- |
| La placa no contesta | Comprueba que has cargado el programa del proyecto y que has elegido su puerto |
| No se puede abrir el puerto, o faltan muchas líneas | Cierra la pestaña de MakeCode y las otras pestañas con el lector |
| Un módulo no cambia en la gráfica | Mira las pilas de la placa de expansión y los tres cables del módulo |
| La pantalla enseña una calavera | La memoria está llena: guarda el CSV y borra la placa |
| Faltan líneas | Pulsa **Leer otra vez** |
| El servo o la tira no hacen nada con el botón A | Su cable rojo va a VIN, y las pilas tienen que estar encendidas |
| La placa siempre responde lo mismo | Comprueba en la gráfica que las medidas cambian y que cada sensor está en su pin |

## Qué se ha probado

El registro de datos, el programa con el modelo y las salidas están validados en una micro:bit real. En ella midieron bien la humedad de tierra, la LDR, la vibración, la fuerza, los ultrasonidos y el joystick. Con el programa de prueba anterior, el Reed no dio señal y la NTC apenas cambió: no está confirmado que ahora vayan. Los demás módulos están sin probar uno por uno.

El micrófono por tonos también está validado en una micro:bit real. En el ordenador, con grabaciones de internet que el modelo no había oído, acertó de media unas 9 de cada 10 veces entre cuatro sonidos (golpes o palmadas, alarma o sirena, risas y silencio).
