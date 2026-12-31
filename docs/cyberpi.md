# CyberPi (experimental)

Una CyberPi de Makeblock puede medir con sus sensores y crear las filas de un proyecto de **Números (sensores)**. Sirve con la placa sola o con cualquier combinación de módulos: eliges los que tengas. La plataforma prepara el programa y tú lo cargas con [mBlock](https://ide.mblock.cc). No hace falta programar. Después, [llevas el modelo entrenado a la placa](#llevar-el-modelo-a-la-placa).

![Ventana «Registrar con CyberPi»](img/guia/es/23-cyberpi.webp)

Necesitas Chrome o Edge en un ordenador y el cable USB, que tiene que estar conectado mientras grabas.

Hay [cuatro actividades preparadas](actividades/cyberpi/README.md): una solo con la placa, dos con sensores de los kits y una con la Smart Camera.

## Registrar los datos

1. Crea las clases del proyecto. El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa el icono de la placa, **Registrar con CyberPi**, marca tus sensores y escribe cuántos tienes de cada uno.
3. Descarga el **programa** (`.mblock`) y el **lector** (`lector.html`). El lector sirve para todos los proyectos.
4. En ide.mblock.cc, abre el `.mblock` desde el ordenador y súbelo a la placa en modo **Subir**.
5. En mBlock, desconecta la placa o cierra la pestaña, sin quitar el cable.
6. **Antes de grabar**, abre `lector.html` con doble clic, pulsa **Conectar** y elige el puerto. La placa puede reiniciarse al conectar, y entonces pierde las filas que tuviera.
7. En la placa:

   | Control | Qué hace |
   | --- | --- |
   | **A** | Pasa de página en la pantalla de sensores y va a la de grabar. Desde allí, vuelve a los sensores |
   | **Joystick**, arriba o abajo | Cambia de clase |
   | **B** | Graba 10 filas, una por segundo. Mantenlo pulsado para parar |
   | **Joystick**, a la derecha | Envía otra vez todas las filas, por si el lector avisa de que falta alguna |

8. En el lector, pulsa **Guardar CSV**. En el proyecto, pulsa **Importar** y elige ese archivo. Cada fila va a su clase.

**Comprueba los sensores antes de grabar.** Un sensor que no está conectado marca 0, igual que uno que mide 0, y la placa no puede distinguirlos. Tócalos o tápalos y mira si cambia su valor. Si pone `FALLA`, esa placa no puede leer el sensor: descarga el programa sin él.

**Las filas repetidas se descartan al importar.** Con sensores que casi no cambian (temperatura, humedad) pueden quedar pocas. Varía un poco la situación mientras grabas.

## Qué mide cada sensor

Cada fila resume un segundo. Los sensores rápidos se leen 50 veces, y los demás se reparten el tiempo que queda.

| Sensor | Columnas |
| --- | --- |
| Acelerómetro | Por cada eje: media, variación, mínimo y máximo (`acel_x_media`, `acel_x_var`...), en m/s². Y la fuerza total: `acel_fuerza_media` y `acel_fuerza_var` |
| Giroscopio | Por cada eje: `giro_x_media` y `giro_x_var`... |
| Inclinación | `cabeceo` y `balanceo`, en grados |
| Luz y volumen de la placa | `luz_placa`, `volumen_media` y `volumen_max` (de 0 a 100) |
| Distancia, ultrasonidos, luz, temperatura, humedad del suelo, llama, deslizador | Una columna con la media |
| Humiture | `aire_temp` y `aire_humedad` |
| Gas (MQ2), imán, presencia, botón, táctil | 1 si ha pasado algo durante ese segundo |
| Sonido | `sonido_media` y `sonido_max` |
| Joystick, ángulo, color, línea, movimiento y sensor de ciencias | Una columna por dato |
| Smart Camera | Si ve el color aprendido (`cam_visto`), dónde (`cam_x`, `cam_y`) y su tamaño (`cam_ancho`, `cam_alto`). No guarda fotos |
| mBot2 | Velocidad de cada rueda |

Con dos módulos iguales, las columnas del segundo acaban en `_2`. El máximo son 60 columnas.

Con la Smart Camera, en la pantalla de sensores pon delante un objeto de un color vivo y pulsa **B** para que lo aprenda.

## Llevar el modelo a la placa

La placa mide con sus sensores y responde sola, sin ordenador ni internet. Hace falta el módulo experimental **CyberPi (mBlock)** (`cyberpi_mblock`), que instala la administración en *Administración > Módulos*.

1. Entrena con cualquier algoritmo de números. **Árbol de decisión** y **Bosque aleatorio** son los que menos ocupan.
2. En **4. Descargas**, busca **CyberPi (mBlock)**, elige **Python** y descarga el `.mblock`. Para programar con bloques, ve a [Con bloques](#con-bloques).
3. Ábrelo en ide.mblock.cc y súbelo a la placa en modo **Subir**. Los sensores tienen que ser los mismos que al grabar.
4. Cada segundo, la pantalla muestra la clase y los porcentajes, y las luces cambian de color con la clase. Si el porcentaje no llega al 60 %, pone `NO LO SE`.

Mantén pulsado **A** para ver los sensores en directo, y pulsa **A** otra vez para seguir. Con la Smart Camera, enséñale ahí el color con **B**.

### Cambiar lo que hace

Al principio del programa está la parte que puede cambiar el alumnado:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] es lo que se acaba de medir
```

`al_empezar` se ejecuta al cambiar de clase, y `en_cada_medida`, cada segundo. `"?"` es «no lo sé». Si hay un error en esa parte, la pantalla lo muestra y el programa empieza de nuevo a los cinco segundos.

### Con bloques

Elige **Bloques** al descargar. El `.zip` lleva la extensión (`emml_modelo.mext`), el modelo como texto (`modelo.txt`), un programa de ejemplo y un LEEME con los nombres de las clases y las columnas.

1. **Una vez por cuenta de Makeblock:** en [ext.mblock.cc](https://ext.mblock.cc), pulsa **Import data**, elige `emml_modelo.mext` y pulsa **Preview**. La extensión es la misma para todos los modelos.
2. Elige la CyberPi y el modo **Subir**. Al empezar, pon **usar el modelo** y pega dentro todo el texto de `modelo.txt`. El bloque queda muy ancho: es normal.
3. En un **por siempre**, pon **medir y decidir** y **mostrar la respuesta en la pantalla**. Súbelo.

| Bloque | Para qué sirve |
| --- | --- |
| **usar el modelo** | Lee el modelo y espera a que respondan sus sensores |
| **medir y decidir** | Mide un segundo y elige la clase |
| **clase reconocida**, **¿la clase es…?** | La respuesta. `?` es «no lo sé» |
| **¿acaba de empezar…?** | Verdadero solo en la medida en la que cambia la clase |
| **seguridad**, **porcentaje de…** | De 0 a 100 |
| **valor medido de…** | Lo que ha medido esa columna |
| **seguridad mínima** | Con menos, la respuesta es «no lo sé». Empieza en 60 |
| **mostrar la respuesta**, **enviar la medida por el cable** | En la pantalla, o hacia `lector.html` |

Si vuelves a entrenar, pega el texto nuevo: el resto del programa sirve igual. Mientras la extensión no esté publicada, hay que cargarla en cada proyecto y no funciona sin la cuenta en la que se instaló. `ejemplo.mblock` se abre bien en la ventana de **Preview**. El texto puede ocupar 24 KB como mucho. Un árbol ocupa menos de 1 KB.

### Comprobar que responde igual que la plataforma

Abre `lector.html`, conecta la placa y déjala medir. El CSV lleva la clase que ha elegido la placa, sin tener en cuenta la seguridad mínima. Con bloques, hace falta **enviar la medida por el cable**. Súbelo en **3. Pruebas**: el modelo tiene que acertar el 100 % de las filas, porque la «clase» es la respuesta de la placa.

### Límites

- El programa entero ocupa 60 KB como mucho. Si no cabe, la descarga lo dice. Un bosque de 50 árboles con 450 filas muy mezcladas ocupa unos 50 KB. **Vecinos más cercanos** guarda todas las filas y es el que antes se llena.
- Si cambias los nombres o el orden de las columnas, no se puede descargar.
- Responde entre uno y dos segundos después de lo que ocurre.

## Qué se ha probado en una placa real

Con el firmware 44.01.016: el cable, y los módulos de distancia, luz, temperatura, Humiture, humedad del suelo, llama, imán, joystick, deslizador y MQ2. Los demás se leen como indica la documentación de Makeblock, pero están por probar. El programa de Python con el modelo también está probado en la placa. Los bloques, también, en mBlock en la web.
