# Manual del docente

EntrenaModelosML permite que tu alumnado enseñe a un ordenador a reconocer textos, imágenes, sonidos o números de sensores. Lo hace en cuatro pasos:

1. Reunir ejemplos de cada **clase**: «gato» y «perro», «saludo» y «despedida», «sí» y «no»...
2. **Entrenar** un modelo con ellos.
3. **Probarlo** con ejemplos nuevos.
4. **Llevárselo** a TurboWarp, App Inventor, una placa ESP32 o Arduino, Python o una página web.

Todo ocurre en el servidor del centro: las fotos y las voces del alumnado no salen de él.

Este manual explica qué puede hacer el docente. Para verlo todo de un vistazo está la [guía visual](guia-visual.md), con capturas de todas las pantallas. Para el alumnado hay una [guía corta](guia-alumnado.md) que puedes repartir, y en [actividades](actividades/README.md) tienes veintidós actividades de aula preparadas.

## Índice

1. [Entrar](#1-entrar)
2. [Grupos y proyectos](#2-grupos-y-proyectos)
3. [Lo que hace el alumnado](#3-lo-que-hace-el-alumnado)
4. [Seguir el trabajo de la clase](#4-seguir-el-trabajo-de-la-clase)
5. [Consejos para el aula](#5-consejos-para-el-aula)
6. [Preguntas frecuentes](#6-preguntas-frecuentes)

---

## 1. Entrar

Abre en el navegador la dirección que te dé quien administra la plataforma, por ejemplo `https://aula-ml.local`. En la portada, el alumnado entra en su proyecto. Tú pulsa **Acceso para docentes** abajo y entra con tu usuario y tu contraseña: la cuenta te la crea quien administra la plataforma.

![Portada](img/guia/es/01-portada.webp)

![Acceso para docentes](img/guia/es/70-acceso-docentes.webp)

- La primera vez, cambia la contraseña con **Cambiar mi contraseña**.
- Tras 5 intentos fallidos en 10 minutos, la cuenta se bloquea un rato.
- El idioma (castellano, catalán, euskera, gallego, inglés, alemán, francés, italiano o portugués), el tema (claro, oscuro o como el sistema) y los colores (monocromo o en color) se cambian abajo a la derecha. Lo que elijas ahí se guarda solo en ese navegador.
- Con **Mi perfil** eliges el idioma y el estilo por defecto para tus sesiones y para el alumnado de tus grupos (si alguien elige otro en el pie, se usa el suyo).
- En el pie están también «Acerca de EntrenaModelosML» y los «Términos de uso y privacidad», que conviene leer con la clase.

![Estilo «En color»: cada paso del proyecto tiene su color](img/guia/es/06-estilo-color.webp)

## 2. Grupos y proyectos

### Grupos

Un grupo es una clase: «2º ESO B», «Robótica 4º»... Créalo escribiendo su nombre en **Grupos** y pulsando **+**. Al elegir un grupo verás sus proyectos y su **código**.

![Grupos y proyectos](img/guia/es/71-mis-grupos.webp)

- **El código del grupo** (por ejemplo, `WNGBBKQL`) sirve para que el alumnado cree sus propios proyectos desde la portada (*Crear un proyecto nuevo*). Si se difunde fuera de la clase, genera otro con el botón de las flechas: el anterior deja de valer.
- **Cerrar el grupo**: el botón que hay al lado hace que el código deje de crear proyectos, por ejemplo cuando ya están todos. Los proyectos que hay siguen funcionando y se puede volver a abrir.
- Si prefieres crear tú todos los proyectos, no des el código. Quien administra la plataforma puede incluso quitar ese formulario de la portada.

### Proyectos

Cada proyecto tiene un **nombre**, un **tipo** (textos, imágenes, sonidos o números) y una **contraseña** de al menos 8 caracteres. El alumnado entra con el nombre y la contraseña, sin cuenta personal ni correo electrónico.

- **Un proyecto por persona** si cada alumno hace el suyo.
- **Un proyecto por equipo** si trabajan en grupo: todos entran con la misma contraseña a la vez y ven los cambios de los demás.

Para crear un proyecto, rellena **Nuevo proyecto** y pulsa el botón de crear. Las **instrucciones** son opcionales. Se escriben en Markdown (títulos con `##`, listas con `1.` o `-`, **negrita** con `**`) y la pestaña **Vista previa** muestra cómo quedarán. El alumnado las ve en una ventana al entrar y luego con el botón **Instrucciones**.

![Nuevo proyecto con instrucciones](img/guia/es/72-nuevo-proyecto.webp)

El nombre de cada proyecto es un enlace: al pulsarlo lo abres y ves lo mismo que el alumnado. Los iconos de cada fila son estos. Al dejar el ratón encima de un icono aparece su nombre:

| Icono | Qué hace |
| --- | --- |
| Documento | Ver o escribir las instrucciones |
| Lápiz | Cambiar el nombre |
| Llave | Cambiar la contraseña. Cierra las sesiones abiertas: útil si alguien de fuera la conoce |
| Disco | Cambiar la cuota de espacio de ese proyecto (por defecto, la general del centro) |
| Carpeta con flecha | Mover el proyecto a otro grupo (aparece si hay más de uno en el centro). Conserva los datos, los modelos y la contraseña |
| Caja | Archivar: el proyecto queda de solo lectura y nadie puede entrar. Se puede restaurar |
| Papelera | Borrar del todo (solo aparece en los proyectos archivados) |

En la lista hay un buscador y se puede elegir cuántos proyectos ver por página.

**Importar un proyecto desde un .zip** (abajo, en el grupo) crea un proyecto con los ejemplos de un .zip: cada carpeta del .zip es una clase. Sirve para repartir un conjunto de datos preparado o para recuperar un proyecto exportado en otro curso. El alumnado y el docente pueden **exportar** un proyecto a .zip desde su página de datos.

![Importar un proyecto desde un .zip](img/guia/es/73-importar-proyecto.webp)

## 3. Lo que hace el alumnado

Al abrir un proyecto ves lo mismo que tu alumnado. Los cuatro pasos están arriba.

### Paso 1: Datos

![Clases y ejemplos de imágenes](img/guia/es/11-datos-imagen.webp)

- **Clases:** se crean a la izquierda, se renombran con el lápiz y se ordenan con las flechas. Hacen falta al menos dos, con dos ejemplos o más cada una.
- **Ejemplos de imágenes:** se suben archivos, se arrastran a la página o se hacen fotos con la **Cámara**. Con **Ráfaga**, se hacen 4 fotos por segundo mientras se mantiene pulsado.

  ![Cámara](img/guia/es/13-camara.webp)

- **Ejemplos de sonidos:** archivos o el **Micrófono**. Cada segundo grabado es un ejemplo. Con **Grabar palabras**, o marcando **Guardar cada palabra de la grabación como un ejemplo** antes de subir un archivo, cada ejemplo es una palabra entera: hay que dejar un segundo de silencio entre una y otra. Conviene tener una clase «fondo» con silencio y ruido del aula.

  ![Clases y ejemplos de sonidos](img/guia/es/14-datos-sonido.webp)

- **Ejemplos de textos:** se escriben o pegan frases, una por línea, o se suben archivos `.txt`.

  ![Clases y ejemplos de textos](img/guia/es/16-datos-texto.webp)

- **Ejemplos de números** (proyectos de tipo *Números (sensores)*): cada ejemplo es una fila de medidas, por ejemplo de un acelerómetro. Se escriben o pegan, una fila por línea (separadas por comas, punto y coma o espacios; con punto y coma, la coma es decimal), o se suben archivos `.csv`. La primera fila fija cuántos números tiene cada fila; si el `.csv` trae una cabecera, da nombre a las columnas. Los nombres se cambian con el lápiz junto a **Columnas**.

  ![Clases y filas de números](img/guia/es/17-datos-numeros.webp)

  Si el `.csv` tiene una columna `clase`, **Importar** reparte cada fila en su clase. Con placas micro:bit V2, el botón **Registrar con micro:bit** (experimental) prepara el programa que mide y crea ese archivo: ver [Registrar datos con micro:bit V2](microbit.md). **Registrar con CyberPi** (experimental) hace lo mismo con la placa de Makeblock y sus módulos: ver [Registrar datos con CyberPi](cyberpi.md). **Registrar con el kit de Arduino** (experimental) es para la Arduino UNO R4 WiFi con los módulos del kit escolar: ver [Kit de Arduino](kit-arduino.md). **Registrar con el kit de micro:bit** (experimental) mezcla los módulos de su kit con los sensores de la placa: ver [Kit de micro:bit](kit-microbit.md).

- **Mover y borrar:** se marcan ejemplos y se mueven a otra clase o se mandan a la **Papelera**. Desde la papelera se pueden restaurar o borrar del todo.

  ![Papelera del proyecto](img/guia/es/19-papelera.webp)

- **Duplicados:** la plataforma descarta los ejemplos repetidos.
- **Privacidad:** las fotos se guardan sin datos de ubicación ni de cámara.
- Arriba se ve el **espacio usado** del proyecto y su cuota.

### Paso 2: Generar modelo

![Generar modelo](img/guia/es/30-generar-modelo.webp)

- El alumnado elige un **algoritmo**. Los de *Para empezar* funcionan bien con pocos ejemplos; los *Avanzados* sirven para experimentar o para las placas. Cada uno explica cómo aprende en **¿Cómo aprende?** y en la ventana **Saber más...**

  ![¿Cómo aprende?, desplegado](img/guia/es/31-como-aprende.webp)

- **Mostrar opciones avanzadas** enseña más parámetros: épocas, aumentación de datos, ejemplos reservados para validar... **Valores por defecto** los devuelve a lo recomendado.

  ![Opciones avanzadas de una red convolucional](img/guia/es/33-opciones-avanzadas.webp)

- Antes de entrenar se ve cuánto tardará y cuándo empezará, según la cola del servidor.
- Mientras entrena se ve el progreso. Se puede **pausar**, **reanudar** o **cancelar**. Si el servidor se reinicia, el entrenamiento sigue solo después.

  ![Entrenando](img/guia/es/34-entrenando.webp)

- Cada entrenamiento crea un modelo en **Modelos del proyecto**. Los iconos de cada fila permiten ver su ficha, probarlo, descargarlo, renombrarlo o borrarlo.

  ![Modelos del proyecto](img/guia/es/36-modelos.webp)

- La **ficha** dice qué tal acierta, medido con ejemplos que el modelo no vio al aprender. Muestra también los aciertos por clase y la **matriz de confusión**, que dice qué clases confunde. Es un buen punto de partida para hablar en clase de por qué se equivoca.

  ![Ficha del modelo](img/guia/es/40-ficha-modelo.webp)

- En los proyectos de números, la ficha del **árbol de decisión** dibuja el árbol: las preguntas que hace a cada fila hasta llegar a una clase. Los árboles y los bosques muestran también la **importancia de cada columna**, cuánto la ha usado el modelo para decidir. Es la forma más directa de ver por dentro cómo decide un modelo (ver la [actividad 4](actividades/04-movimientos-sensores.md)).

  ![Árbol de decisión en la ficha](img/guia/es/41-ficha-arbol.webp)

#### Cómo decide el modelo

La ficha dibuja el modelo por dentro. En los de números sale solo; en los demás, pulsa **Dibujar el modelo**.

| Dibujo | Modelos | Qué mirar |
| --- | --- | --- |
| **Árbol** | Árbol de decisión | Qué pregunta hace primero y dónde se mezclan las clases |
| **Bosque** | Bosque aleatorio | En qué árboles no hay acuerdo. Pulsa uno para verlo grande |
| **Red neuronal** | Red pequeña | Qué medidas pesan más. La línea discontinua resta |
| **Mapa de zonas** | Todos los de números | Qué filas están cerca de una frontera |
| **Palabras** | Bayes y regresión | Si hay palabras que no deberían importar |
| **Sonido medio** | Todos los de sonido | Si las clases se distinguen a la vista |
| **Cómo está hecho** | Todos | Qué entra, en qué se convierte, cómo decide y qué responde. Si hay una red, sus capas |

- **Cómo está hecho** enseña las cifras del modelo (pesos, capas, ejemplos guardados). Los dibujos de sus tarjetas son inventados. Si el modelo no se puede leer, por ejemplo porque se quitó su algoritmo, sale el modelo teórico, sin cifras.
- **Sigue el camino de una fila** señala por dónde pasa y explica cada paso.
- **Más detalle** añade porcentajes, pesos y la cuenta de una neurona, para Bachillerato.
- **Descargar el dibujo** da un archivo SVG para un informe o una presentación. No pierde calidad al ampliarlo.
- Los puntos son filas del proyecto que ya estaban al entrenar. Si las borras después, dejan de salir.

![Red neuronal con la cuenta de una neurona](img/guia/es/43-red-neuronal.webp)

![Mapa de zonas de un árbol](img/guia/es/44-mapa-zonas.webp)

![Cómo está hecho un modelo de imágenes](img/guia/es/48-como-esta-hecho.webp)

Los demás dibujos están en la [guía visual](guia-visual.md#cómo-decide-el-modelo).

En **Pruebas**, el botón **¿Por qué?** de cada resultado sigue el camino de esa fila. Con texto, sonido o fotos, enseña qué palabra, momento o parte decide. Sirve para descubrir trampas, como un modelo que mira el fondo de la foto. Nada de esto se guarda en el servidor.

![¿Por qué?, con una foto](img/guia/es/56-porque-imagen.webp)

### Paso 3: Pruebas

Aquí se comprueba el modelo con ejemplos nuevos: archivos, la cámara (foto a foto o en vivo), el micrófono (un segundo o en continuo) o frases escritas, que también se pueden probar mientras se escribe. Lo que se prueba no se guarda en el proyecto.

![Pruebas con una imagen](img/guia/es/51-pruebas-imagen.webp)

![Pruebas con texto](img/guia/es/50-pruebas-texto.webp)

En los proyectos de números se escriben filas nuevas (con varias líneas se prueba cada una) o se sube un `.csv`. Si el `.csv` tiene una columna «clase», como el que guarda una micro:bit, se cuentan los aciertos de cada clase y se muestran las filas que falla.

![Pruebas con filas de números](img/guia/es/57-pruebas-csv.webp)

Con **Comparar con otro modelo** se prueban dos modelos con las mismas entradas, por ejemplo dos algoritmos, o el mismo antes y después de añadir ejemplos.

![Comparar dos modelos](img/guia/es/54-comparar-modelos.webp)

Fíjate en el porcentaje, no solo en la clase ganadora. Si el modelo acierta pero con poca seguridad (por ejemplo, un 44 %), pregunta a la clase por qué: ¿hay entre los ejemplos fotos parecidas a esta, con la misma luz y el mismo encuadre?

### Paso 4: Descargas

El modelo funciona fuera de la plataforma y sin conexión.

![Descargas](img/guia/es/60-descargas.webp)

| Destino | Para qué |
| --- | --- |
| TurboWarp | Extensión con bloques («clase reconocida», «confianza»...) y un proyecto de ejemplo |
| App Inventor | Extensión `.aix` y una app de ejemplo `.aia` para el móvil |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Proyecto de Arduino para cargar en la placa (solo los modelos que caben; por ejemplo, MobileNet 96 para imágenes) |
| MicroPython | Módulo de Python para ESP32 o Raspberry Pi Pico con MicroPython, que se carga con Thonny (números, y texto con *cuenta de palabras* o *palabras importantes*) |
| micro:bit V2, CyberPi y kits escolares | Experimentales. Programa para la placa con el modelo dentro. Salen si la administración ha instalado su módulo: ver [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [kit de Arduino](kit-arduino.md) y [kit de micro:bit](kit-microbit.md) |
| Librería Python 3 | Para un programa en el ordenador o en una Raspberry Pi |
| Página web (HTML) | Una página que se abre con doble clic y prueba el modelo con la cámara, el micrófono o el teclado |

Cada destino tiene un botón **Instrucciones** con los pasos para usarlo. Las descargas llevan un `LEEME.md` con un resumen técnico del modelo.

![Instrucciones de TurboWarp](img/guia/es/61-descargas-instrucciones.webp)

## 4. Seguir el trabajo de la clase

**Panel** (arriba) resume tus grupos. Se actualiza solo:

- la cola de entrenamientos de tus proyectos, con pausar, reanudar y cancelar;
- los proyectos con alumnado conectado ahora y la actividad reciente;
- los proyectos sin actividad en 14 días y los que más ocupan.

![Panel de seguimiento](img/guia/es/78-panel-docente.webp)

Desde **Mis grupos** puedes abrir cualquier proyecto para ayudar o revisar. Ves los modelos con sus fichas y quién los entrenó (*docente* o *alumnado*).

![Un proyecto abierto por el docente](img/guia/es/79-proyecto-docente.webp)

### Si eres director o directora del centro

Cuando el servidor da servicio a varios centros, cada centro tiene una cuenta de dirección. Con ella ves además **Mi centro** en el menú:

- **Cuentas y proyectos**: das de alta a los docentes del centro, les restableces la contraseña o desactivas su cuenta, y ves todos los proyectos del centro.
- **Módulos y exportadores**: puedes deshabilitar en tu centro algoritmos o descargas que no queréis usar (por ejemplo, los experimentales). Instalarlos o quitarlos es cosa de quien administra el servidor.
- **Caducidad y cuotas**: cuántos días sin uso esperan los proyectos antes de archivarse y borrarse, y cuánto espacio usa el centro.
- **Copias del centro**: una copia con los datos del centro para descargarla y guardarla.
- **Auditoría**: quién ha hecho qué y cuándo en tu centro.

El **Panel** y **Mis grupos** te enseñan todo el centro. Nadie de otro centro ve nada del tuyo, ni tú del suyo. El alumnado entra igual que siempre; dos centros pueden tener proyectos con el mismo nombre.

![Mi centro, vista de la dirección](img/guia/es/81-centro-cuentas.webp)

## 5. Consejos para el aula

- **Empieza por textos.** Se entrena en segundos y se entiende enseguida qué es un ejemplo. Después, imágenes; los sonidos son lo más difícil.
- **Pocas clases y bien distintas** al principio: 2 o 3. Luego, añadir una clase parecida a otra es un buen experimento.
- **Variedad antes que cantidad.** Veinte fotos con fondos, luces y ángulos distintos valen más que cien iguales. Lo mismo con voces y frases.
- **Una clase «nada» o «fondo».** Para la cámara (la mesa vacía) y el micrófono (silencio y ruido del aula), para que el modelo sepa cuándo no hay nada que reconocer.
- **Probar con lo que no se ha visto.** En *Pruebas*, usa siempre ejemplos nuevos o de otra persona. La ficha ya mide con ejemplos reservados, pero ver el fallo en directo enseña más.
- **Hablad de los sesgos.** Si todas las fotos de «gato» son de un gato negro, ¿qué pasa con un gato blanco? Si solo una persona graba las órdenes de voz, ¿funciona con otra?
- **La cola es compartida.** Con 30 proyectos entrenando a la vez, cada uno espera su turno. La estimación de tiempo ya lo tiene en cuenta. Para muchas imágenes, «k vecinos» es casi instantáneo si antes se entrenó con MobileNet.
- **Privacidad.** Evita fotos de caras del alumnado si no son necesarias. Archiva o borra los proyectos al terminar el curso; la plataforma puede hacerlo sola si quien la administra activa la caducidad.

## 6. Preguntas frecuentes

**El alumnado no recuerda la contraseña del proyecto.** Cámbiala con el icono de la llave y dásela de nuevo.

**La cámara o el micrófono no funcionan.** La dirección debe empezar por `https://`. El navegador pide permiso la primera vez: si se denegó, se cambia en el candado de la barra de direcciones.

**Un entrenamiento lleva mucho «en cola».** Mira la cola en el **Panel**: hay otros proyectos delante. Si no avanza nada, avisa a quien administra el servidor.

**«Para entrenar hacen falta al menos dos clases con 2 ejemplos».** Una clase vacía o con un solo ejemplo no cuenta.

**El modelo acierta mucho en la ficha pero falla en Pruebas.** Suele ser falta de variedad: los ejemplos de prueba son distintos de los de entrenamiento (otra luz, otro fondo, otra voz). Añade ejemplos así y vuelve a entrenar.

**No aparece la descarga para la placa.** Ese algoritmo no cabe en ella, o el módulo de esa placa no está instalado. Para las placas ESP32, entrena imágenes con *MobileNet 96 px* o con la *red convolucional pequeña*, y sonidos con el *reconocedor de sonidos (espectrograma)* o la *huella del sonido*. El Arduino UNO R4 admite los modelos de números y los de texto con *cuenta de palabras* o *palabras importantes*. Las placas del aula (micro:bit V2 y los kits) tienen su propio algoritmo.

**«No queda espacio en el proyecto».** Vacía la papelera del proyecto o borra modelos que no uses. También puedes subir su cuota con el icono del disco.

**¿Se puede usar en casa?** Solo si el servidor está abierto a internet. Lo decide el centro (ver [instalacion.md](instalacion.md#abrir-la-plataforma-fuera-del-centro-nat-y-https)).
