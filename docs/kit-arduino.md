# Kit de Arduino UNO R4 WiFi (experimental)

La Arduino UNO R4 WiFi, con la placa de expansión y los módulos del kit escolar, puede medir y crear las filas de un proyecto de **Números (sensores)**. No hace falta programar. Las filas se guardan en la placa, así que se puede medir lejos del ordenador.

![Ventana «Registrar con el kit de Arduino»](img/manual/31-kit-arduino.png)

Necesitas un ordenador con el [IDE de Arduino](https://www.arduino.cc/en/software), Chrome o Edge y un cable USB de datos.

## Registrar los datos

1. Crea las clases del proyecto. El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa **Registrar con el kit de Arduino**, marca los sensores que tengas y descarga el `.zip`. Descomprímelo.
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
| Luz | A0 | `brillo_media` y `brillo_var`, de 0 a 1023 |
| Temperatura y humedad | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Presión | I2C | `presion_aire` (hPa) |

- **El sonido es solo el nivel de ruido.** Sirve para distinguir silencio, palmadas o un ruido continuo, no palabras.
- **Si no contesta el acelerómetro, la presión o la temperatura,** la placa lo dice y no graba. Con la luz y el sonido no puede saberlo: compruébalos en la gráfica.
- **Las filas repetidas se descartan al importar.** La temperatura, la humedad y la presión cambian despacio: úsalas junto a otros sensores.

## Si algo falla

| Qué pasa | Qué hacer |
| --- | --- |
| La placa no contesta | Comprueba que has subido el programa del proyecto y que has elegido su puerto |
| No se puede abrir el puerto | Cierra el Monitor Serie y las otras pestañas con el lector |
| Falta una biblioteca al subir el programa | Instálala desde *Herramientas > Gestionar bibliotecas*, con sus dependencias |
| Faltan líneas | Pulsa **Leer otra vez** |

## Qué se ha probado

Este programa se ha compilado para la placa y se ha ejecutado en una placa simulada. En una Arduino real se ha comprobado, con un programa anterior, que contestan la luz, el sonido, el potenciómetro, el pulsador, el acelerómetro y la pantalla, y que la memoria se conserva. La temperatura y humedad y la presión están por probar.
