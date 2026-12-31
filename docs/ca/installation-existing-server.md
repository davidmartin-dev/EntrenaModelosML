# Instal·lar en un servidor que ja està en ús

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../instalacion-servidor-existente.md), val l'original.

*English: [en/installation-existing-server.md](../en/installation-existing-server.md).*

Aquesta guia és per a un equip que ja té altres serveis: un web a Apache, un MySQL que administra una altra persona, Icecast al port 8000... Completa la [instal·lació clàssica](installation-classic.md). L'instal·lador no canvia els llocs d'Apache que hi hagi, ni altres bases de dades, ni els programes que ocupen ports.

| El teu cas | Ves a |
|---|---|
| Apache ja serveix un web, **sense HTTPS** | [Cas 1](#cas-1-apache-ja-existeix-sense-https) |
| Apache ja serveix un web, **amb HTTPS** | [Cas 2](#cas-2-apache-ja-existeix-amb-https) |
| Un altre programa fa servir el port 8000 (Icecast...), el 80 o el 443 | [Cas 3](#cas-3-ports-ocupats) |
| MySQL sense accés a root, només amb una base de dades ja creada | [Cas 4](#cas-4-mysql-sense-root-amb-una-base-de-dades-ja-creada) |

Els casos es poden ajuntar: les opcions se sumen a la mateixa ordre. Hi ha un [exemple amb tot](#exemple-tot-alhora).

## Abans de començar: mira què hi ha

```bash
sudo ss -ltnp                 # ports oberts i quin programa fa servir cadascun
sudo apache2ctl -S            # llocs d'Apache, amb el seu nom, el seu port i el seu fitxer
sudo apache2ctl configtest    # ha de dir «Syntax OK»
```

A la sortida de `ss`, fixa't en els ports `:80`, `:443`, `:8000` i `:3306` (MySQL).

Desa una còpia de la configuració d'Apache abans de tocar res:

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## Cas 1: Apache ja existeix, sense HTTPS

El web que ja hi ha continua a `http://` i la plataforma s'afegeix a `https://`, al port 443, que està lliure. Cal HTTPS perquè sense ell el navegador no deixa fer servir la càmera ni el micròfon.

1. Comprova que ningú fa servir el 443. Aquesta ordre no ha d'ensenyar cap línia, a part de la capçalera:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Tria el nom amb què s'entrarà. Pot ser el del mateix servidor (`aula.centro.lan`) o un de nou (`ml.centro.lan`). Un nom nou ha de ser al DNS del centre o al fitxer `hosts` de cada equip.

3. Instal·la:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   Veuràs «Apache ya sirve otros sitios, que no se tocan», amb la seva llista.

4. Comprova els dos webs: `http://aula.centro.lan/` és el de sempre i `https://aula.centro.lan/` és la plataforma.

Què canvia a Apache:

- S'afegeix `sites-available/entrenamodelosml.conf` i s'activa.
- S'activen els mòduls `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` i `ssl`. Si l'altre web té fitxers `.htaccess` amb regles de `rewrite` que abans no feien res, ara s'aplicaran.
- Apache es recarrega sense tallar les connexions. Si no accepta la configuració nova, l'instal·lador la treu i s'atura.

Amb un nom nou, `http://ml.centro.lan/` porta sol a `https://`. Amb el nom que ja feia servir l'altre web no hi ha redirecció, perquè `http://` continua sent seu: reparteix l'adreça completa, amb `https://`.

Si el servidor té un domini públic i vols un certificat de Let's Encrypt, fes servir un nom que no tingui un altre lloc: `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## Cas 2: Apache ja existeix, amb HTTPS

El port 443 ja és d'Apache, i Apache hi pot servir diversos webs si cadascun té el seu nom. Hi ha dues opcions.

### Opció A: un nom propi (recomanada)

1. Crea al DNS un nom per a la plataforma, per exemple `ml.micentro.es`, que apunti al mateix servidor.
2. Tria el certificat:

   - **El que ja tens**, si val també per a aquell nom (per exemple, si és per a `*.micentro.es`). Per veure els seus fitxers i els seus noms:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Un de nou de Let's Encrypt**, si el servidor es veu des d'internet:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Autosignat**, per a la xarxa del centre: `--https autofirmado`. El navegador avisarà la primera vegada.

3. Entra a `https://ml.micentro.es/` i comprova que el web de sempre continua a la seva adreça.

### Opció B: el mateix nom, en un altre port

Si no pots crear noms al DNS, la plataforma pot anar al mateix nom amb un altre port, i amb el mateix certificat:

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

S'entra a `https://www.micentro.es:8443/`. La càmera i el micròfon funcionen igual que al 443.

- Si hi ha tallafoc, obre el port: `sudo ufw allow 8443/tcp`. Si s'entra des de fora, redirigeix-lo també a l'encaminador.
- El certificat es fa servir des del seu lloc, sense copiar-lo. Quan es renovi, Apache s'ha de recarregar; certbot ja ho fa si es va fer servir amb Apache.

Si no indiques `--puerto-web` i el nom ja el fa servir un altre lloc, l'instal·lador proposa el primer port lliure a partir del 8443.

La plataforma no es pot instal·lar en una subcarpeta (`https://www.micentro.es/ml/`): necessita un nom o un port propis.

## Cas 3: ports ocupats

### El 8000, al servidor

No has de fer res. El 8000 és el port intern entre Apache i la plataforma, i no es veu des de fora. Si està ocupat, l'instal·lador busca el següent lliure i ho diu:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Per triar-lo tu, afegeix `--puerto-interno 8010`.

Si l'altre programa va arribar després i la plataforma ha deixat d'arrencar («El puerto 8000 ya lo usa otro programa» a `sudo journalctl -u entrenamodelosml-web -n 20`), torna a executar `instalar.sh` amb les mateixes opcions. Canvia el port al servei i a Apache, i conserva les dades i la configuració.

### El 8000, en un equip de proves o desenvolupament

En arrencar a mà, la plataforma diu quin port pots fer servir:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # i obre http://localhost:8001
```

Per saber qui el fa servir: `sudo ss -ltnp 'sport = :8000'`.

### El 80 o el 443, amb un altre servidor web

Si els fa servir un programa que no és Apache (nginx, Caddy, un contenidor), l'instal·lador s'atura abans de canviar res i diu quin és. Pots:

- aturar aquest programa, si ja no cal: `sudo systemctl disable --now nginx`;
- fer servir el [paquet Docker](installation-docker.md) amb altres ports: `EMML_PUERTO_HTTP=8080` i `EMML_PUERTO_HTTPS=8443` a `.env`.

## Cas 4: MySQL sense root, amb una base de dades ja creada

1. Demana a qui administra MySQL aquestes dades: servidor (i port, si no és el 3306), nom de la base de dades, usuari i contrasenya. L'usuari necessita aquests permisos **sobre aquella base de dades**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Tria un **prefix** si la base de dades es comparteix amb altres aplicacions. Va davant del nom de totes les taules: amb `ml_`, la taula `usuarios` es diu `ml_usuarios`. Val d'1 a 20 lletres minúscules, números o `_`, començant per lletra. La plataforma no crea vistes, així que amb les taules n'hi ha prou.

3. Instal·la. Amb la contrasenya en una variable no queda a la llista de processos:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # escriu la contrasenya i prem Retorn
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Amb un altre servidor o un altre port: `--mysql-servidor bd.centro.lan:3307`. Si executes `sudo ./instalacion/instalar.sh` sense opcions, l'instal·lador també pregunta aquestes dades.

4. Abans de desar la configuració, l'instal·lador comprova la connexió i els permisos amb dues taules de prova, que esborra després. Si alguna cosa falla, diu què és i pots repetir l'ordre.

Queda així a `/etc/entrenamodelosml/config.toml`:

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

Si edites la `url` a mà, els signes especials de la contrasenya van codificats: `@` és `%40`, `/` és `%2F`, `:` és `%3A`, `#` és `%23` i `%` és `%25`.

### Comprovar la base de dades

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Missatge | Què cal fer |
|---|---|
| `Access denied for user` | L'usuari, la contrasenya o l'equip des del qual es connecta no són els que té MySQL |
| `... command denied to user` | Falta un permís de la llista de dalt |
| `Can't connect to MySQL server` | El servidor o el port no són aquests, MySQL està aturat o no accepta connexions de xarxa |
| `ya hay tablas de otra aplicación con los mismos nombres` | Posa un prefix, o un de diferent. No s'ha tocat cap taula |

### Amb Docker

A `docker/.env`, sense `--profile mysql`:

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Dins d'un contenidor, `localhost` és el mateix contenidor: escriu el nom o la IP del servidor de MySQL.

### Si la plataforma ja funciona amb SQLite

A Administració → Base de dades, escriu les dades i el prefix, prova la connexió i migra. Després posa a `config.toml` les línies que ensenya el tauler i reinicia els serveis.

### Canviar el prefix més endavant

Si només canvies `prefijo` a `config.toml`, la plataforma arrenca amb taules noves i buides. Les còpies de seguretat no desen el prefix, així que serveixen per passar les dades:

1. Crea una còpia: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Canvia `prefijo` a `config.toml`.
3. Restaura-la: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Les taules amb el prefix anterior es queden a la base de dades. Esborra-les quan hagis comprovat que tot funciona.

### En desinstal·lar

`desinstalar.sh --purgar` esborra només les taules de la plataforma. La base de dades sencera només s'esborra si la va crear l'instal·lador i no hi queda cap altra taula.

## Exemple: tot alhora

Un servidor amb el web del centre a `https://www.micentro.es`, Icecast al 8000 i una base de dades `colegio` compartida. La plataforma va a `https://ml.micentro.es`:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

El port intern (8001) el tria l'instal·lador.

## Problemes freqüents

| Què passa | Què cal fer |
|---|---|
| Vaig instal·lar la 2.0.0rc1 o una versió anterior i el web que hi havia ha deixat de veure's | Aquelles versions desactivaven el lloc per defecte d'Apache. Torna'l a activar: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Després executa l'`instalar.sh` nou |
| En entrar surt l'altre web | Entra amb el nom de la plataforma, no amb la IP. Mira a `sudo apache2ctl -S` quin lloc atén aquest nom. Un lloc definit amb una IP (`<VirtualHost 192.168.1.5:443>`) té preferència sobre els de `*:443`: canvia'l per `*:443` |
| El nom no es troba | Falta al DNS del centre. Per provar, afegeix `192.168.1.50 ml.centro.lan` al fitxer `hosts` del teu equip |
| «la configuración actual de Apache tiene errores» | Són d'abans d'instal·lar. Corregeix-los fins que `sudo apache2ctl configtest` digui «Syntax OK» |
| «no son pareja» en indicar un certificat | El certificat i la clau són de parelles diferents, o la clau té contrasenya |

Per treure la plataforma i deixar Apache com estava: `sudo ./instalacion/desinstalar.sh`. Els altres llocs continuen actius.

## Què s'ha provat

En contenidors amb Ubuntu 26.04, Apache 2.4.66, Icecast al port 8000 i MariaDB amb una base de dades `latin1` compartida: els casos 1 a 4, repetir la instal·lació, actualitzar i desinstal·lar. La base de dades amb prefix, també amb MySQL 8.4. No s'ha provat Let's Encrypt al costat d'altres llocs, perquè cal un domini públic.
