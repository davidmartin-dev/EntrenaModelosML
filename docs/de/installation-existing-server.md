# Auf einem bereits genutzten Server installieren

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../instalacion-servidor-existente.md).

*English: [en/installation-existing-server.md](../en/installation-existing-server.md).*

Diese Anleitung ist für einen Rechner, auf dem schon andere Dienste laufen: eine Website in Apache, ein von anderen verwaltetes MySQL, Icecast auf Port 8000 … Sie ergänzt die [klassische Installation](installation-classic.md). Das Installationsprogramm ändert weder vorhandene Apache-Sites noch andere Datenbanken noch Programme, die Ports belegen.

| Dein Fall | Geh zu |
|---|---|
| Apache liefert schon eine Website aus, **ohne HTTPS** | [Fall 1](#fall-1-apache-ist-schon-da-ohne-https) |
| Apache liefert schon eine Website aus, **mit HTTPS** | [Fall 2](#fall-2-apache-ist-schon-da-mit-https) |
| Ein anderes Programm nutzt Port 8000 (Icecast …), 80 oder 443 | [Fall 3](#fall-3-belegte-ports) |
| MySQL ohne Root-Zugang, nur mit einer fertigen Datenbank | [Fall 4](#fall-4-mysql-ohne-root-mit-einer-fertigen-datenbank) |

Die Fälle lassen sich verbinden: Die Optionen kommen in denselben Befehl. Es gibt ein [Beispiel mit allem](#beispiel-alles-zusammen).

## Vorher: Sieh nach, was da ist

```bash
sudo ss -ltnp                 # offene Ports und welches Programm sie nutzt
sudo apache2ctl -S            # Apache-Sites mit Name, Port und Datei
sudo apache2ctl configtest    # muss „Syntax OK“ sagen
```

Achte in der Ausgabe von `ss` auf die Ports `:80`, `:443`, `:8000` und `:3306` (MySQL).

Sichere die Apache-Konfiguration, bevor du etwas änderst:

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## Fall 1: Apache ist schon da, ohne HTTPS

Die vorhandene Website bleibt unter `http://`, und die Plattform kommt unter `https://` auf dem freien Port 443 dazu. HTTPS ist nötig, weil der Browser sonst weder Kamera noch Mikrofon erlaubt.

1. Prüfe, dass niemand Port 443 nutzt. Dieser Befehl darf außer der Kopfzeile nichts anzeigen:

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Wähle den Namen für den Zugang. Das kann der des Servers sein (`aula.centro.lan`) oder ein neuer (`ml.centro.lan`). Ein neuer Name muss im DNS der Schule oder in der Datei `hosts` jedes Rechners stehen.

3. Installiere:

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   Du siehst „Apache ya sirve otros sitios, que no se tocan“ mit der Liste.

4. Prüfe beide Websites: `http://aula.centro.lan/` ist die bisherige und `https://aula.centro.lan/` die Plattform.

Was sich in Apache ändert:

- `sites-available/entrenamodelosml.conf` wird hinzugefügt und aktiviert.
- Die Module `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` und `ssl` werden aktiviert. Hat die andere Website `.htaccess`-Dateien mit bisher wirkungslosen `rewrite`-Regeln, greifen diese ab jetzt.
- Apache lädt neu, ohne Verbindungen zu trennen. Nimmt es die neue Konfiguration nicht an, entfernt das Installationsprogramm sie und bricht ab.

Bei einem neuen Namen führt `http://ml.centro.lan/` von selbst zu `https://`. Beim Namen der anderen Website gibt es keine Umleitung, denn `http://` gehört weiter ihr: Gib die vollständige Adresse mit `https://` weiter.

Hat der Server eine öffentliche Domain und du möchtest ein Zertifikat von Let's Encrypt, nimm einen Namen ohne andere Site: `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## Fall 2: Apache ist schon da, mit HTTPS

Port 443 gehört schon Apache, und Apache kann dort mehrere Websites ausliefern, wenn jede ihren Namen hat. Es gibt zwei Möglichkeiten.

### Möglichkeit A: ein eigener Name (empfohlen)

1. Lege im DNS einen Namen für die Plattform an, zum Beispiel `ml.micentro.es`, der auf denselben Server zeigt.
2. Wähle das Zertifikat:

   - **Das vorhandene**, wenn es auch für diesen Namen gilt (zum Beispiel für `*.micentro.es`). So siehst du seine Dateien und Namen:

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Ein neues von Let's Encrypt**, wenn der Server aus dem Internet erreichbar ist:

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Selbst signiert**, für das Schulnetz: `--https autofirmado`. Der Browser warnt beim ersten Mal.

3. Öffne `https://ml.micentro.es/` und prüfe, ob die bisherige Website noch unter ihrer Adresse erscheint.

### Möglichkeit B: derselbe Name auf einem anderen Port

Kannst du im DNS keine Namen anlegen, kann die Plattform unter demselben Namen auf einem anderen Port laufen, mit demselben Zertifikat:

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

Der Zugang ist `https://www.micentro.es:8443/`. Kamera und Mikrofon funktionieren wie auf 443.

- Gibt es eine Firewall, öffne den Port: `sudo ufw allow 8443/tcp`. Bei Zugriff von außen leite ihn auch im Router weiter.
- Das Zertifikat wird an seinem Ort benutzt, ohne es zu kopieren. Wird es erneuert, muss Apache neu laden; certbot macht das schon, wenn es mit Apache benutzt wurde.

Gibst du `--puerto-web` nicht an und der Name gehört schon einer anderen Site, schlägt das Installationsprogramm den ersten freien Port ab 8443 vor.

Die Plattform lässt sich nicht in einem Unterordner installieren (`https://www.micentro.es/ml/`): Sie braucht einen eigenen Namen oder Port.

## Fall 3: belegte Ports

### Port 8000 auf dem Server

Du musst nichts tun. 8000 ist der interne Port zwischen Apache und der Plattform und von außen nicht sichtbar. Ist er belegt, sucht das Installationsprogramm den nächsten freien und meldet es:

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Um ihn selbst zu wählen, ergänze `--puerto-interno 8010`.

Kam das andere Programm später dazu und startet die Plattform nicht mehr („El puerto 8000 ya lo usa otro programa“ in `sudo journalctl -u entrenamodelosml-web -n 20`), führe `instalar.sh` mit denselben Optionen noch einmal aus. Es ändert den Port im Dienst und in Apache und behält Daten und Konfiguration.

### Port 8000 auf einem Test- oder Entwicklungsrechner

Beim Start von Hand sagt die Plattform, welchen Port du nehmen kannst:

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # und öffne http://localhost:8001
```

Wer ihn nutzt, siehst du mit: `sudo ss -ltnp 'sport = :8000'`.

### Port 80 oder 443 mit einem anderen Webserver

Nutzt sie ein anderes Programm als Apache (nginx, Caddy, ein Container), bricht das Installationsprogramm ab, bevor es etwas ändert, und nennt es. Du kannst:

- dieses Programm anhalten, wenn es nicht mehr gebraucht wird: `sudo systemctl disable --now nginx`;
- das [Docker-Paket](installation-docker.md) mit anderen Ports nehmen: `EMML_PUERTO_HTTP=8080` und `EMML_PUERTO_HTTPS=8443` in `.env`.

## Fall 4: MySQL ohne Root, mit einer fertigen Datenbank

1. Bitte die Person, die MySQL verwaltet, um diese Angaben: Server (und Port, falls nicht 3306), Name der Datenbank, Benutzer und Passwort. Der Benutzer braucht diese Rechte **für diese Datenbank**:

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Wähle ein **Präfix**, wenn sich mehrere Anwendungen die Datenbank teilen. Es steht vor allen Tabellennamen: Mit `ml_` heißt die Tabelle `usuarios` dann `ml_usuarios`. Erlaubt sind 1 bis 20 Kleinbuchstaben, Ziffern oder `_`, beginnend mit einem Buchstaben. Die Plattform legt keine Views an, die Tabellen genügen also.

3. Installiere. Mit dem Passwort in einer Variablen steht es nicht in der Prozessliste:

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # gib das Passwort ein und drücke die Eingabetaste
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Mit einem anderen Server oder Port: `--mysql-servidor bd.centro.lan:3307`. Führst du `sudo ./instalacion/instalar.sh` ohne Optionen aus, fragt das Installationsprogramm auch diese Angaben ab.

4. Bevor die Konfiguration gespeichert wird, prüft das Installationsprogramm Verbindung und Rechte mit zwei Testtabellen, die es danach löscht. Geht etwas schief, sagt es, was es ist, und du kannst den Befehl wiederholen.

So steht es dann in `/etc/entrenamodelosml/config.toml`:

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

Änderst du die `url` von Hand, müssen Sonderzeichen im Passwort kodiert sein: `@` ist `%40`, `/` ist `%2F`, `:` ist `%3A`, `#` ist `%23` und `%` ist `%25`.

### Die Datenbank prüfen

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Meldung | Was tun |
|---|---|
| `Access denied for user` | Benutzer, Passwort oder der Rechner, von dem aus verbunden wird, stimmen nicht mit MySQL überein |
| `... command denied to user` | Es fehlt ein Recht aus der Liste oben |
| `Can't connect to MySQL server` | Server oder Port stimmen nicht, MySQL läuft nicht oder nimmt keine Netzwerkverbindungen an |
| `ya hay tablas de otra aplicación con los mismos nombres` | Setze ein Präfix oder ein anderes. Es wurde keine Tabelle verändert |

### Mit Docker

In `docker/.env`, ohne `--profile mysql`:

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

In einem Container ist `localhost` der Container selbst: Gib Namen oder IP des MySQL-Servers an.

### Wenn die Plattform schon mit SQLite läuft

Gib unter Verwaltung → Datenbank die Daten und das Präfix ein, teste die Verbindung und migriere. Trage danach die angezeigten Zeilen in `config.toml` ein und starte die Dienste neu.

### Das Präfix später ändern

Änderst du nur `prefijo` in `config.toml`, startet die Plattform mit neuen, leeren Tabellen. Sicherungen speichern das Präfix nicht und eignen sich daher zum Übertragen der Daten:

1. Erstelle eine Sicherung: `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Ändere `prefijo` in `config.toml`.
3. Stelle sie wieder her: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Die Tabellen mit dem alten Präfix bleiben in der Datenbank. Lösche sie, wenn du geprüft hast, dass alles läuft.

### Beim Deinstallieren

`desinstalar.sh --purgar` löscht nur die Tabellen der Plattform. Die ganze Datenbank wird nur gelöscht, wenn das Installationsprogramm sie angelegt hat und keine andere Tabelle darin bleibt.

## Beispiel: alles zusammen

Ein Server mit der Schulwebsite unter `https://www.micentro.es`, Icecast auf 8000 und einer gemeinsam genutzten Datenbank `colegio`. Die Plattform kommt unter `https://ml.micentro.es`:

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

Den internen Port (8001) wählt das Installationsprogramm.

## Häufige Probleme

| Was passiert | Was tun |
|---|---|
| Ich habe 2.0.0rc1 oder eine frühere Version installiert, und die bisherige Website ist nicht mehr zu sehen | Jene Versionen schalteten die Standardsite von Apache ab. Schalte sie wieder ein: `sudo a2ensite 000-default && sudo systemctl reload apache2`. Führe danach das neue `instalar.sh` aus |
| Beim Aufrufen erscheint die andere Website | Nimm den Namen der Plattform, nicht die IP. Sieh in `sudo apache2ctl -S` nach, welche Site für diesen Namen zuständig ist. Eine mit IP definierte Site (`<VirtualHost 192.168.1.5:443>`) hat Vorrang vor denen mit `*:443`: Ändere sie in `*:443` |
| Der Name wird nicht gefunden | Er fehlt im DNS der Schule. Ergänze zum Testen `192.168.1.50 ml.centro.lan` in der Datei `hosts` deines Rechners |
| „la configuración actual de Apache tiene errores“ | Sie stammen aus der Zeit vor der Installation. Behebe sie, bis `sudo apache2ctl configtest` „Syntax OK“ sagt |
| „no son pareja“ bei der Angabe eines Zertifikats | Zertifikat und Schlüssel gehören nicht zusammen, oder der Schlüssel hat ein Passwort |

Um die Plattform zu entfernen und Apache wie vorher zu hinterlassen: `sudo ./instalacion/desinstalar.sh`. Die anderen Sites bleiben aktiv.

## Was getestet wurde

In Containern mit Ubuntu 26.04, Apache 2.4.66, Icecast auf Port 8000 und MariaDB mit einer gemeinsam genutzten `latin1`-Datenbank: die Fälle 1 bis 4, erneute Installation, Aktualisierung und Deinstallation. Die Datenbank mit Präfix auch mit MySQL 8.4. Let's Encrypt neben anderen Sites wurde nicht getestet, weil man dafür eine öffentliche Domain braucht.
