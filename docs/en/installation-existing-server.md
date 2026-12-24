# Installing on a server already in use

> English version of [instalacion-servidor-existente.md](../instalacion-servidor-existente.md). If the two differ, the Spanish version is the reference. The installer's questions and messages are in Spanish.

This guide is for a computer that already runs other services: a website on Apache, a MySQL server managed by someone else, Icecast on port 8000... It completes the [classic installation](installation-classic.md). The installer doesn't change existing Apache sites, other databases or the programs that are using ports.

| Your case | Go to |
|---|---|
| Apache already serves a website, **without HTTPS** | [Case 1](#case-1-apache-already-exists-without-https) |
| Apache already serves a website, **with HTTPS** | [Case 2](#case-2-apache-already-exists-with-https) |
| Another program uses port 8000 (Icecast...), 80 or 443 | [Case 3](#case-3-ports-in-use) |
| MySQL without root access, only a database already created | [Case 4](#case-4-mysql-without-root-with-a-database-already-created) |

Cases can be combined: put all the options in the same command. There is an [example with everything](#example-everything-at-once).

## Before you start: see what is there

```bash
sudo ss -ltnp                 # open ports and the program using each one
sudo apache2ctl -S            # Apache sites, with their name, port and file
sudo apache2ctl configtest    # must say "Syntax OK"
```

In the `ss` output, look at ports `:80`, `:443`, `:8000` and `:3306` (MySQL).

Keep a copy of the Apache configuration before touching anything:

```bash
sudo cp -a /etc/apache2 /root/apache2-copy-$(date +%F)
```

## Case 1: Apache already exists, without HTTPS

The existing website stays on `http://` and the platform is added on `https://`, on port 443, which is free. HTTPS is needed because without it the browser won't allow the camera or the microphone.

1. Check that nobody is using 443. This command must show no lines apart from the header:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Choose the name people will use. It can be the server's own name (`aula.school.lan`) or a new one (`ml.school.lan`). A new name must be in the school's DNS or in the `hosts` file of each computer.

3. Install:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.school.lan --https autofirmado
   ```

   You will see "Apache ya sirve otros sitios, que no se tocan" (Apache already serves other sites, which are left alone), with the list.

4. Check both websites: `http://aula.school.lan/` is the usual one and `https://aula.school.lan/` is the platform.

What changes in Apache:

- `sites-available/entrenamodelosml.conf` is added and enabled.
- The modules `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` and `ssl` are enabled. If the other website has `.htaccess` files with `rewrite` rules that did nothing before, they will now apply.
- Apache is reloaded without cutting connections. If it doesn't accept the new configuration, the installer removes it and stops.

With a new name, `http://ml.school.lan/` goes to `https://` by itself. With the name the other website already used there is no redirect, because `http://` still belongs to it: give out the full address, with `https://`.

If the server has a public domain and you want a Let's Encrypt certificate, use a name no other site has: `--dominio ml.myschool.org --https letsencrypt --correo ict@myschool.org`.

## Case 2: Apache already exists, with HTTPS

Port 443 already belongs to Apache, and Apache can serve several websites on it if each has its own name. There are two options.

### Option A: its own name (recommended)

1. Create a DNS name for the platform, for example `ml.myschool.org`, pointing to the same server.
2. Choose the certificate:

   - **The one you already have**, if it is also valid for that name (for example, if it is for `*.myschool.org`). To see its files and names:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /path/to/certificate.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.myschool.org \
       --certificado /etc/ssl/myschool/fullchain.pem \
       --clave-certificado /etc/ssl/myschool/key.pem
     ```

   - **A new one from Let's Encrypt**, if the server can be reached from the internet:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.myschool.org --https letsencrypt --correo ict@myschool.org
     ```

   - **Self-signed**, for the school network: `--https autofirmado`. The browser will warn the first time.

3. Open `https://ml.myschool.org/` and check that the usual website is still at its address.

### Option B: the same name, on another port

If you can't create DNS names, the platform can use the same name on another port, with the same certificate:

```bash
sudo ./instalacion/instalar.sh --dominio www.myschool.org --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.myschool.org/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.myschool.org/privkey.pem
```

People connect to `https://www.myschool.org:8443/`. The camera and the microphone work just as on 443.

- If there is a firewall, open the port: `sudo ufw allow 8443/tcp`. If people connect from outside, forward it in the router too.
- The certificate is used from where it is, without copying it. When it is renewed, Apache has to be reloaded; certbot already does it if it was used with Apache.

If you don't give `--puerto-web` and another site already uses the name, the installer proposes the first free port from 8443 on.

The platform can't be installed in a subfolder (`https://www.myschool.org/ml/`): it needs a name or a port of its own.

## Case 3: ports in use

### 8000, on the server

You don't have to do anything. 8000 is the internal port between Apache and the platform, and can't be seen from outside. If it is in use, the installer finds the next free one and says so:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

To choose it yourself, add `--puerto-interno 8010`.

If the other program came later and the platform no longer starts ("El puerto 8000 ya lo usa otro programa" in `sudo journalctl -u entrenamodelosml-web -n 20`), run `instalar.sh` again with the same options. It changes the port in the service and in Apache, and keeps the data and the configuration.

### 8000, on a test or development computer

When started by hand, the platform says which port you can use:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # and open http://localhost:8001
```

To find out who is using it: `sudo ss -ltnp 'sport = :8000'`.

### 80 or 443, with another web server

If they are used by a program other than Apache (nginx, Caddy, a container), the installer stops before changing anything and says which one it is. You can:

- stop that program, if it is no longer needed: `sudo systemctl disable --now nginx`;
- use the [Docker package](installation-docker.md) with other ports: `EMML_PUERTO_HTTP=8080` and `EMML_PUERTO_HTTPS=8443` in `.env`.

## Case 4: MySQL without root, with a database already created

1. Ask whoever manages MySQL for: the server (and port, if it isn't 3306), database name, user and password. The user needs these permissions **on that database**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON school.* TO 'aula'@'localhost';
   ```

2. Choose a **prefix** if the database is shared with other applications. It goes in front of every table name: with `ml_`, the `usuarios` table is called `ml_usuarios`. It can have 1 to 20 lowercase letters, numbers or `_`, starting with a letter. The platform creates no views, so tables are all there is.

3. Install. With the password in a variable, it doesn't show in the process list:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # type the password and press Enter
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base school --mysql-usuario aula --mysql-prefijo ml_
   ```

   With another server or port: `--mysql-servidor db.school.lan:3307`. If you run `sudo ./instalacion/instalar.sh` without options, the installer also asks for these details.

4. Before saving the configuration, the installer checks the connection and the permissions with two test tables, which it then deletes. If something fails, it says what, and you can repeat the command.

`/etc/entrenamodelosml/config.toml` ends up like this:

```toml
[base_datos]
url = "mysql+pymysql://aula:PASSWORD@localhost/school?charset=utf8mb4"
prefijo = "ml_"
```

If you edit the `url` by hand, special characters in the password must be encoded: `@` is `%40`, `/` is `%2F`, `:` is `%3A`, `#` is `%23` and `%` is `%25`.

### Checking the database

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Message | What to do |
|---|---|
| `Access denied for user` | The user, the password or the computer you connect from are not the ones MySQL has |
| `... command denied to user` | A permission from the list above is missing |
| `Can't connect to MySQL server` | The server or port are wrong, MySQL is stopped or it doesn't accept network connections |
| `ya hay tablas de otra aplicación con los mismos nombres` (another application has tables with the same names) | Use a prefix, or a different one. No table has been touched |

### With Docker

In `docker/.env`, without `--profile mysql`:

```bash
EMML_BD_URL=mysql+pymysql://aula:PASSWORD@db.school.lan:3306/school?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Inside a container, `localhost` is the container itself: write the name or IP of the MySQL server.

### If the platform already runs with SQLite

In Administration → Database, enter the details and the prefix, test the connection and migrate. Then put the lines shown by the panel in `config.toml` and restart the services.

### Changing the prefix later

If you only change `prefijo` in `config.toml`, the platform starts with new, empty tables. Backups don't store the prefix, so they can move the data:

1. Create a backup: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Change `prefijo` in `config.toml`.
3. Restore it: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-YYYYMMDD-HHMMSS.zip`.

The tables with the old prefix stay in the database. Delete them once you have checked that everything works.

### When uninstalling

`desinstalar.sh --purgar` deletes only the platform's tables. The whole database is only deleted if the installer created it and no other table is left inside.

## Example: everything at once

A server with the school website at `https://www.myschool.org`, Icecast on 8000 and a shared `school` database. The platform goes at `https://ml.myschool.org`:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.myschool.org \
  --certificado /etc/ssl/myschool/fullchain.pem --clave-certificado /etc/ssl/myschool/key.pem \
  --bd mysql --mysql-existente --mysql-base school --mysql-usuario aula --mysql-prefijo ml_
```

The installer chooses the internal port (8001).

## Common problems

| What happens | What to do |
|---|---|
| I installed 2.0.0rc1 or earlier and the existing website is no longer shown | Those versions disabled Apache's default site. Enable it again: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Then run the new `instalar.sh` |
| The other website appears | Use the platform's name, not the IP. See in `sudo apache2ctl -S` which site answers that name. A site defined with an IP (`<VirtualHost 192.168.1.5:443>`) takes precedence over the `*:443` ones: change it to `*:443` |
| The name can't be found | It is missing from the school's DNS. To test, add `192.168.1.50 ml.school.lan` to your computer's `hosts` file |
| "la configuración actual de Apache tiene errores" (the current Apache configuration has errors) | They were there before installing. Fix them until `sudo apache2ctl configtest` says "Syntax OK" |
| "no son pareja" (they don't match) when giving a certificate | The certificate and the key are from different pairs, or the key has a password |

To remove the platform and leave Apache as it was: `sudo ./instalacion/desinstalar.sh`. The other sites stay enabled.

## What has been tested

In containers with Ubuntu 26.04, Apache 2.4.66, Icecast on port 8000 and MariaDB with a shared `latin1` database: cases 1 to 4, repeating the installation, updating and uninstalling. The database with a prefix, also with MySQL 8.4. Let's Encrypt next to other sites has not been tested, because it needs a public domain.
