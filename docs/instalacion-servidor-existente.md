# Instalar en un servidor que ya está en uso

*English: [en/installation-existing-server.md](en/installation-existing-server.md).*

Esta guía es para un equipo que ya tiene otros servicios: una web en Apache, un MySQL que administra otra persona, Icecast en el puerto 8000... Completa la [instalación clásica](instalacion-clasica.md). El instalador no cambia los sitios de Apache que haya, ni otras bases de datos, ni los programas que ocupan puertos.

| Tu caso | Ve a |
|---|---|
| Apache ya sirve una web, **sin HTTPS** | [Caso 1](#caso-1-apache-ya-existe-sin-https) |
| Apache ya sirve una web, **con HTTPS** | [Caso 2](#caso-2-apache-ya-existe-con-https) |
| Otro programa usa el puerto 8000 (Icecast...), el 80 o el 443 | [Caso 3](#caso-3-puertos-ocupados) |
| MySQL sin acceso a root, solo con una base de datos ya creada | [Caso 4](#caso-4-mysql-sin-root-con-una-base-de-datos-ya-creada) |

Los casos se pueden juntar: las opciones se suman en la misma orden. Hay un [ejemplo con todo](#ejemplo-todo-a-la-vez).

## Antes de empezar: mira qué hay

```bash
sudo ss -ltnp                 # puertos abiertos y qué programa usa cada uno
sudo apache2ctl -S            # sitios de Apache, con su nombre, su puerto y su archivo
sudo apache2ctl configtest    # debe decir «Syntax OK»
```

En la salida de `ss`, fíjate en los puertos `:80`, `:443`, `:8000` y `:3306` (MySQL).

Guarda una copia de la configuración de Apache antes de tocar nada:

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## Caso 1: Apache ya existe, sin HTTPS

La web que ya hay sigue en `http://` y la plataforma se añade en `https://`, en el puerto 443, que está libre. Hace falta HTTPS porque sin él el navegador no deja usar la cámara ni el micrófono.

1. Comprueba que nadie usa el 443. Esta orden no debe enseñar ninguna línea, aparte de la cabecera:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Elige el nombre con el que se entrará. Puede ser el del propio servidor (`aula.centro.lan`) o uno nuevo (`ml.centro.lan`). Un nombre nuevo tiene que estar en el DNS del centro o en el archivo `hosts` de cada equipo.

3. Instala:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   Verás «Apache ya sirve otros sitios, que no se tocan», con su lista.

4. Comprueba las dos webs: `http://aula.centro.lan/` es la de siempre y `https://aula.centro.lan/` es la plataforma.

Qué cambia en Apache:

- Se añade `sites-available/entrenamodelosml.conf` y se activa.
- Se activan los módulos `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` y `ssl`. Si la otra web tiene archivos `.htaccess` con reglas de `rewrite` que antes no hacían nada, ahora se aplicarán.
- Apache se recarga sin cortar las conexiones. Si no acepta la configuración nueva, el instalador la quita y se detiene.

Con un nombre nuevo, `http://ml.centro.lan/` lleva solo a `https://`. Con el nombre que ya usaba la otra web no hay redirección, porque `http://` sigue siendo suyo: reparte la dirección completa, con `https://`.

Si el servidor tiene un dominio público y quieres un certificado de Let's Encrypt, usa un nombre que no tenga otro sitio: `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## Caso 2: Apache ya existe, con HTTPS

El puerto 443 ya es de Apache, y Apache puede servir varias webs en él si cada una tiene su nombre. Hay dos opciones.

### Opción A: un nombre propio (recomendada)

1. Crea en el DNS un nombre para la plataforma, por ejemplo `ml.micentro.es`, que apunte al mismo servidor.
2. Elige el certificado:

   - **El que ya tienes**, si vale también para ese nombre (por ejemplo, si es para `*.micentro.es`). Para ver sus archivos y sus nombres:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Uno nuevo de Let's Encrypt**, si el servidor se ve desde internet:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Autofirmado**, para la red del centro: `--https autofirmado`. El navegador avisará la primera vez.

3. Entra en `https://ml.micentro.es/` y comprueba que la web de siempre sigue en su dirección.

### Opción B: el mismo nombre, en otro puerto

Si no puedes crear nombres en el DNS, la plataforma puede ir en el mismo nombre con otro puerto, y con el mismo certificado:

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

Se entra en `https://www.micentro.es:8443/`. La cámara y el micrófono funcionan igual que en el 443.

- Si hay cortafuegos, abre el puerto: `sudo ufw allow 8443/tcp`. Si se entra desde fuera, redirígelo también en el router.
- El certificado se usa desde su sitio, sin copiarlo. Cuando se renueve, Apache tiene que recargarse; certbot ya lo hace si se usó con Apache.

Si no indicas `--puerto-web` y el nombre ya lo usa otro sitio, el instalador propone el primer puerto libre a partir del 8443.

La plataforma no se puede instalar en una subcarpeta (`https://www.micentro.es/ml/`): necesita un nombre o un puerto propios.

## Caso 3: puertos ocupados

### El 8000, en el servidor

No tienes que hacer nada. El 8000 es el puerto interno entre Apache y la plataforma, y no se ve desde fuera. Si está ocupado, el instalador busca el siguiente libre y lo dice:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Para elegirlo tú, añade `--puerto-interno 8010`.

Si el otro programa llegó después y la plataforma ha dejado de arrancar («El puerto 8000 ya lo usa otro programa» en `sudo journalctl -u entrenamodelosml-web -n 20`), vuelve a ejecutar `instalar.sh` con las mismas opciones. Cambia el puerto en el servicio y en Apache, y conserva los datos y la configuración.

### El 8000, en un equipo de pruebas o desarrollo

Al arrancar a mano, la plataforma dice qué puerto puedes usar:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # y abre http://localhost:8001
```

Para saber quién lo usa: `sudo ss -ltnp 'sport = :8000'`.

### El 80 o el 443, con otro servidor web

Si los usa un programa que no es Apache (nginx, Caddy, un contenedor), el instalador se detiene antes de cambiar nada y dice cuál es. Puedes:

- parar ese programa, si ya no hace falta: `sudo systemctl disable --now nginx`;
- usar el [paquete Docker](instalacion-docker.md) con otros puertos: `EMML_PUERTO_HTTP=8080` y `EMML_PUERTO_HTTPS=8443` en `.env`.

## Caso 4: MySQL sin root, con una base de datos ya creada

1. Pide a quien administra MySQL estos datos: servidor (y puerto, si no es el 3306), nombre de la base de datos, usuario y contraseña. El usuario necesita estos permisos **sobre esa base de datos**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Elige un **prefijo** si la base de datos se comparte con otras aplicaciones. Va delante del nombre de todas las tablas: con `ml_`, la tabla `usuarios` se llama `ml_usuarios`. Vale de 1 a 20 letras minúsculas, números o `_`, empezando por letra. La plataforma no crea vistas, así que con las tablas basta.

3. Instala. Con la contraseña en una variable no queda en la lista de procesos:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # escribe la contraseña y pulsa Intro
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Con otro servidor u otro puerto: `--mysql-servidor bd.centro.lan:3307`. Si ejecutas `sudo ./instalacion/instalar.sh` sin opciones, el instalador también pregunta estos datos.

4. Antes de guardar la configuración, el instalador comprueba la conexión y los permisos con dos tablas de prueba, que borra después. Si algo falla, dice qué es y puedes repetir la orden.

Queda así en `/etc/entrenamodelosml/config.toml`:

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

Si editas la `url` a mano, los signos especiales de la contraseña van codificados: `@` es `%40`, `/` es `%2F`, `:` es `%3A`, `#` es `%23` y `%` es `%25`.

### Comprobar la base de datos

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Mensaje | Qué hacer |
|---|---|
| `Access denied for user` | El usuario, la contraseña o el equipo desde el que se conecta no son los que tiene MySQL |
| `... command denied to user` | Falta un permiso de la lista de arriba |
| `Can't connect to MySQL server` | El servidor o el puerto no son esos, MySQL está parado o no acepta conexiones de red |
| `ya hay tablas de otra aplicación con los mismos nombres` | Pon un prefijo, o uno distinto. No se ha tocado ninguna tabla |

### Con Docker

En `docker/.env`, sin `--profile mysql`:

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Dentro de un contenedor, `localhost` es el propio contenedor: escribe el nombre o la IP del servidor de MySQL.

### Si la plataforma ya funciona con SQLite

En Administración → Base de datos, escribe los datos y el prefijo, prueba la conexión y migra. Después pon en `config.toml` las líneas que enseña el panel y reinicia los servicios.

### Cambiar el prefijo más adelante

Si solo cambias `prefijo` en `config.toml`, la plataforma arranca con tablas nuevas y vacías. Las copias de seguridad no guardan el prefijo, así que sirven para pasar los datos:

1. Crea una copia: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Cambia `prefijo` en `config.toml`.
3. Restáurala: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Las tablas con el prefijo anterior se quedan en la base de datos. Bórralas cuando hayas comprobado que todo funciona.

### Al desinstalar

`desinstalar.sh --purgar` borra solo las tablas de la plataforma. La base de datos entera solo se borra si la creó el instalador y no queda ninguna otra tabla dentro.

## Ejemplo: todo a la vez

Un servidor con la web del centro en `https://www.micentro.es`, Icecast en el 8000 y una base de datos `colegio` compartida. La plataforma va en `https://ml.micentro.es`:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

El puerto interno (8001) lo elige el instalador.

## Problemas frecuentes

| Qué pasa | Qué hacer |
|---|---|
| Instalé la 2.0.0rc1 o una versión anterior y la web que había ha dejado de verse | Aquellas versiones desactivaban el sitio por defecto de Apache. Vuelve a activarlo: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Después ejecuta el `instalar.sh` nuevo |
| Al entrar sale la otra web | Entra con el nombre de la plataforma, no con la IP. Mira en `sudo apache2ctl -S` qué sitio atiende ese nombre. Un sitio definido con una IP (`<VirtualHost 192.168.1.5:443>`) tiene preferencia sobre los de `*:443`: cámbialo por `*:443` |
| El nombre no se encuentra | Falta en el DNS del centro. Para probar, añade `192.168.1.50 ml.centro.lan` al archivo `hosts` de tu equipo |
| «la configuración actual de Apache tiene errores» | Son de antes de instalar. Corrígelos hasta que `sudo apache2ctl configtest` diga «Syntax OK» |
| «no son pareja» al indicar un certificado | El certificado y la clave son de parejas distintas, o la clave tiene contraseña |

Para quitar la plataforma y dejar Apache como estaba: `sudo ./instalacion/desinstalar.sh`. Los demás sitios siguen activos.

## Qué se ha probado

En contenedores con Ubuntu 26.04, Apache 2.4.66, Icecast en el puerto 8000 y MariaDB con una base de datos `latin1` compartida: los casos 1 a 4, repetir la instalación, actualizar y desinstalar. La base de datos con prefijo, también con MySQL 8.4. No se ha probado Let's Encrypt junto a otros sitios, porque hace falta un dominio público.
