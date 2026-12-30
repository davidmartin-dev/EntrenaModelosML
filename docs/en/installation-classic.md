# Classic installation (Apache + systemd)

> English version of [instalacion-clasica.md](../instalacion-clasica.md). If the two differ, the Spanish version is the reference. The installer's questions and messages are in Spanish.

For a Debian or Ubuntu server. If it already has other websites on Apache, a MySQL server managed by someone else or ports in use, also follow [Installing on a server already in use](installation-existing-server.md). Before you start, check the [requirements](installation.md#requirements).

## Installing

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

The installer asks for what it needs; each question comes with a recommended value in square brackets. To answer nothing:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

At the end it shows the website address and the administrator password (if it generated one). **Change it when you sign in.**

What it does, step by step:

1. Checks the system: distribution, Python 3.11 or newer, memory, disk, cores and NVIDIA GPU.
2. Installs the system packages: Python, Apache, ffmpeg, MariaDB (if you choose MySQL and there is none) and certbot (if you choose Let's Encrypt).
3. Creates the system user `entrenamodelosml` and these folders:
   - `/opt/entrenamodelosml`: the program and its Python environment (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` and the HTTPS certificate.
   - `/var/lib/entrenamodelosml`: the data (projects, models, backups and logs).
4. Installs the program in the Python environment. If you ask for neural networks, it also installs TensorFlow for CPU, or for GPU if there is one.
5. Writes `config.toml` with the recommended **resource profile** for the server. For example, 16 GB and 4 cores give the "medium" profile: 2 workers, 200 epochs at most and 500 MB per project.
6. Creates the database and the administrator, and downloads the pretrained networks (MobileNet and YAMNet).
7. Creates the systemd services and the Apache site with HTTPS. Apache serves the website and passes `/api/` to the Python server, on `127.0.0.1:8000` (or the next free port). Existing Apache sites are left alone.

Options (also as `EMML_*` environment variables):

| Option | What it does |
|---|---|
| `--si` | Don't ask: use what was given and, if something is missing, the recommended value |
| `--bd sqlite\|mysql` | Database. By default, MySQL if there is already a MySQL or MariaDB server; otherwise, SQLite |
| `--dominio NAME` | Name used to connect from the classroom. By default, the computer's name |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (self-signed, the default) is fine for the school network: the browser asks you to accept it the first time. `letsencrypt` needs a public domain and ports 80 and 443 open (with `--correo`, the email address) |
| `--certificado`, `--clave-certificado` | Uses a certificate the server already has (full path of the certificate and of its key) |
| `--puerto-web N` | Website port. By default, 443 (80 without HTTPS) |
| `--puerto-interno N` | Internal port between Apache and the platform. By default, 8000 or the next free one |
| `--redes si\|no` | Installs TensorFlow for neural networks. Recommended with 8 GB of RAM or more |
| `--gpu auto\|si\|no` | Uses the NVIDIA GPU if there is one |
| `--admin USER` | First administrator. The password is taken from `EMML_CLAVE_ADMIN`; if it isn't set, it is asked for (or generated with `--si`) |
| `--sin-pesos` | Doesn't download the pretrained networks (they are downloaded the first time they are used) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | MySQL details (database, user, password, server). If the server is `localhost`, the installer creates the database and the user |
| `--mysql-existente` | Uses a database and a user already created, without needing the MySQL root account |
| `--mysql-prefijo TEXT` | Puts that text in front of every table name, to share the database (for example, `ml_`) |

The installer can be run again: it keeps `config.toml`, the data and the database. Its log is in `/var/log/entrenamodelosml-instalacion.log`; only root can read it, because it may contain the generated password.

**Self-signed certificate:** it is valid for `NAME`, `localhost` and the server's IPs, and lasts 10 years. To avoid the warning, install `/etc/entrenamodelosml/tls/certificado.pem` as a trusted certificate on the classroom computers. You can also put the school's certificate at that path, with its key in `clave.pem`.

## Daily use

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # watch the trainings
sudo systemctl restart entrenamodelosml-trabajador     # after changing the workers in the panel
```

## Backups

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # create (with the platform running)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar                # list
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # create and copy it to a disk
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip   # restore
```

- Backups are saved in `/var/lib/entrenamodelosml/copias`. They include the database and all the files, and work for SQLite and MySQL.
- **Restoring deletes what is there now:** it asks for confirmation, stops the services and starts them again.
- The automatic daily backup is turned on in the panel (Administration → Backups).

## Updating

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

If `git pull` answers "You are not currently on a branch", the code is on a specific version. Choose the new one by its tag, for example `git fetch --tags && git checkout v2.1.0`, and then run `actualizar.sh`.

This does, in order:

1. a backup (`--sin-copia` to skip it);
2. stops the services and copies the new program;
3. updates the Python dependencies (keeping TensorFlow if it was there) and the database schema;
4. starts everything again.

It doesn't touch `config.toml`, the data or the Apache site. If something fails, it starts the services again.

## Uninstalling

```bash
sudo ./instalacion/desinstalar.sh             # removes program, services and site; keeps data and configuration
sudo ./instalacion/desinstalar.sh --purgar    # also DELETES data, backups, configuration, database tables and user
```

Without `--purgar`, running `instalar.sh` again brings the platform back with all its data.

## Moving from SQLite to MySQL later

In Administration → Database everything is copied to MySQL. Then you put the line shown by the panel in `config.toml` and restart the services. See [administration.md](administration.md).

## Opening the platform outside the school

First read [Opening the platform outside the school](installation.md#opening-the-platform-outside-the-school-nat-and-https). Then, with the public domain pointing to the router and ports 80 and 443 forwarded to the server:

```bash
sudo ./instalacion/instalar.sh --dominio ml.myschool.org --https letsencrypt --correo ict@myschool.org
```

The installer requests the certificate with certbot and sets up Apache with a redirect to HTTPS. The certificate renews itself with the `certbot.timer` timer; you can check it with `sudo certbot renew --dry-run`.

If the platform was already installed with the self-signed certificate, you can run the installer again with those options: it keeps the data and the configuration.

### Allowing only some IP addresses

If the platform is only used from the school, or from the school and some other known place, you can close it to the rest of the Internet. In `/etc/apache2/sites-available/entrenamodelosml.conf`, inside the `<VirtualHost>` that has `DocumentRoot`, add before `</VirtualHost>`:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Replace the addresses with the school's network and the public IPs you want to let in, and apply the change:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

From any other address, Apache answers "Forbidden" (403). `actualizar.sh` does not touch this file, but `instalar.sh` writes it again: if you run it again, repeat the change.

## Common problems

| What happens | What to do |
| --- | --- |
| The browser won't allow the camera or the microphone | Connect through `https://`, not `http://`. With the self-signed certificate, accept the warning the first time or install `/etc/entrenamodelosml/tls/certificado.pem` as a trusted certificate on the computers |
| "The platform is not responding yet" at the end of the installation | `sudo journalctl -u entrenamodelosml-web -n 50`. If it says port 8000 is in use, another program is using it: run `instalar.sh` again and it will choose another one (see [ports in use](installation-existing-server.md#case-3-ports-in-use)) |
| Apache gives "503 Service Unavailable" | The web service is stopped: `sudo systemctl restart entrenamodelosml-web` and look at its log |
| A training stays "queued" | `sudo systemctl status entrenamodelosml-trabajador`. The administration panel (*Server* tab) shows whether the workers are sending signals |
| I changed the workers in the panel and nothing changes | `sudo systemctl restart entrenamodelosml-trabajador` |
| Error 413 when importing a large .zip | Apache's limit is 1 GB (`LimitRequestBody` in the site). The platform also applies the project quota |
| pip fails with `CERTIFICATE_VERIFY_FAILED` | The school network inspects HTTPS. Copy its certificate to `/usr/local/share/ca-certificates/`, run `sudo update-ca-certificates` and repeat with `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` can't get the certificate | The domain must point to the school's public IP and the router must forward port 80 to the server. Check from outside the school (for example, with mobile data) that `http://ml.myschool.org` gets through |
| No space left on the disk | The data is in `/var/lib/entrenamodelosml`. Check old backups (`copias/`) and project expiry in the panel |
| I forgot the administrator password | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin other_admin` creates another administrator; with it you can change the first one's password |

Logs:

- The platform writes to the systemd journal (`journalctl -u entrenamodelosml-web` and `-u entrenamodelosml-trabajador`) and to `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. User activity goes separately, in `registros/auditoria-YYYY-MM.log` (see [Audit log](administration.md#audit-log)).
- The installation log is in `/var/log/entrenamodelosml-instalacion.log`.
- Apache writes to `/var/log/apache2/entrenamodelosml-*.log`.
