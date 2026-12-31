# Registrar datos con micro:bit V2 (experimental)

Una micro:bit V2 puede medir con sus sensores y crear las filas de un proyecto de **Números (sensores)**. La plataforma prepara el programa de la placa y tú lo cargas con [MakeCode](https://makecode.microbit.org). No hace falta programar.

![Ventana «Registrar con micro:bit»](img/guia/es/21-microbit-una-placa.webp)

## Con una placa

1. Crea las clases del proyecto (por ejemplo, *Quieto*, *Andando* y *Saltando*). El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa el icono de la placa, **Registrar con micro:bit**, elige los sensores y pulsa **Descargar programa**.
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

![Registrar con dos micro:bit por radio](img/guia/es/22-microbit-dos-placas.webp)

## Qué mide cada sensor

Cada fila resume un segundo con 50 lecturas, en números enteros.

| Sensor | Columnas |
| --- | --- |
| Acelerómetro | Por cada eje: media, variación, mínimo y máximo (`media_x`, `var_x`, `min_x`, `max_x`...). Y la fuerza total: `fuerza_media` y `fuerza_var`. En milésimas de g: la placa quieta marca unos 1000 de fuerza |
| Micrófono | `sonido_media` y `sonido_max` (volumen, de 0 a 255) y `golpes` (veces que el volumen sube de golpe). No reconoce palabras: para eso está la [palabra de activación](#la-palabra-de-activación) |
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

El tamaño es una estimación, ajustada con el compilador oficial. El modelo se puede usar en **Pruebas** y descargar también para TurboWarp, App Inventor, Python y HTML.

## Llevar el modelo a la placa

El exportador **micro:bit V2 (MakeCode)** es otro módulo experimental: el administrador lo instala con su `.zip` en *Administración > Módulos*. Solo aparece en los modelos del algoritmo anterior.

1. En **4. Descargas**, elige el modelo y descarga **micro:bit V2 (MakeCode)**.
2. En makecode.microbit.org, pulsa **Importar**, **Importar archivo** y elige el `.mkcd`. Conecta la placa y pulsa **Descargar**.
3. Usa la placa como al grabar las filas. La pantalla muestra el número de la clase, o «?» si el modelo no está seguro.

![El proyecto abierto en MakeCode](img/microbit-makecode.png)

La placa mide un segundo, decide y vuelve a medir, sin ordenador ni internet. Los bloques están en el grupo **Mi modelo**:

| Bloque | Para qué sirve |
| --- | --- |
| **al empezar** una clase | Hacer algo cuando la placa empieza a reconocerla |
| **al terminar** una clase | Hacer algo cuando deja de reconocerla. Da la **duración** en milisegundos |
| **se detecta** una clase | Usarlo dentro de un «si» |
| **clase reconocida** y **votos** | Mostrarlos, enviarlos por radio o guardarlos |
| **seguridad mínima** | Con menos votos, la respuesta es **no lo sé**. Empieza en 60 de 100 |
| **cambiar de clase tras 2 medidas iguales** | Evitar cambios por un segundo suelto. La placa tarda más en responder |
| **escribir cada medida por USB** | Ver la clase, la seguridad y las columnas, y comparar la respuesta con la de **Pruebas** |

- «No lo sé» aparece cuando los votos están repartidos. Ante algo que nunca ha visto, el modelo puede equivocarse con mucha seguridad: graba también una clase con otras cosas.
- Si vuelves a entrenar, descarga otra vez el proyecto. Los bloques que hayas añadido no se copian al nuevo.
- Si el modelo usa el micrófono, la placa se oye a sí misma cuando el programa hace sonar algo.

### La palabra de activación

Al descargar **micro:bit V2 (MakeCode)** puedes elegir la **palabra de activación** «música», en castellano. El proyecto lleva entonces el bloque **al oír «música»**, en el grupo **Palabra**. Funciona a la vez que tu modelo y sin internet.

- La palabra ya viene entrenada y no se puede cambiar por otra. Para usar las vuestras, ver [Vuestras propias palabras](#vuestras-propias-palabras).
- **No siempre acierta.** En la prueba con una placa oyó 18 de 20. Con grabaciones de otras voces oyó entre 80 y 85 de cada 100, y creyó oírla alrededor de una vez por hora de habla. No la uses para nada importante.
- Si no la oye, baja la seguridad mínima o acércate a la placa. Si se activa sola, súbela a 80.
- La placa escucha todo el tiempo, pero no guarda ni envía el sonido.
- Usa cerca de un tercio del procesador y unos 50 KB. La primera descarga tarda más, porque MakeCode tiene que compilar esa parte por internet.
- En el simulador el bloque no hace nada: hay que probarlo en la placa.

La red se entrenó con [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/), de MLCommons (CC-BY 4.0).

### Vuestras propias palabras

La placa puede escuchar **de una a tres palabras grabadas por el grupo**. Hacen falta otros dos módulos experimentales, que el administrador instala en *Administración > Módulos*: **Palabras para micro:bit V2** (`audio_palabras`) y **Palabras en micro:bit V2 (MakeCode)** (`microbit_palabras`). El primero necesita TensorFlow, como los otros algoritmos con redes.

1. Crea un proyecto de **sonidos** con una clase por palabra y otra que se llame **Otras palabras**.
2. En la clase de la palabra, abre el **Micrófono** y pulsa **Grabar palabras**. Dila varias veces, con un segundo de silencio entre una y otra. Cada vez será un ejemplo. Si ya tienes una grabación larga, marca **Guardar cada palabra de la grabación como un ejemplo** antes de subirla.
3. En **Otras palabras**, graba con **Grabar** charla, otras palabras y el ruido del aula: medio minuto o más.
4. Entrena con **Palabras para micro:bit V2** y lee los avisos de la ficha.
5. En **4. Descargas**, descarga **Palabras en micro:bit V2 (MakeCode)** e impórtalo en MakeCode como los demás.

Qué hace que funcione:

- **Palabras de tres sílabas o más**, que no se parezcan entre ellas.
- **Que grabe quien vaya a usar la placa**, al menos 3 veces. Las voces que no grabaron se reconocen mucho peor.
- **24 grabaciones o más** de cada palabra, cambiando un poco la distancia y el volumen.

| Bloque | Para qué sirve |
| --- | --- |
| **al oír** una palabra | Hacer algo cuando la placa la reconoce |
| **seguridad mínima** | Empieza en 70 de 100. Súbela si salta sola y bájala si no oye la palabra |
| **seguridad de** una palabra **ahora** | Ver cómo cambia mientras hablas |

Para medir cómo va en tu placa, haz que «al oír» sume uno a una variable y muestre el número. Di la palabra 20 veces y mira cuántas cuenta. Después deja la placa 10 minutos en una conversación sin decirla: todo lo que cuente son falsas alarmas.

La red de partida y las palabras de comparación están en castellano. Con palabras en otros idiomas puede haber más falsas alarmas.

Hay [cinco actividades preparadas](actividades/microbit/README.md), adaptadas de las de CreateAI, con su programa listo para pegar.

## Consejos

- Elige solo los sensores que hagan falta. Con menos columnas caben más filas y el modelo es más fácil de entender.
- Usa siempre los mismos sensores en un proyecto: todas las filas deben tener las mismas columnas.
- La plataforma descarta las filas repetidas. Con sensores que cambian poco, como la temperatura sola, quedarán pocas.
- Graba cada clase varias veces, con personas distintas y la placa colocada igual.
- No sirve la micro:bit V1: no tiene registro de datos, micrófono ni logo táctil.

## Un CSV propio con columna «clase»

**Importar** acepta cualquier CSV con cabecera y una columna llamada `clase` (o `class`, `classe`, `Klasse`, `klasea`, `etiqueta` o `label`) en la posición que sea. Las clases que no existan se crean.
