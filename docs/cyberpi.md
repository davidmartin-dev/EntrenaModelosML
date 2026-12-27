# Registrar datos con CyberPi (experimental)

Una CyberPi de Makeblock puede medir con sus sensores y crear las filas de un proyecto de **Números (sensores)**. Sirve con la placa sola o con cualquier combinación de módulos: eliges los que tengas. La plataforma prepara el programa y tú lo cargas con [mBlock](https://ide.mblock.cc). No hace falta programar.

![Ventana «Registrar con CyberPi»](img/manual/30-cyberpi.png)

Necesitas Chrome o Edge en un ordenador y el cable USB, que tiene que estar conectado mientras grabas.

## Pasos

1. Crea las clases del proyecto. El programa las lleva dentro: si después las cambias, vuelve a descargarlo.
2. Pulsa **Registrar con CyberPi**, marca tus sensores y escribe cuántos tienes de cada uno.
3. Descarga el **programa** (`.mblock`) y el **lector** (`lector.html`). El lector sirve para todos los proyectos.
4. En ide.mblock.cc, abre el `.mblock` desde el ordenador y súbelo a la placa en modo **Subir**.
5. En mBlock, desconecta la placa o cierra la pestaña, sin quitar el cable.
6. **Antes de grabar**, abre `lector.html` con doble clic, pulsa **Conectar** y elige el puerto. La placa se reinicia al conectar, y al reiniciarse pierde las filas que tuviera.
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

## Qué se ha probado en una placa real

Con el firmware 44.01.016: el cable, y los módulos de distancia, luz, temperatura, Humiture, humedad del suelo, llama, imán, joystick, deslizador y MQ2. Los demás se leen como indica la documentación de Makeblock, pero están por probar.
