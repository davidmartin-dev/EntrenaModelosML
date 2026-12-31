# Cambios

## Sin publicar

Documentación al día con la 2.1, en los nueve idiomas. No cambia el funcionamiento de la plataforma.

- **[Guía visual](docs/guia-visual.md)** nueva: 85 capturas de todas las pantallas, ordenadas por quién las usa (alumnado, docentes, dirección y administración) y en el orden de uso.
- **La documentación de uso, en los nueve idiomas:** guía visual, manuales, actividades, guías de las placas, instalación y administración, con las capturas en cada idioma. La de desarrollo sigue en castellano y en inglés.
- **PDF de todos los documentos**, listos para descargar, en `docs/pdf/<idioma>/`. Los enlaces están en la [portada de la documentación](docs/README.md).
- **[Histórico](docs/historico/README.md)** con la documentación de la 1.0 y de la 2.0, en PDF.
- Portada del repositorio e imágenes de los manuales nuevas.
- **Arreglo:** en *Administración → Servidor*, el panel «Perfil de recursos» se titulaba «Mi perfil».
- Para quien desarrolla: `herramientas/documentos/` tiene las herramientas que hacen las capturas, los PDF y las traducciones. Ver [docs/traducir.md](docs/traducir.md#manuales).

## 2.1.2 (30 de diciembre de 2026)

Iconos nuevos, paneles más claros y dos arreglos. No hay migraciones de la base de datos, `config.toml` sigue valiendo y, de los módulos, solo cambia ESP-DL. Para actualizar, ver [docs/actualizar-2.0.md](docs/actualizar-2.0.md#desde-la-211-a-la-212).

- **Arreglo:** después de actualizar, la web podía enseñar claves como «recursos.numeros_n» en lugar del texto, porque el navegador seguía usando las traducciones de la versión anterior. Ahora comprueba en cada carga si han cambiado.
- La columna **«Recursos»** de los proyectos de un grupo va en dos filas: el recuento y, debajo, el espacio que ocupan.
- **Cola de entrenamientos** del panel: tiene columnas con el grupo y, para administración y dirección, el centro de cada proyecto, y se busca, se ordena y se pagina como los demás listados.
- **Mis grupos y Administración:** «Nuevo proyecto», «Nueva cuenta» y «Nuevo centro» van en su propio panel, y la lista de proyectos ya no repite el icono de abrir: se abre con el nombre.
- «Salir» es un icono del menú, y la auditoría escribe la fecha y la hora en dos líneas.
- **Iconos nuevos** para los pasos, los tipos de datos, los exportadores y los algoritmos, en `web/img/iconos/`. Se ven en los cuatro pasos, en cada algoritmo, en cada descarga y en los botones para registrar con placas. Ver [docs/tecnica/iconos.md](docs/tecnica/iconos.md).
- **Arreglo en ESP-DL** (`espdl` 0.2.1): el botón de instalar sus paquetes fallaba con Python 3.14, el de Ubuntu 26.04 («Failed building wheel for onnx»). Basta con subir el .zip nuevo marcando *Sustituir si ya está instalado* y volver a pulsar el botón; vale también con la 2.1.1.

## 2.1.1 (30 de diciembre de 2026)

Corrige lo encontrado al probar la 2.1.0 y en una auditoría del código. No hay migraciones de la base de datos, `config.toml` sigue valiendo y los .zip de los módulos son los mismos. Para actualizar, ver [docs/actualizar-2.0.md](docs/actualizar-2.0.md#desde-la-210-a-la-212).

- **«Dibujar el modelo» funciona con todos los algoritmos** de textos, imágenes, sonidos y números. El dibujo nuevo «Cómo está hecho» enseña qué entra, en qué números se convierte, cómo decide el modelo y qué responde, con las capas de la red si la tiene. Si no se pueden leer las cifras del modelo, dibuja el modelo teórico. Ver [el manual](docs/manual-docente.md#cómo-decide-el-modelo).
- **Aviso de versión nueva** en la página de acceso de docentes, con un enlace a GitHub. El servidor lo consulta una vez al día, sin enviar datos. Se desactiva con `avisar_versiones = false` en `config.toml`.
- **Centro deshabilitado:** quien intenta entrar con su contraseña correcta, o crear un proyecto con el código de su grupo, lee que su centro está deshabilitado y no «Nombre o contraseña incorrectos».
- **Arreglo:** la columna «Recursos» de los proyectos de números decía siempre «sin datos». Ahora cuenta sus filas, también en el panel y en las tablas de administración.
- **Arreglo importante:** con las versiones recientes de FastAPI, el servidor contestaba antes de guardar. La web podía enseñar los datos anteriores justo después de un cambio, y un fallo al guardar pasaba por bueno. Ahora guarda y después contesta. Al actualizar se instala FastAPI 0.121 o posterior.
- **Arreglo:** la caducidad propia de un centro no se aplicaba si la de la instalación estaba desactivada, que es lo inicial. **Al actualizar empezará a archivar y a borrar en los centros que la tengan puesta:** revisadla antes en *Mi centro → Caducidad y cuotas*.
- **Cerrar un grupo** a proyectos nuevos del alumnado y volver a abrirlo, y **mover un proyecto a otro grupo**, desde la lista del docente.
- **Límites por entrenamiento**, opcionales: `max_minutos` y `max_memoria_mb` en `[cola]` de `config.toml`.
- **Arreglo:** borrar un proyecto con un entrenamiento en marcha paraba al trabajador. Ahora la web pide cancelarlo antes, y el trabajador sigue aunque desaparezca un trabajo.
- **Arreglo:** los datos de un entrenamiento fallido, o de un proyecto borrado con una pausa, se quedaban en el disco, y con SQLite un proyecto nuevo podía heredarlos. También los archivos de una importación fallida.
- **Arreglo:** un módulo que tira su proceso al probarse se quedaba en «probando», y un entrenamiento que se pausaba al caerse el servidor volvía a empezar solo.
- **Arreglos pequeños:** los modelos no repiten nombre después de borrar uno, no valen los nombres en blanco, un módulo con el manifiesto roto ya no da un error interno y los archivos temporales de más de un día se borran solos.
- Guía para **permitir solo algunas direcciones IP** en la [instalación clásica](docs/instalacion-clasica.md#permitir-solo-algunas-direcciones-ip).

## 2.1.0 (30 de diciembre de 2026)

Lleva los proyectos de números a las placas del aula: micro:bit V2, CyberPi y los kits escolares de Arduino y micro:bit. Todo lo de las placas es **experimental**. No hay migraciones de la base de datos ni cambios en `config.toml`. Para actualizar, ver [docs/actualizar-2.0.md](docs/actualizar-2.0.md#desde-la-20-a-la-21).

- **Registrar con micro:bit V2** (experimental), en los proyectos de números: elige los sensores y descarga el programa de MakeCode para una placa que guarda los datos o para una pareja enlazada por radio. Ver [la guía](docs/microbit.md).
- **Árbol para micro:bit V2**, módulo experimental aparte (`numeros_microbit`): un árbol o un bosque pequeño con números enteros, que comprueba si cabe en la placa y avisa de los problemas de los datos en la ficha del modelo.
- **micro:bit V2 (MakeCode)**, exportador experimental aparte (`microbit_makecode`): un proyecto `.mkcd` con el modelo y bloques propios («al empezar», «al terminar», «se detecta», «seguridad mínima»...), que mide igual que el programa de registro y puede responder «no lo sé».
- **Palabra de activación «música»** para micro:bit V2 (experimental), en castellano: una opción de ese exportador que añade el bloque «al oír «música»». Oye la palabra unas 8 de cada 10 veces. Ver [la guía](docs/microbit.md#la-palabra-de-activación).
- **Vuestras propias palabras en la micro:bit V2** (experimental): dos módulos aparte para grabar de una a tres palabras, entrenarlas (`audio_palabras`) y llevarlas a la placa con el bloque «al oír» (`microbit_palabras`). Reconoce sobre todo las voces que grabaron. Ver [la guía](docs/microbit.md#vuestras-propias-palabras).
- **Registrar con CyberPi** (experimental), en los proyectos de números: elige entre los sensores de la placa, los módulos de los kits, la Smart Camera y mBot2, y descarga el programa de mBlock y la página que recibe las filas por el cable. Ver [la guía](docs/cyberpi.md).
- **CyberPi (mBlock)**, exportador experimental aparte (`cyberpi_mblock`): un proyecto `.mblock` con el modelo en Python, que mide igual que al grabar, o una extensión de bloques con el modelo como texto. Sirve para los cuatro algoritmos de números.
- **Cuatro actividades para CyberPi**, en castellano e inglés: con la placa sola, con los sensores de los kits y con la Smart Camera. Ver [docs/actividades/cyberpi](docs/actividades/cyberpi/README.md).
- **Registrar con el kit de Arduino** (experimental), en los proyectos de números: programa para la Arduino UNO R4 WiFi con los sensores del kit escolar, hoja de conexiones y página con gráfica en directo. Las filas se guardan en la placa y no se pierden al apagarla. Ver [la guía](docs/kit-arduino.md).
- **Árbol para el kit de Arduino** (`numeros_kit_arduino`) y **Kit de Arduino UNO R4 WiFi** (`kit_arduino`), módulos experimentales aparte: el primero entrena y comprueba si el modelo cabe en la placa; el segundo entrega el programa completo, que mide, decide y responde con la pantalla, el led y el zumbador. Ver [la guía](docs/kit-arduino.md#llevar-el-modelo-a-la-placa).
- **Registrar con el kit de micro:bit** (experimental), en los proyectos de números: veinte módulos del kit escolar junto a los sensores de la placa, con hoja de conexiones, las filas guardadas en la placa y la página con gráfica en directo. Ver [la guía](docs/kit-microbit.md).
- **Árbol para el kit de micro:bit** (`numeros_kit_microbit`) y **Kit de micro:bit V2** (`kit_microbit`), módulos experimentales aparte: entrenan y entregan un proyecto de MakeCode que mide, decide y tiene bloques para el servo, el semáforo, la tira de ledes y el zumbador del kit. Ver [la guía](docs/kit-microbit.md#llevar-el-modelo-a-la-placa).
- **Sonido por tonos en los dos kits** (experimental): un sensor más al registrar, que mide si lo que suena es grave o agudo sin guardar el sonido. Distingue, por ejemplo, palmadas, un silbato, voz y silencio. Ver las guías de [Arduino](docs/kit-arduino.md#reconocer-sonidos) y [micro:bit](docs/kit-microbit.md#reconocer-sonidos).
- **Nueve actividades para los kits escolares**, en castellano e inglés: [cuatro con Arduino](docs/actividades/kit-arduino/README.md) y [cinco con micro:bit](docs/actividades/kit-microbit/README.md). Cada una compara el modelo con una regla «si... entonces» y enlaza con las situaciones de aprendizaje de los kits.
- **Arreglo:** en los árboles descargados, una medida justo en el límite de una pregunta podía ir por el lado contrario que en el servidor.
- **Cortar una grabación por palabras**, en los proyectos de sonidos: el botón «Grabar palabras» del micrófono y una casilla al subir archivos guardan un ejemplo por palabra, sin partirla.
- **Importar un CSV con una columna «clase»**: cada fila va a su clase, y las que faltan se crean. También al pegarlo o subirlo dentro de una clase.
- **Cinco actividades para micro:bit V2**, adaptadas de las de CreateAI, en castellano e inglés, con una guía para comparar los aciertos de las dos herramientas. Ver [docs/actividades/microbit](docs/actividades/microbit/README.md).
- **Pruebas con un CSV que trae la clase** (como el de una micro:bit): cuenta los aciertos por clase de uno o dos modelos y enseña las filas que fallan.
- **Cómo decide el modelo**: gráficos en la ficha de cada modelo (árbol, bosque, red neuronal, mapa de zonas, palabras y sonido medio) y el botón «¿Por qué?» en Pruebas, que sigue el camino de una fila o enseña qué palabra, momento o parte de la foto decide. Se descargan en SVG. Ver [el manual](docs/manual-docente.md#cómo-decide-el-modelo).
- **La versión de cada módulo**, junto a su nombre, al elegir el algoritmo y en las descargas.

## 2.0.1 (diciembre de 2026)

- **Arreglo:** en las instalaciones nuevas con redes neuronales, NumPy 2.6 impedía cargar TensorFlow y fallaban los modelos de imagen, los de sonido con redes y la red de texto. Ahora se instala una versión anterior de NumPy. No hay más cambios respecto a la 2.0.0.

## 2.0.0 (26 de diciembre de 2026)

Segunda versión definitiva. Tiene el mismo código que la candidata 2.0.0rc3. Para actualizar desde la 1.0 o desde una versión de prueba, ver [docs/actualizar-2.0.md](docs/actualizar-2.0.md). Respecto a la 1.0.0:

- **Proyectos de números** (sensores), con cuatro algoritmos nuevos, en todas las descargas.
- **C++ a medida** para las placas y destino nuevo **MicroPython** (ESP32 y Raspberry Pi Pico).
- **Varios centros** en un servidor y rol **director/a**.
- **Nueve idiomas** (se añaden alemán, francés, italiano y portugués) y manuales en inglés.
- **Auditoría** de la actividad, tablas ordenables y mensajes con color según el tipo.
- **Instalación en servidores que ya están en uso**, con prefijo en las tablas.
- **Módulos experimentales** opcionales: «Entiende frases», «Detector de sonidos para placas», ESP-NN y ESP-DL.

El detalle está en las tres candidatas siguientes. Desde la rc3 solo cambian el número de versión y la documentación. La actualización de la base de datos desde la 1.0 se ha probado también con MySQL y MariaDB.

## 2.0.0rc3 — tercera candidata para el piloto (25 de diciembre de 2026)

Un panel de auditoría y detalles de la interfaz. Para pasar de la rc1 o la rc2 a la rc3, ver [docs/actualizar-2.0.md](docs/actualizar-2.0.md#desde-una-versión-de-prueba). No hay migraciones de la base de datos.

- **Auditoría**, pestaña nueva en *Administración*: qué ha hecho cada usuario, cuándo y desde qué IP, con filtros por perfil, usuario, centro, grupo, módulo, actividad y fechas, y de 10 a 1000 registros. La dirección tiene el mismo panel en *Mi centro*, solo con lo de su centro. Ver [la guía](docs/administracion.md#auditoría).
- La actividad se guarda en archivos de texto, uno por mes (`registros/auditoria-AAAA-MM.log`), sin contraseñas ni contenido de los ejemplos. Se conserva 12 meses (`[auditoria] conservar_meses`). La página de *Términos y privacidad* lo explica.
- **Tablas ordenables** por cualquier columna, sin recargar la página: administración, centros, grupos, modelos y entrenamientos. El orden se recuerda hasta cerrar la sesión.
- **Mensajes** arriba a la derecha y con color según el tipo: azul para la información, amarillo para los avisos y rojo para los errores.
- La **versión** se ve junto al nombre, también antes de entrar.
- **Arreglo:** *Cancelar* no cerraba las ventanas con campos obligatorios vacíos, como la de cambiar la contraseña.
- **Arreglo:** en esas ventanas, Intro equivalía a cancelar, y Escape podía repetir la respuesta anterior.
- **Arreglo:** las pestañas de *Mi centro* se salían de la pantalla en un móvil.

## 2.0.0rc2 — segunda candidata para el piloto (24 de diciembre de 2026)

Para instalarla en servidores que ya tienen otras webs o servicios. Para pasar de la rc1 a la rc2, ver [docs/actualizar-2.0.md](docs/actualizar-2.0.md#desde-una-versión-de-prueba).

- **Instalar en un servidor que ya está en uso:** [guía nueva](docs/instalacion-servidor-existente.md), en castellano y en inglés, para un Apache que ya existe (con y sin HTTPS), puertos ocupados y MySQL sin root.
- **Prefijo de las tablas** (`prefijo` en `[base_datos]`), para compartir una base de datos con otras aplicaciones. También en el panel al migrar a MySQL, en Docker (`EMML_BD_PREFIJO`) y en `migrar-bd --prefijo`.
- Instalador: `--mysql-existente`, `--mysql-prefijo`, `--certificado`, `--clave-certificado`, `--puerto-web` y `--puerto-interno`. Si el 8000 está ocupado, busca otro puerto. Admite cualquier signo en la contraseña de MySQL.
- `entrenamodelosml probar-bd` comprueba la conexión y los permisos, y `borrar-tablas` quita solo las tablas de la plataforma.
- `servir` avisa si el puerto está ocupado y propone uno libre.
- **Arreglo:** `instalar.sh` desactivaba el sitio por defecto de Apache aunque sirviera otra web. Si te ha pasado: `sudo a2ensite 000-default && sudo systemctl reload apache2`.
- **Arreglo:** `desinstalar.sh --purgar` borraba la base de datos MySQL entera, aunque tuviera tablas de otras aplicaciones.
- Las guías explican cómo actualizar un servidor que está en una versión concreta (`git checkout v…`), donde `git pull` no funciona.

## 2.0.0rc1 — candidata para el piloto (24 de diciembre de 2026)

Todo lo de la 2.0, para probarlo en el aula antes de publicar la 2.0.0. Para actualizar desde la 1.0, ver [docs/actualizar-2.0.md](docs/actualizar-2.0.md).

### Fase 8: documentación y preparación de la 2.0

- **Actividad 4, «¿Qué estoy haciendo?»**: detector de movimientos con un acelerómetro MPU6050 y MicroPython, de la medida a la placa. Incluye el programa de medida `ejemplos/numeros_movimiento/medir.py`, que calcula las mismas columnas que el conjunto de ejemplo y sirve también como `leer_sensores()` en el `main.py` descargado.
- «Números» en el manual del docente y en la guía del alumnado, con capturas nuevas (editor de filas, árbol de decisión en la ficha y pruebas con filas).
- Guías nuevas: [actualizar de la 1.0 a la 2.0](docs/actualizar-2.0.md) y [varios centros en un servidor](docs/multicentro.md), en castellano y en inglés.
- **Arreglo:** una copia de seguridad de la 1.0 no se podía restaurar en la 2.0 (faltaba el centro). Ahora todo lo que trae pasa al «Centro por defecto», como hace la migración.
- Actualización probada con una instalación de la 1.0.0 con datos: cuentas, proyectos y modelos siguen funcionando, y se puede volver a la 1.0 con la copia previa.

### Fase 1: tipo de datos «Números»

- Proyectos de tipo «Números (sensores)»: cada ejemplo es una fila de números. Se escriben o pegan (coma, punto y coma, tabulador o espacios; con punto y coma, coma decimal), se suben en .csv o en un .zip con una carpeta por clase. La primera fila fija el número de columnas; si el CSV trae cabecera, da nombre a las columnas, que se pueden renombrar después.
- Cuatro algoritmos de scikit-learn, sin dependencias nuevas: árbol de decisión (con su dibujo en la ficha), vecinos más cercanos, bosque aleatorio y red neuronal pequeña (MLP). La ficha muestra la importancia de cada columna.
- Pruebas con filas escritas (también mientras se escribe) o con un .csv, y comparación de dos modelos.
- Formato portable: rasgos `vector` (con la normalización) y `knn` euclídeo. El motor de Python ya los ejecuta; los exportadores llegan en la fase 2.
- Conjunto de ejemplo `ejemplos/numeros_movimiento` (acelerómetro simulado, 4 clases × 40 filas).
- Migración 0007 (`proyectos.columnas`).

### Fase 2: «Números» en los exportadores

- Los cuatro algoritmos de números se descargan para TurboWarp, App Inventor, ESP32-S3, ESP32-P4, Arduino UNO R4, Python y la página HTML.
- Motores de JavaScript, Java y C++ con rasgos `vector` y k vecinos euclídeo: dan los mismos porcentajes que el servidor (diferencia < 1e-5).
- TurboWarp: bloques «reconocer la lista», «clase de los números», «reconocer los números» y «columnas del modelo».
- App Inventor: bloque `ReconocerNumeros` y propiedad `Columnas`. La extensión se ha recompilado y ahora hay una `.aix` por idioma (también gallego, euskera y catalán).
- Placas: filas por el monitor serie o desde un .csv con `enviar.py`, o la entrada «Los sensores de la placa» con `leerSensores()` y un ejemplo de acelerómetro.
- Python (`ejemplo.py filas.csv`) y página HTML (una casilla por columna, fila pegada o .csv).

### Fase 3: C++ a medida para las placas

- Nueva opción de la descarga para placas «Cómo se escribe el modelo en C++»: «A medida» (por defecto) o «Genérico». A medida, los árboles y bosques son preguntas `if/else` (con la columna y el umbral en comentarios, y la clase de cada hoja) y las redes densas, funciones por capa con los pesos en `const` (ADR 0012).
- Un bosque de 200 árboles pasa de 173 KB a 108 KB de programa en el UNO R4, y los bosques se calculan 2 o 3 veces más rápido.
- El sketch muestra el tiempo de cada reconocimiento en milisegundos con dos decimales.

### Fase 4: MicroPython

- Nuevo destino «MicroPython» para ESP32 y Raspberry Pi Pico: el modelo como un módulo de Python puro (`predecir(...)`), un `main.py` de ejemplo y un LEEME con los pasos en Thonny (ADR 0013).
- Sirve para los cuatro algoritmos de números y para texto con cuenta de palabras (Naive Bayes) o palabras importantes (regresión logística). Da los mismos porcentajes que la plataforma, comprobado con MicroPython de floats de 32 bits.
- Árboles pequeños escritos como preguntas `if/else`; los grandes, como tablas para que quepan en la RAM de la placa.
- Motor opcional «emlearn-micropython» (experimental) para árboles y bosques: más rápido y con menos memoria; sus porcentajes son votos.
- En números, `main.py` trae un ejemplo comentado de acelerómetro MPU6050 por I2C sin librerías.

### Fase 5: módulos experimentales

- Módulos y exportadores marcados como **experimentales** (`experimental = true`): no vienen con la plataforma, se instalan con su .zip desde *Administración > Módulos* y la web los marca con una etiqueta y un aviso (panel, elección de algoritmo y descargas). Código en `modulos-experimentales/` y .zip con `python modulos-experimentales/empaquetar.py` (ADR 0014).
- Los exportadores pueden declarar dependencias de Python: sin ellas no aparecen sus destinos y el panel ofrece «Instalar dependencias», con la orden de pip y el espacio en disco que ocuparán.
- **«Entiende frases»** (texto): un modelo multilingüe de vectores de frases (Apache 2.0, 433 MB que se descargan la primera vez) y regresión logística. Entiende frases parecidas a las de los ejemplos aunque cambien las palabras o el idioma. Se descarga para TurboWarp, App Inventor, Python y HTML con los mismos porcentajes que el servidor (unos 5 MB con 64 dimensiones).
- **ESP-DL** (imagen): destinos «ESP32-S3 con ESP-DL» y «ESP32-P4 con ESP-DL» para la CNN de imagen y MobileNet 96. Descarga un proyecto de ESP-IDF con la red cuantizada a 8 o 16 bits por esp-ppq (necesita PyTorch en el servidor) y un programa que reconoce imágenes del puerto serie (`enviar.py`) o de la cámara. Compilado con ESP-IDF 5.5; sin probar en placa.
- La CNN de imagen y MobileNet 96 (versión 1.1.0) guardan unas imágenes del entrenamiento para calibrar la cuantización.
- Extensión de App Inventor recompilada (motor con «frases»).

### Fase 6: varios centros y rol «director»

- Una instalación puede dar servicio a **varios centros** (ADR 0015). Cada centro tiene sus cuentas, grupos y proyectos y no ve nada de los demás: lo de otro centro responde 404, como si no existiera. Con un solo centro todo sigue como en la 1.0.
- Nuevo rol **Director/a**: gestiona los docentes de su centro, ve su panel y todos sus grupos y proyectos, habilita o deshabilita en su centro los módulos y exportadores que la administración tiene habilitados, fija la caducidad del centro y hace copias del centro para descargarlas. No instala ni quita módulos o exportadores.
- Administración: pestaña **Centros** (crear, renombrar, activar o desactivar, borrar si está vacío, cuotas), columna y selector de centro en las cuentas, *Cambiar el rol o el centro*, y selector de centro en el Panel.
- **Cuotas por centro**: espacio total del centro y cuota por defecto de sus proyectos.
- **Caducidad por centro**: cada centro puede fijar sus días; si no, valen los del servidor.
- **Copias de un centro**: solo sus filas y archivos (más los módulos instalados); se restauran con `copia restaurar` en una instalación vacía. No llevan contraseñas de administradores.
- El nombre de un proyecto es único dentro de su centro: dos centros pueden tener «Robots». Al entrar vale el proyecto cuya contraseña coincide.
- Un centro desactivado no deja entrar a nadie de él (también corta las sesiones abiertas).
- Toda la lógica de permisos en `permisos.py`; `tests/test_multicentro.py` recorre todas las rutas de la API con dos centros (y falla si aparece una ruta sin clasificar).
- Migración 0008: tabla `centros` y `centro_id` en cuentas, grupos y proyectos; lo existente pasa al «Centro por defecto».
- Arreglo: faltaba el nombre del destino «MicroPython» en los listados.

### Modelos de Espressif para ESP32-S3, ESP32-S31 y ESP32-P4 (experimentales)

- **«Detector de sonidos para placas»** (`audio_sonidos`): reconoce sonidos que no son voz con pocos ejemplos. Con 10 clases de sonidos reales acierta el 96,8 % (915 KB) o el 94,2 % (180 KB); la CNN de espectrograma, el 87 %.
- **ESP-NN** (`espnn`): proyectos de ESP-IDF con TensorFlow Lite Micro acelerado para los tres chips, con imagen y audio. No instala nada en el servidor.
- **ESP-DL** 0.2.0 (`espdl`): añade audio y ESP32-S31. **Arreglo**: con la 0.1.0 la placa se reiniciaba al cargar la red.
- Escucha continua con micrófono (avisa del comienzo y del final de cada sonido) y autocomprobación de la red al arrancar la placa.
- «Reconocedor de sonidos (espectrograma)» 1.1.0 guarda ejemplos para calibrar y se descarga también para estos destinos.
- Evaluación de ESP-SR, ESP-WHO y lo demás que se descartó, en el ADR 0016. Sin probar en placa.

### Fase 7: alemán, francés, italiano y portugués; manuales en inglés

- La interfaz, los módulos, los exportadores y las páginas del pie están en **alemán, francés, italiano y portugués**, además de castellano, inglés, catalán, euskera y gallego. Las descargas (bloques de TurboWarp y App Inventor, comentarios de los sketches, LEEME) salen en el idioma de quien descarga; hay una extensión `.aix` de App Inventor por cada uno de los nueve idiomas.
- Las traducciones están hechas con IA y **pendientes de revisión**: la web lo avisa en las páginas del pie y en el selector de idioma hasta que un idioma se marca como revisado.
- Herramienta **`herramientas/traducir.py`**: saca solo los textos nuevos o cambiados en castellano, comprueba los marcadores (`{n}`, `{{aix.x}}`, `[TEXTO]`) al importar, lleva el estado «pendiente de revisión» / «revisado» y crea idiomas nuevos. `tests/test_traducciones.py` la usa para comprobar que todo está traducido.
- Guía para los centros que quieran revisar un idioma o añadir otro: `docs/traducir.md` (y `docs/en/translating.md`).
- **Manuales en inglés** en `docs/en/`: manual del docente, guía del alumnado, actividades, instalación, administración y documentación técnica. Los manuales no se traducen a más idiomas.
- Coma decimal en los textos de las descargas en todos los idiomas salvo el inglés; la clase de fondo de los detectores de sonido se reconoce también en los idiomas nuevos.

## 1.0.0 (23 de diciembre de 2026)

Primera versión definitiva. Reúne la candidata 1.0.0rc1 y estas mejoras:

- Interfaz, algoritmos y exportadores en catalán, euskera y gallego (traducción con IA, con aviso). La lista de idiomas sale de los archivos de `locales/`; si falta un texto, se usa el castellano.
- Estilos elegibles en el pie: tema (como el sistema, claro u oscuro) y colores (monocromo o en color, con tonos pastel en paneles, iconos, enlaces y en cada paso del proyecto).
- «Mi perfil» del docente: idioma y estilo por defecto para sus sesiones y para el alumnado de sus grupos. Lo elegido en el pie de un navegador tiene prioridad.
- Pie con «Acerca de», «Términos de uso y privacidad», enlace a GitHub y copyright.
- Contraseñas de proyecto de al menos 8 caracteres y códigos de grupo nuevos de 8 caracteres. Las contraseñas y códigos que ya existen siguen valiendo.
- Los paneles de subida indican los formatos admitidos y el tamaño máximo.
- Las tablas se desplazan en horizontal en pantallas estrechas y mantienen visibles las acciones.
- Se retira la carpeta `fase0` (las pruebas de concepto siguen en la rama `fase0-pruebas-concepto`).
- Guía de prueba rápida en Windows ([docs/prueba-windows.md](docs/prueba-windows.md), en los cinco idiomas), para conocer la plataforma en un PC sin instalarla.
- La web fija los tipos MIME de `.js`, `.css`, `.json` y otros al arrancar: en algunos Windows el registro asocia `.js` a `text/plain` y la página salía en blanco.

## 1.0.0rc1 — candidata para el piloto (22 de diciembre de 2026)

Primera versión completa, para probarla en el aula antes de publicar la 1.0.

**Alumnado y docentes**

- Proyectos de textos, imágenes y sonidos. El alumnado entra con el nombre y la contraseña del proyecto, y puede crearlo con el código del grupo.
- Editor de clases y ejemplos: archivos, cámara con ráfaga, micrófono (un ejemplo por segundo), frases, .zip, papelera, mover ejemplos, duplicados descartados y cuota por proyecto.
- Instrucciones del docente en Markdown para cada proyecto.
- Diez algoritmos integrados, con ayuda «¿Cómo aprende?» y «Saber más...».
- Cola de entrenamientos compartida: estimación de tiempo calibrada, pausa, reanudación, cancelación y recuperación tras un reinicio.
- Registro de modelos con ficha: aciertos con ejemplos reservados, aciertos por clase y matriz de confusión.
- Pruebas con archivos, cámara y micrófono en vivo, o texto mientras se escribe. Se pueden comparar dos modelos.
- Descargas para TurboWarp, App Inventor, ESP32-S3, ESP32-P4, Arduino UNO R4, Python 3 y una página HTML única. Funcionan sin conexión e incluyen instrucciones y un resumen técnico del modelo.
- Panel de seguimiento para docentes y administración.
- Listados con búsqueda y paginación; botones de icono con título emergente; avisos de éxito y de error en todas las operaciones.

**Administración**

- Cuentas de docentes y administradores.
- Algoritmos y exportadores instalables desde .zip, con prueba automática y dependencias de pip.
- Perfiles de recursos y estado del servidor.
- Caducidad de proyectos (RGPD), copias de seguridad diarias y migración de SQLite a MySQL/MariaDB.

**Instalación**

- Paquete clásico (`instalacion/instalar.sh`): Apache con HTTPS y systemd, más `actualizar.sh`, `copia.sh` y `desinstalar.sh`.
- Paquete Docker: imágenes CPU, GPU y básica; Caddy y MariaDB opcional.

**Documentación**

- Manuales de instalación, manual del docente, guía del alumnado y tres actividades de aula.
- Documentación técnica con guías para crear algoritmos y exportadores, y ejemplos instalables.

**Pendiente para la 1.0.0**

- Piloto en el aula de informática y corrección de lo que salga.
- Pruebas en un servidor con systemd real y en placas físicas por parte del centro.
