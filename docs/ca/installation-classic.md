# Instal·lació clàssica (Apache + systemd)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../instalacion-clasica.md), val l'original.

Per a un servidor Debian o Ubuntu. Si ja té altres webs a Apache, un MySQL que administra una altra persona o ports ocupats, segueix també [Instal·lar en un servidor que ja està en ús](installation-existing-server.md). Abans de començar, mira els [requisits](installation.md#requisits).

## Instal·lar

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

L'instal·lador pregunta el necessari; cada pregunta porta un valor recomanat entre claudàtors. Per no contestar res:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

En acabar ensenya l'adreça del web i la contrasenya de l'administrador (si l'ha generada). **Canvia-la en entrar.**

El que fa, pas a pas:

1. Comprova el sistema: distribució, Python 3.11 o més nou, memòria, disc, nuclis i GPU NVIDIA.
2. Instal·la els paquets del sistema: Python, Apache, ffmpeg, MariaDB (si tries MySQL i no n'hi ha) i certbot (si tries Let's Encrypt).
3. Crea l'usuari de sistema `entrenamodelosml` i aquestes carpetes:
   - `/opt/entrenamodelosml`: el programa i el seu entorn de Python (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` i el certificat HTTPS.
   - `/var/lib/entrenamodelosml`: les dades (projectes, models, còpies i registres).
4. Instal·la el programa a l'entorn de Python. Si demanes les xarxes, instal·la també TensorFlow per a CPU, o per a GPU si n'hi ha.
5. Escriu `config.toml` amb el **perfil de recursos** recomanat per al servidor. Per exemple, 16 GB i 4 nuclis donen el perfil «mitjà»: 2 treballadors, 200 èpoques com a màxim i 500 MB per projecte.
6. Crea la base de dades i l'administrador, i descarrega les xarxes preentrenades (MobileNet i YAMNet).
7. Crea els serveis systemd i el lloc d'Apache amb HTTPS. Apache serveix el web i passa `/api/` al servidor de Python, a `127.0.0.1:8000` (o el següent port lliure). Els llocs d'Apache que ja hi hagi no es toquen.

Opcions (també com a variables d'entorn `EMML_*`):

| Opció | Què fa |
|---|---|
| `--si` | No preguntar: fa servir el que s'ha indicat i, si falta alguna cosa, el recomanat |
| `--bd sqlite\|mysql` | Base de dades. Per defecte, MySQL si ja hi ha un servidor MySQL o MariaDB; si no, SQLite |
| `--dominio NOMBRE` | Nom amb què s'entra des de l'aula. Per defecte, el nom de l'equip |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (per defecte) val per a la xarxa del centre: el navegador demana acceptar-lo la primera vegada. `letsencrypt` necessita un domini públic i els ports 80 i 443 oberts (amb `--correo`) |
| `--certificado`, `--clave-certificado` | Fa servir un certificat que ja té el servidor (ruta completa dels dos fitxers) |
| `--puerto-web N` | Port del web. Per defecte, 443 (80 sense HTTPS) |
| `--puerto-interno N` | Port intern entre Apache i la plataforma. Per defecte, 8000 o el següent lliure |
| `--redes si\|no` | Instal·la TensorFlow per a les xarxes neuronals. Recomanat amb 8 GB de RAM o més |
| `--gpu auto\|si\|no` | Fa servir la GPU NVIDIA si n'hi ha |
| `--admin USUARIO` | Primer administrador. La contrasenya s'agafa d'`EMML_CLAVE_ADMIN`; si no hi és, es pregunta (o es genera amb `--si`) |
| `--sin-pesos` | No descarrega les xarxes preentrenades (es descarreguen la primera vegada que es fan servir) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | Dades de MySQL. Si el servidor és `localhost`, l'instal·lador crea la base i l'usuari |
| `--mysql-existente` | Fa servir una base de dades i un usuari ja creats, sense necessitar el root de MySQL |
| `--mysql-prefijo TEXTO` | Posa aquest text davant del nom de cada taula, per compartir la base de dades (per exemple, `ml_`) |

L'instal·lador es pot tornar a executar: conserva `config.toml`, les dades i la base de dades. El seu registre queda a `/var/log/entrenamodelosml-instalacion.log`; només el pot llegir root, perquè pot portar la contrasenya generada.

**Certificat autosignat:** val per a `NOMBRE`, `localhost` i les IP del servidor, i dura 10 anys. Perquè no surti l'avís, instal·la `/etc/entrenamodelosml/tls/certificado.pem` com a certificat de confiança als equips de l'aula. També pots posar el certificat del centre en aquesta ruta, amb la seva clau a `clave.pem`.

## Ús diari

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # veure els entrenaments
sudo systemctl restart entrenamodelosml-trabajador     # després de canviar els treballadors al tauler
```

## Còpies de seguretat

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # crear (amb la plataforma en marxa)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # crear i portar-la a un disc
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- Les còpies es desen a `/var/lib/entrenamodelosml/copias`. Porten la base de dades i tots els fitxers, i serveixen per a SQLite i MySQL.
- **Restaurar esborra el que hi hagi ara:** demana confirmació, atura els serveis i els torna a arrencar.
- La còpia diària automàtica s'activa al tauler (Administració → Còpies).

## Actualitzar

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Si `git pull` respon «You are not currently on a branch», el codi és en una versió concreta. Tria la nova per la seva etiqueta, per exemple `git fetch --tags && git checkout v2.1.2`, i executa després `actualizar.sh`.

Això fa, en ordre:

1. una còpia de seguretat (`--sin-copia` per saltar-la);
2. atura els serveis i copia el programa nou;
3. actualitza les dependències de Python (manté TensorFlow si hi era) i l'esquema de la base de dades;
4. torna a arrencar.

No toca `config.toml`, les dades ni el lloc d'Apache. Si alguna cosa falla, torna a arrencar els serveis.

## Desinstal·lar

```bash
sudo ./instalacion/desinstalar.sh             # treu el programa, els serveis i el lloc; conserva dades i configuració
sudo ./instalacion/desinstalar.sh --purgar    # a més ESBORRA dades, còpies, configuració, taules de la base de dades i usuari
```

Sense `--purgar`, tornar a executar `instalar.sh` recupera la plataforma amb totes les seves dades.

## Passar de SQLite a MySQL més endavant

A Administració → Base de dades es copia tot a MySQL. Després es posa a `config.toml` la línia que ensenya el tauler i es reinicien els serveis. Vegeu [administracion.md](administration.md).

## Obrir la plataforma fora del centre

Primer llegeix [Obrir la plataforma fora del centre](installation.md#obrir-la-plataforma-fora-del-centre-nat-i-https). Després, amb el domini públic apuntant a l'encaminador i els ports 80 i 443 redirigits al servidor:

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

L'instal·lador demana el certificat amb certbot i deixa Apache amb redirecció a HTTPS. El certificat es renova sol amb el temporitzador `certbot.timer`; pots comprovar-ho amb `sudo certbot renew --dry-run`.

Si la plataforma ja estava instal·lada amb el certificat autosignat, pots tornar a executar l'instal·lador amb aquestes opcions: conserva les dades i la configuració.

### Permetre només algunes adreces IP

Si la plataforma només es fa servir des del centre, o des del centre i algun altre lloc conegut, es pot tancar a la resta d'Internet. A `/etc/apache2/sites-available/entrenamodelosml.conf`, dins del `<VirtualHost>` que té `DocumentRoot`, afegeix abans de `</VirtualHost>`:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Canvia les adreces per la xarxa del centre i per les IP públiques que vulguis deixar entrar, i aplica el canvi:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

Des de qualsevol altra adreça, Apache contesta «Forbidden» (403). `actualizar.sh` no toca aquest fitxer, però `instalar.sh` el torna a escriure: si l'executes una altra vegada, repeteix el canvi.

## Problemes freqüents

| Què passa | Què cal fer |
| --- | --- |
| El navegador no deixa fer servir la càmera ni el micròfon | Entra per `https://`, no per `http://`. Amb el certificat autosignat, accepta l'avís la primera vegada o instal·la `/etc/entrenamodelosml/tls/certificado.pem` com a certificat de confiança als equips |
| «La plataforma encara no respon» al final de la instal·lació | `sudo journalctl -u entrenamodelosml-web -n 50`. Si diu que el port 8000 està ocupat, un altre programa el fa servir: torna a executar `instalar.sh` i en triarà un altre (vegeu [ports ocupats](installation-existing-server.md#cas-3-ports-ocupats)) |
| Apache dona «503 Service Unavailable» | El servei web està aturat: `sudo systemctl restart entrenamodelosml-web` i mira el seu registre |
| Un entrenament es queda «en cua» | `sudo systemctl status entrenamodelosml-trabajador`. El tauler d'administració (pestanya *Servidor*) ensenya si els treballadors donen senyals |
| He canviat els treballadors al tauler i no canvia res | `sudo systemctl restart entrenamodelosml-trabajador` |
| Error 413 en importar un .zip gran | El límit d'Apache és 1 GB (`LimitRequestBody` al lloc). La plataforma aplica a més la quota del projecte |
| pip falla amb `CERTIFICATE_VERIFY_FAILED` | La xarxa del centre inspecciona HTTPS. Copia el seu certificat a `/usr/local/share/ca-certificates/`, executa `sudo update-ca-certificates` i repeteix amb `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` no aconsegueix el certificat | El domini ha d'apuntar a la IP pública del centre i l'encaminador ha de passar el port 80 al servidor. Prova des de fora del centre (per exemple, amb dades del mòbil) que `http://ml.micentro.es` arriba |
| No hi ha lloc al disc | Les dades són a `/var/lib/entrenamodelosml`. Revisa les còpies antigues (`copias/`) i la caducitat de projectes al tauler |
| He oblidat la contrasenya de l'administrador | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` crea un altre administrador; amb ell pots canviar la contrasenya del primer |

Registres:

- La plataforma escriu al diari de systemd (`journalctl -u entrenamodelosml-web` i `-u entrenamodelosml-trabajador`) i a `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. L'activitat dels usuaris va a part, a `registros/auditoria-AAAA-MM.log` (vegeu [Auditoria](administration.md#auditoria)).
- La instal·lació queda a `/var/log/entrenamodelosml-instalacion.log`.
- Apache escriu a `/var/log/apache2/entrenamodelosml-*.log`.
