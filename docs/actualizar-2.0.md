# Actualizar a la 2.0 y a la 2.1

Si ya tienes la 2.1.1, ve directamente a [Desde la 2.1.1 a la 2.1.2](#desde-la-211-a-la-212). Si tienes la 2.1.0, a [Desde la 2.1.0 a la 2.1.2](#desde-la-210-a-la-212). Si tienes la 2.0, a [Desde la 2.0 a la 2.1](#desde-la-20-a-la-21). El resto de la guía es para quien viene de la 1.0, que puede pasar a la 2.1 de una vez.

La 2.0 se instala encima de la 1.0 sin perder nada: cuentas, contraseñas, grupos, proyectos, ejemplos, modelos y descargas siguen igual. La base de datos se actualiza sola. Esta guía dice qué cambia, cómo actualizar y cómo volver atrás si hiciera falta.

## Qué trae la 2.0

- **Proyectos de números** (sensores), con cuatro algoritmos nuevos: árbol de decisión, bosque aleatorio, vecinos más cercanos y red neuronal pequeña. Vienen habilitados.
- **Descargas nuevas:** MicroPython (ESP32 y Raspberry Pi Pico) y código C a medida para las placas, más pequeño y rápido.
- **Varios centros** en el mismo servidor, con el rol **director/a**. Con un solo centro todo sigue como en la 1.0 (ver [multicentro.md](multicentro.md)).
- **Nueve idiomas** en la interfaz y en las descargas: llegan el alemán, el francés, el italiano y el portugués. Los manuales, en castellano y en inglés.
- **Auditoría:** un registro de la actividad de los usuarios, con filtros, para la administración y la dirección (ver [administracion.md](administracion.md#auditoría)).
- **Servidores que ya están en uso:** el instalador respeta las otras webs de Apache y admite un prefijo en las tablas (ver [instalacion-servidor-existente.md](instalacion-servidor-existente.md)).
- **Módulos experimentales** opcionales («Entiende frases», «Detector de sonidos para placas», ESP-NN y ESP-DL). No se instalan solos: ver [administracion.md](administracion.md#módulos).

La lista completa está en el [CHANGELOG](../CHANGELOG.md).

Los requisitos no cambian: el mismo sistema, la misma memoria y las mismas dependencias de Python.

## Antes de actualizar

1. Avisa al profesorado: la plataforma se para uno o dos minutos. Mejor fuera del horario de clase y sin entrenamientos en marcha (*Panel → Cola*).
2. Haz una copia de seguridad y guárdala fuera del servidor. `actualizar.sh` hace otra por su cuenta, pero conviene tener una a mano:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # instalación clásica
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Actualizar

**Instalación clásica** (desde la carpeta donde descargaste el código):

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker:**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

Al arrancar, la base de datos pasa por dos migraciones:

- la 0007 añade las columnas de los proyectos de números;
- la 0008 crea la tabla de centros y lleva todas las cuentas, grupos y proyectos a un centro llamado **«Centro por defecto»**.

Entra como administrador y comprueba la versión en *Administración → Servidor* (2.1.2).

## Desde la 2.1.1 a la 2.1.2

Desde la carpeta del código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde la carpeta docker/
```

No hay migraciones de la base de datos, `config.toml` sigue valiendo y los modelos ya entrenados también. Después:

1. Recarga la página en cada navegador con Ctrl + F5. Si no, puede que falten los iconos o que se vea algún texto como «recursos.numeros_n» hasta que el navegador renueve los archivos.
2. **Solo si usas ESP-DL**, sube `espdl-0.2.1.zip` en *Administración → Módulos* con *Sustituir si ya está instalado* marcado, y pulsa el botón de instalar sus paquetes si no pudiste hacerlo con la 0.2.0. Los demás módulos no cambian.

Para volver a la 2.1.1: `git checkout v2.1.1` y la misma orden de actualizar. La base de datos es la misma.

## Desde la 2.1.0 a la 2.1.2

**Antes, revisa la caducidad de cada centro** en *Mi centro → Caducidad y cuotas* (lo ve la dirección). Hasta la 2.1.0 no se aplicaba si la de la instalación estaba desactivada, que es lo inicial. Desde la 2.1.1 sí, y en el primer minuto después de actualizar se archivan los proyectos sin uso y **se borran del todo los que llevaban archivados más días de los fijados**. Para ver antes la lista, sin cambiar nada:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # instalación clásica
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, desde la carpeta docker/
```

Si no quieres que se borre nada, pon 0 en los días de borrado del centro.

Después, desde la carpeta del código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde la carpeta docker/
```

No hay migraciones de la base de datos, `config.toml` sigue valiendo y solo hay que volver a instalar un módulo, ESP-DL, si lo usas (ver el apartado anterior). `actualizar.sh` puede instalar una versión más nueva de FastAPI, así que el servidor necesita internet. Recarga la página en cada navegador con Ctrl + F5.

Para volver a la 2.1.0: `git checkout v2.1.0` y la misma orden de actualizar. La base de datos es la misma, pero los proyectos que haya borrado la caducidad solo vuelven con la copia previa.

## Desde la 2.0 a la 2.1

Revisa antes la caducidad de los centros, como se explica en el apartado anterior.

La orden es la misma, desde la carpeta del código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde la carpeta docker/
```

No hay migraciones de la base de datos ni cambios en `config.toml`, y los modelos ya entrenados siguen valiendo. Después:

1. Recarga la página en cada navegador con Ctrl + F5 si no ves los botones nuevos.
2. Para llevar modelos a las placas, instala en *Administración → Módulos* los .zip de la versión, sin descomprimir (ver [los módulos experimentales](../modulos-experimentales/README.md)). Para registrar datos con las placas no hace falta ninguno. Instala solo los que vayas a usar:

| Placa | Módulos |
| --- | --- |
| micro:bit V2, sin kit | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, palabras propias | `audio_palabras` (necesita TensorFlow) y `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Kit de Arduino UNO R4 WiFi | `numeros_kit_arduino` y `kit_arduino` |
| Kit de micro:bit V2 | `numeros_kit_microbit` y `kit_microbit` |

Si probaste alguno antes de la versión final, instala encima el .zip de la 2.1.2.

Para volver a la 2.0: `git checkout v2.0.1` y `sudo ./instalacion/actualizar.sh`. La base de datos es la misma. Borra antes los módulos que hayas instalado de la tabla, porque necesitan la 2.1.

## Desde una versión de prueba

Para pasar de la 2.0.0rc1, la rc2 o la rc3 a la 2.1.2, desde la carpeta del código:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalación clásica
docker compose up -d --build              # Docker, desde la carpeta docker/
```

`git pull` no sirve si el código está en una etiqueta («You are not currently on a branch»). Los datos y `config.toml` se conservan. No hay migraciones nuevas.

`actualizar.sh` no toca Apache. Si al instalar la rc1 dejó de verse otra web del servidor, sigue la tabla de problemas de [instalacion-servidor-existente.md](instalacion-servidor-existente.md#problemas-frecuentes).

## Después de actualizar

1. **Pon nombre al centro:** *Administración → Centros*, lápiz en «Centro por defecto». El nombre solo lo ven la administración y la dirección.
2. Si el servidor va a dar servicio a **otros centros**, créalos y dales una cuenta de dirección (ver [multicentro.md](multicentro.md)). Si no, no hay que hacer nada más: un solo centro funciona igual que en la 1.0.
3. Revisa en *Administración → Módulos* que los algoritmos de números están habilitados (vienen así) y, si quieres, instala módulos experimentales.
4. La 2.0 **registra la actividad de los usuarios** con su dirección IP (ver [Auditoría](administracion.md#auditoría)). Se guarda un año; para otro plazo, añade a `config.toml` `[auditoria]` y `conservar_meses`. Si habías cambiado la página de *Términos y privacidad* (`locales/paginas/terminos.*.md`), añade el apartado «Registro de actividad».
5. Opcional: en *Mi perfil*, cada docente puede elegir uno de los idiomas nuevos.

Los modelos entrenados con la 1.0 se siguen probando y descargando, también en los idiomas nuevos. No hace falta volver a entrenarlos.

## Copias de la 1.0

Una copia hecha con la 1.0 se puede restaurar en una 2.0 vacía (`copia.sh restaurar`, o `entrenamodelosml copia restaurar` en Docker). Todo lo que trae pasa al «Centro por defecto». Al revés no: una copia de la 2.0 no se restaura en la 1.0.

## Volver a la 1.0

Si algo fuera mal, se vuelve a la 1.0 con la copia de antes de actualizar. `actualizar.sh` la guarda en `/var/lib/entrenamodelosml/copias` con la fecha y la hora de la actualización. La base de datos de la 2.0 no sirve para la 1.0, así que hay que empezar con una base de datos vacía:

1. Vuelve al código de la 1.0: `git checkout v1.0.0`.
2. Aparta la base de datos de la 2.0:
   - SQLite: para los servicios y renombra `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` (y los archivos `-wal` y `-shm`, si los hay);
   - MySQL o MariaDB: crea una base de datos nueva vacía y cámbiala en `config.toml`.
3. Instala la 1.0 encima (`sudo ./instalacion/actualizar.sh --sin-copia`) y restaura la copia previa: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Lo que se hizo con la 2.0 después de actualizar (proyectos de números, otros centros) se pierde al volver.

## Cómo se ha probado

Con una instalación de la 1.0.0 con datos (administración, una docente, un grupo, un proyecto de textos con un modelo entrenado), actualizada a la 2.0 con SQLite:

- entran la administración, la docente y el alumnado con sus contraseñas de la 1.0;
- todo queda en el «Centro por defecto» y los algoritmos nuevos aparecen habilitados;
- el modelo de la 1.0 se prueba y se descarga para TurboWarp, HTML, Python y MicroPython (en alemán);
- se crean proyectos de números y se vuelve a entrenar;
- una copia de la 1.0 se restaura en una 2.0 vacía, y la vuelta a la 1.0 con la copia previa funciona.

Con MySQL 8.0 y MariaDB 10.11 se ha probado el paso de la base de datos de la 1.0.0 a la 2.0.0 con los mismos datos: contraseñas, «Centro por defecto», el modelo de la 1.0, entrenamientos y proyectos de números.

De la 2.0.1 a la 2.1.0, con SQLite y los mismos pasos que hace `actualizar.sh`: los modelos de textos y de números de la 2.0 dan las mismas respuestas y se descargan igual, los .zip de los módulos se instalan y, al volver a la 2.0.1, todo sigue funcionando.

De la 2.1.0 a la 2.1.1 y vuelta, con `actualizar.sh` y MariaDB en Ubuntu 26.04 y con Docker y SQLite, en los dos casos sin TensorFlow: un modelo de textos da las mismas respuestas, se vuelve a entrenar en cada versión y la caducidad de un centro archiva y borra justo lo que decía `caducidad --revisar`.

De la 2.1.1 a la 2.1.2 y vuelta, con MariaDB: con `actualizar.sh` en Ubuntu 26.04 y con las imágenes de Docker, en los dos casos sin TensorFlow. El modelo de textos da las mismas respuestas y se vuelve a entrenar en cada versión.

Sin probar: la actualización con GPU, y con Docker y MySQL.
