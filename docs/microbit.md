# Registrar datos con micro:bit V2 (experimental)

Una micro:bit V2 puede medir con sus sensores y crear las filas de un proyecto de **Números (sensores)**. La plataforma prepara el programa de la placa y tú lo cargas con [MakeCode](https://makecode.microbit.org). No hace falta programar.

![Ventana «Registrar con micro:bit»](img/manual/28-microbit.png)

## Con una placa

1. Crea las clases del proyecto (por ejemplo, *Quieto*, *Andando* y *Saltando*). El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa **Registrar con micro:bit**, elige los sensores y pulsa **Descargar programa**.
3. En makecode.microbit.org, pulsa **Importar**, **Importar archivo** y elige el archivo `.mkcd`. Después carga el programa en la placa con **Descargar**.
4. En la placa:

   | Botón | Qué hace |
   | --- | --- |
   | **B** | Cambia de clase. La pantalla muestra su número |
   | **A** | Graba 10 filas, una por segundo. Si ya está grabando, para |
   | **A+B**, dos veces seguidas | Borra todo lo guardado. La primera vez muestra «?» |

   El LED de la esquina parpadea con cada fila. La marca de visto indica que ha terminado, y la calavera, que la memoria está llena.
5. Desconecta la placa y vuelve a conectarla. En la unidad **MICROBIT**, abre **MY_DATA.HTM** y descarga el CSV.
6. En el proyecto, pulsa **Importar** y elige el CSV. Cada fila va a su clase.

**Descarga el CSV antes de cargar otro programa:** al cargar un programa se borran los datos guardados.

## Con dos placas

Una placa mide y la otra, conectada al ordenador, guarda. La que mide puede ir en la ropa o en un objeto, y sus botones quedan libres para usarlos como sensores.

1. Elige **Dos placas** y un grupo de radio distinto para cada pareja de la clase.
2. Descarga los dos programas y carga cada uno en su placa.
3. Graba con los botones de la placa que guarda. Una equis en su pantalla indica que no llega nada de la otra.
4. Descarga el CSV de la placa que guarda, como en el caso anterior. Las filas también salen por USB: en MakeCode, **Mostrar datos del dispositivo** y el botón de guardar el texto en bruto. Ese archivo `.txt` también se puede importar.

## Qué mide cada sensor

Cada fila resume un segundo con 50 lecturas, en números enteros.

| Sensor | Columnas |
| --- | --- |
| Acelerómetro | Por cada eje: media, variación, mínimo y máximo (`media_x`, `var_x`, `min_x`, `max_x`...). Y la fuerza total: `fuerza_media` y `fuerza_var`. En milésimas de g: la placa quieta marca unos 1000 de fuerza |
| Micrófono | `sonido_media` y `sonido_max` (volumen, de 0 a 255) y `golpes` (veces que el volumen sube de golpe). No reconoce palabras |
| Luz | `luz` (de 0 a 255), medida con la pantalla. Solo nota la luz fuerte: con la luz normal de una habitación puede marcar 0 |
| Temperatura | `temperatura` del procesador, en °C. Suele ser algo mayor que la del aire |
| Brújula | `campo_x`, `campo_y` y `campo_z` (campo magnético, en µT). La placa puede pedir que la calibres: inclínala hasta llenar la pantalla |
| Botones | `boton_a` y `boton_b`: 1 si se han pulsado durante ese segundo |
| Logo | `logo`: 1 si se ha tocado durante ese segundo |

## Entrenar un modelo para la placa

El algoritmo **Árbol para micro:bit V2** es un módulo experimental aparte: el administrador lo instala con su `.zip` en *Administración > Módulos*. Después aparece en **2. Generar modelo** de los proyectos de números.

- **Un árbol** se dibuja en la ficha y se puede leer. **Un bosque pequeño** junta 10 árboles que votan y suele acertar más con gestos.
- El modelo usa números enteros, como la placa, para que las dos respondan lo mismo.

Antes de aprender comprueba las filas, y en la ficha del modelo deja escrito el resultado, en **Comprobaciones**:

| Qué mira | Avisa | No sigue |
| --- | --- | --- |
| Tamaño | Más de 45 KB | Más de 100 KB (el programa vacío deja libres unos 173 KB) |
| Filas por clase | Menos de 20, o una clase con más del triple que otra | Menos de 5 |
| Columnas | Más de 18, o alguna que nunca cambia | Si no son las de una micro:bit |
| Valores | | Con decimales o imposibles para el sensor |
| Sitio | Si el modelo se apoya en la luz, la temperatura o la brújula y hay otros sensores | |

El tamaño es una estimación, ajustada con el compilador oficial. El programa con el modelo para MakeCode llegará con el exportador. Mientras tanto, el modelo se puede usar en **Pruebas** y descargar para TurboWarp, App Inventor, Python y HTML.

## Consejos

- Elige solo los sensores que hagan falta. Con menos columnas caben más filas y el modelo es más fácil de entender.
- Usa siempre los mismos sensores en un proyecto: todas las filas deben tener las mismas columnas.
- La plataforma descarta las filas repetidas. Con sensores que cambian poco, como la temperatura sola, quedarán pocas.
- Graba cada clase varias veces, con personas distintas y la placa colocada igual.
- No sirve la micro:bit V1: no tiene registro de datos, micrófono ni logo táctil.

## Un CSV propio con columna «clase»

**Importar** acepta cualquier CSV con cabecera y una columna llamada `clase` (o `class`, `classe`, `Klasse`, `klasea`, `etiqueta` o `label`) en la posición que sea. Las clases que no existan se crean.
