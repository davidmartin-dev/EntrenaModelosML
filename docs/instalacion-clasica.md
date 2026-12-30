# Instalación clásica (Apache + systemd)

Para un servidor Debian o Ubuntu. Si ya tiene otras webs en Apache, un MySQL que administra otra persona o puertos ocupados, sigue también [Instalar en un servidor que ya está en uso](instalacion-servidor-existente.md). Antes de empezar, mira los [requisitos](instalacion.md#requisitos).

## Instalar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

El instalador pregunta lo necesario; cada pregunta trae un valor recomendado entre corchetes. Para no contestar nada:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

Al terminar enseña la dirección de la web y la contraseña del administrador (si la ha generado). **Cámbiala al entrar.**

Lo que hace, paso a paso:

1. Comprueba el sistema: distribución, Python 3.11 o más nuevo, memoria, disco, núcleos y GPU NVIDIA.
2. Instala los paquetes del sistema: Python, Apache, ffmpeg, MariaDB (si eliges MySQL y no hay) y certbot (si eliges Let's Encrypt).
3. Crea el usuario de sistema `entrenamodelosml` y estas carpetas:
   - `/opt/entrenamodelosml`: el programa y su entorno de Python (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` y el certificado HTTPS.
   - `/var/lib/entrenamodelosml`: los datos (proyectos, modelos, copias y registros).
4. Instala el programa en el entorno de Python. Si pides las redes, instala también TensorFlow para CPU, o para GPU si la hay.
5. Escribe `config.toml` con el **perfil de recursos** recomendado para el servidor. Por ejemplo, 16 GB y 4 núcleos dan el perfil «medio»: 2 trabajadores, 200 épocas como máximo y 500 MB por proyecto.
6. Crea la base de datos y el administrador, y descarga las redes preentrenadas (MobileNet y YAMNet).
7. Crea los servicios systemd y el sitio de Apache con HTTPS. Apache sirve la web y pasa `/api/` al servidor de Python, en `127.0.0.1:8000` (o el siguiente puerto libre). Los sitios de Apache que ya haya no se tocan.

Opciones (también como variables de entorno `EMML_*`):

| Opción | Qué hace |
|---|---|
| `--si` | No preguntar: usa lo indicado y, si falta algo, lo recomendado |
| `--bd sqlite\|mysql` | Base de datos. Por defecto, MySQL si ya hay un servidor MySQL o MariaDB; si no, SQLite |
| `--dominio NOMBRE` | Nombre con el que se entra desde el aula. Por defecto, el nombre del equipo |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (por defecto) vale para la red del centro: el navegador pide aceptarlo la primera vez. `letsencrypt` necesita un dominio público y los puertos 80 y 443 abiertos (con `--correo`) |
| `--certificado`, `--clave-certificado` | Usa un certificado que ya tiene el servidor (ruta completa de los dos archivos) |
| `--puerto-web N` | Puerto de la web. Por defecto, 443 (80 sin HTTPS) |
| `--puerto-interno N` | Puerto interno entre Apache y la plataforma. Por defecto, 8000 o el siguiente libre |
| `--redes si\|no` | Instala TensorFlow para las redes neuronales. Recomendado con 8 GB de RAM o más |
| `--gpu auto\|si\|no` | Usa la GPU NVIDIA si la hay |
| `--admin USUARIO` | Primer administrador. La contraseña se toma de `EMML_CLAVE_ADMIN`; si no está, se pregunta (o se genera con `--si`) |
| `--sin-pesos` | No descarga las redes preentrenadas (se descargan la primera vez que se usan) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | Datos de MySQL. Si el servidor es `localhost`, el instalador crea la base y el usuario |
| `--mysql-existente` | Usa una base de datos y un usuario ya creados, sin necesitar el root de MySQL |
| `--mysql-prefijo TEXTO` | Pone ese texto delante del nombre de cada tabla, para compartir la base de datos (por ejemplo, `ml_`) |

El instalador se puede volver a ejecutar: conserva `config.toml`, los datos y la base de datos. Su registro queda en `/var/log/entrenamodelosml-instalacion.log`; solo lo puede leer root, porque puede llevar la contraseña generada.

**Certificado autofirmado:** vale para `NOMBRE`, `localhost` y las IP del servidor, y dura 10 años. Para que no salga el aviso, instala `/etc/entrenamodelosml/tls/certificado.pem` como certificado de confianza en los equipos del aula. También puedes poner el certificado del centro en esa ruta, con su clave en `clave.pem`.

## Uso diario

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # ver los entrenamientos
sudo systemctl restart entrenamodelosml-trabajador     # tras cambiar los trabajadores en el panel
```

## Copias de seguridad

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # crear (con la plataforma en marcha)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # crear y llevarla a un disco
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- Las copias se guardan en `/var/lib/entrenamodelosml/copias`. Llevan la base de datos y todos los archivos, y sirven para SQLite y MySQL.
- **Restaurar borra lo que haya ahora:** pide confirmación, para los servicios y los vuelve a arrancar.
- La copia diaria automática se activa en el panel (Administración → Copias).

## Actualizar

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Si `git pull` responde «You are not currently on a branch», el código está en una versión concreta. Elige la nueva por su etiqueta, por ejemplo `git fetch --tags && git checkout v2.1.0`, y ejecuta después `actualizar.sh`.

Esto hace, en orden:

1. una copia de seguridad (`--sin-copia` para saltarla);
2. para los servicios y copia el programa nuevo;
3. actualiza las dependencias de Python (mantiene TensorFlow si estaba) y el esquema de la base de datos;
4. vuelve a arrancar.

No toca `config.toml`, los datos ni el sitio de Apache. Si algo falla, vuelve a arrancar los servicios.

## Desinstalar

```bash
sudo ./instalacion/desinstalar.sh             # quita programa, servicios y sitio; conserva datos y configuración
sudo ./instalacion/desinstalar.sh --purgar    # además BORRA datos, copias, configuración, tablas de la base de datos y usuario
```

Sin `--purgar`, volver a ejecutar `instalar.sh` recupera la plataforma con todos sus datos.

## Pasar de SQLite a MySQL más adelante

En Administración → Base de datos se copia todo a MySQL. Después se pone en `config.toml` la línea que enseña el panel y se reinician los servicios. Ver [administracion.md](administracion.md).

## Abrir la plataforma fuera del centro

Primero lee [Abrir la plataforma fuera del centro](instalacion.md#abrir-la-plataforma-fuera-del-centro-nat-y-https). Después, con el dominio público apuntando al router y los puertos 80 y 443 redirigidos al servidor:

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

El instalador pide el certificado con certbot y deja Apache con redirección a HTTPS. El certificado se renueva solo con el temporizador `certbot.timer`; puedes comprobarlo con `sudo certbot renew --dry-run`.

Si la plataforma ya estaba instalada con el certificado autofirmado, puedes volver a ejecutar el instalador con esas opciones: conserva los datos y la configuración.

### Permitir solo algunas direcciones IP

Si la plataforma solo se usa desde el centro, o desde el centro y algún otro sitio conocido, se puede cerrar al resto de Internet. En `/etc/apache2/sites-available/entrenamodelosml.conf`, dentro del `<VirtualHost>` que tiene `DocumentRoot`, añade antes de `</VirtualHost>`:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Cambia las direcciones por la red del centro y por las IP públicas que quieras dejar entrar, y aplica el cambio:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

Desde cualquier otra dirección, Apache contesta «Forbidden» (403). `actualizar.sh` no toca este archivo, pero `instalar.sh` lo vuelve a escribir: si lo ejecutas otra vez, repite el cambio.

## Problemas frecuentes

| Qué pasa | Qué hacer |
| --- | --- |
| El navegador no deja usar la cámara ni el micrófono | Entra por `https://`, no por `http://`. Con el certificado autofirmado, acepta el aviso la primera vez o instala `/etc/entrenamodelosml/tls/certificado.pem` como certificado de confianza en los equipos |
| «La plataforma todavía no responde» al final de la instalación | `sudo journalctl -u entrenamodelosml-web -n 50`. Si dice que el puerto 8000 está ocupado, otro programa lo usa: vuelve a ejecutar `instalar.sh` y elegirá otro (ver [puertos ocupados](instalacion-servidor-existente.md#caso-3-puertos-ocupados)) |
| Apache da «503 Service Unavailable» | El servicio web está parado: `sudo systemctl restart entrenamodelosml-web` y mira su registro |
| Un entrenamiento se queda «en cola» | `sudo systemctl status entrenamodelosml-trabajador`. El panel de administración (pestaña *Servidor*) enseña si los trabajadores dan señales |
| He cambiado los trabajadores en el panel y no cambia nada | `sudo systemctl restart entrenamodelosml-trabajador` |
| Error 413 al importar un .zip grande | El límite de Apache es 1 GB (`LimitRequestBody` en el sitio). La plataforma aplica además la cuota del proyecto |
| pip falla con `CERTIFICATE_VERIFY_FAILED` | La red del centro inspecciona HTTPS. Copia su certificado a `/usr/local/share/ca-certificates/`, ejecuta `sudo update-ca-certificates` y repite con `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` no consigue el certificado | El dominio debe apuntar a la IP pública del centro y el router debe pasar el puerto 80 al servidor. Prueba desde fuera del centro (por ejemplo, con datos del móvil) que `http://ml.micentro.es` llega |
| No hay sitio en el disco | Los datos están en `/var/lib/entrenamodelosml`. Revisa las copias antiguas (`copias/`) y la caducidad de proyectos en el panel |
| He olvidado la contraseña del administrador | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` crea otro administrador; con él puedes cambiar la contraseña del primero |

Registros:

- La plataforma escribe en el diario de systemd (`journalctl -u entrenamodelosml-web` y `-u entrenamodelosml-trabajador`) y en `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. La actividad de los usuarios va aparte, en `registros/auditoria-AAAA-MM.log` (ver [Auditoría](administracion.md#auditoría)).
- La instalación queda en `/var/log/entrenamodelosml-instalacion.log`.
- Apache escribe en `/var/log/apache2/entrenamodelosml-*.log`.
