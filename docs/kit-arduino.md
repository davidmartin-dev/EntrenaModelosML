# Kit de Arduino UNO R4 WiFi (experimental)

La Arduino UNO R4 WiFi, con la placa de expansión y los módulos del kit escolar, puede medir y crear las filas de un proyecto de **Números (sensores)**. No hace falta programar. Las filas se guardan en la placa, así que se puede medir lejos del ordenador.

![Ventana «Registrar con el kit de Arduino»](img/guia/es/24-kit-arduino.webp)

Necesitas un ordenador con el [IDE de Arduino](https://www.arduino.cc/en/software), Chrome o Edge y un cable USB de datos.

Hay [cuatro actividades preparadas](actividades/kit-arduino/README.md) para ESO y Bachillerato.

## Registrar los datos

1. Crea las clases del proyecto. El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa el icono de la placa con «+kit», **Registrar con el kit de Arduino**, marca los sensores que tengas y descarga el `.zip`. Descomprímelo.
3. Abre `conexiones.html` y conecta cada módulo en su puerto, con la placa sin corriente. Se puede imprimir.
4. Instala las bibliotecas de la lista, abre `datos_kit_arduino.ino` y súbelo a la placa. Cierra el Monitor Serie.
5. Abre `lector.html` con doble clic y pulsa **Conectar**. Toca o tapa cada sensor y mira si cambia en la gráfica.
6. Elige la clase y graba. Cada grabación son 10 filas, una por segundo. Se puede hacer desde la página o en la placa:

   | Módulo | Qué hace |
   | --- | --- |
   | **Potenciómetro** (A1) | Elige la clase |
   | **Pulsador** (D2) | Graba 10 filas. Si lo pulsas otra vez, para |
   | **Pantalla OLED** (I2C) | Enseña la clase, las filas guardadas y las medidas |
   | **Led** (D3) y **zumbador** (D5) | Avisan al empezar y al terminar |

7. Pulsa **Guardar CSV**. En el proyecto, pulsa **Importar** y elige ese archivo. Cada fila va a su clase.

Los módulos de la tabla son opcionales. Si no tienes el potenciómetro o el pulsador, **desmárcalos** al descargar: un pulsador sin conectar puede dar pulsaciones falsas. La matriz de la propia placa enseña el número de la clase, y un aspa si falta un sensor.

![Lector de datos de la placa](img/guia/es/25-lector-placa.webp)

## Medir lejos del ordenador

Alimenta la placa con una batería USB y graba con el potenciómetro y el pulsador. Al volver, conecta el cable y abre `lector.html`: las filas aparecen solas. Después de guardar el CSV, pulsa **Borrar la placa** para hacer sitio.

- Las filas siguen en la placa aunque se apague o se quite el cable.
- Con el acelerómetro caben 272. Con los cinco sensores, 177. La ventana de descarga dice cuántas caben con los que elijas.
- Si subes un programa con otros sensores u otras clases, las filas anteriores se borran al empezar a grabar. Guárdalas antes.

## Qué mide cada sensor

Cada fila resume un segundo, con 50 lecturas.

| Sensor | Puerto | Columnas |
| --- | --- | --- |
| Acelerómetro | I2C | Por cada eje: media, variación, mínimo y máximo (`eje_x_media`, `eje_x_var`...), en m/s². Y la fuerza total: `eje_total_media` y `eje_total_var` |
| Sonido | A2 | `ruido_media`, `ruido_var` y `ruido_max`, de 0 a 1023: cuánto sube y baja la señal cada 20 milésimas de segundo |
| Sonido por tonos | A2 | Diez columnas `bandas_`, explicadas [más abajo](#reconocer-sonidos) |
| Luz | A0 | `brillo_media` y `brillo_var`, de 0 a 1023 |
| Temperatura y humedad | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Presión | I2C | `presion_aire` (hPa) |

- **El sonido (ruido) es solo el nivel.** Dice si hay silencio o jaleo. Para saber qué suena, usa el sonido por tonos.
- **Si no contesta el acelerómetro, la presión o la temperatura,** la placa lo dice y no graba. Con la luz y el sonido no puede saberlo: compruébalos en la gráfica.
- **Las filas repetidas se descartan al importar.** La temperatura, la humedad y la presión cambian despacio: úsalas junto a otros sensores.

## Reconocer sonidos

**Sonido por tonos (grave o agudo)** usa el mismo módulo de sonido, en A2. Cada segundo mide qué parte de lo que suena es grave y qué parte es aguda. No graba ni guarda el sonido: en la placa y en el CSV solo quedan estos números.

| Columnas | Qué dicen |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Tanto por ciento del sonido en cada zona. Suman 100. Los cortes están cerca de 400, 750, 1400, 2300 y 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Fuerza media, máxima y variación, en decibelios de la placa (no son los de un sonómetro) |
| `bandas_sonando` | Tanto por ciento del segundo que suena casi tan fuerte como el máximo: poco en una palmada, mucho en un pitido largo |

Para que funcione bien:

- **Elige sonidos distintos entre sí**, como palmada, silbato, voz y silencio. Dos palabras no se distinguen.
- **Repite el sonido durante toda la grabación.** Son 10 filas, una por segundo: da una palmada o más en cada segundo.
- **Graba 30 filas o más por clase**, cerca y lejos, y con más de una persona.
- **Añade una clase «ruido de clase»** con lo que se oye normalmente: sillas, pasos y gente hablando. Sin ella, la placa confunde el ruido con alguno de los sonidos.
- **La respuesta llega entre uno y dos segundos después.** Un sonido muy corto puede quedar partido entre dos medidas.

Con este sensor el programa del modelo no pita al cambiar de clase, porque se oiría a sí mismo. Usa el led.

## Llevar el modelo a la placa

La placa mide y responde sola, sin ordenador ni internet. Hacen falta dos módulos experimentales, que instala la administración en *Administración > Módulos*: **Árbol para el kit de Arduino** (`numeros_kit_arduino`) y **Kit de Arduino UNO R4 WiFi** (`kit_arduino`).

1. En **2. Generar modelo**, entrena con **Árbol para el kit de Arduino**. La ficha dice cuánto ocupa en la placa y avisa de los problemas de los datos. También sirven los otros algoritmos de números.
2. En **4. Descargas**, descarga **Kit de Arduino UNO R4 WiFi** y descomprímelo.
3. Con los mismos módulos conectados, sube a la placa el programa `kit_….ino`. Usa las mismas bibliotecas que para registrar.

Cada segundo, la matriz enseña el número de la clase, o un signo de interrogación si la seguridad es menor del 60 %. La pantalla enseña el nombre y los porcentajes. Cuando la clase cambia, el led se enciende y el zumbador pita.

### Cambiar lo que hace

Al principio del programa está **tu parte**:

| Qué | Para qué |
| --- | --- |
| `SEGURIDAD` | Porcentaje por debajo del cual la respuesta es «no lo sé» |
| `alEmpezar(clase)` | Se ejecuta una vez cuando cambia la clase. Cada clase tiene su sitio: `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | Se ejecuta cada segundo. `valorDe("brillo_media")` da lo que ha medido un sensor |

### Comprobar que responde igual que la plataforma

![Página que enseña lo que reconoce la placa](img/guia/es/65-placa-reconoce.webp)

1. Abre el `lector.html` de esa descarga y conecta la placa. Verás la clase, los porcentajes y las medidas.
2. Mueve la placa o cambia lo que mide durante un minuto y guarda el CSV. Lleva la clase que ha elegido la placa.
3. Súbelo en **3. Pruebas**: el total tiene que ser del 100 %. Ese porcentaje dice que las dos cuentas son iguales, no que el modelo acierte.

## Si algo falla

| Qué pasa | Qué hacer |
| --- | --- |
| La placa no contesta | Comprueba que has subido el programa del proyecto y que has elegido su puerto |
| No se puede abrir el puerto | Cierra el Monitor Serie y las otras pestañas con el lector |
| Falta una biblioteca al subir el programa | Instálala desde *Herramientas > Gestionar bibliotecas*, con sus dependencias |
| La matriz enseña un aspa | No contesta un sensor. La pantalla y el lector dicen cuál |
| La placa siempre responde lo mismo | Comprueba en la gráfica que las medidas cambian y que cada módulo está en su puerto |
| Faltan líneas | Pulsa **Leer otra vez** |

## Qué se ha probado

El registro de datos y el programa con el modelo están validados en una Arduino real. En una placa simulada, el modelo da las mismas respuestas que la plataforma con los cinco algoritmos. En la placa contestan la luz, el sonido, el potenciómetro, el pulsador, el acelerómetro y la pantalla, y que la memoria se conserva. La temperatura y humedad y la presión están por probar.

El sonido por tonos está validado en una Arduino real, y en la simulada reconoce lo mismo que la plataforma. En el ordenador, con grabaciones de internet que el modelo no había oído y el micrófono imitado, acertó de media unas 9 de cada 10 veces entre cuatro sonidos (golpes o palmadas, alarma o sirena, risas y silencio).
