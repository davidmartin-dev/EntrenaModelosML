# Klassische Installation (Apache + systemd)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../instalacion-clasica.md).

Für einen Debian- oder Ubuntu-Server. Hat er schon andere Websites in Apache, ein von anderen verwaltetes MySQL oder belegte Ports, folge auch [Auf einem bereits genutzten Server installieren](installation-existing-server.md). Sieh dir vorher die [Voraussetzungen](installation.md#voraussetzungen) an.

## Installieren

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

Das Installationsprogramm fragt das Nötige ab; jede Frage bringt in eckigen Klammern einen empfohlenen Wert mit. Um nichts beantworten zu müssen:

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

Am Ende zeigt es die Adresse der Website und das Passwort des Administrators (falls es eines erzeugt hat). **Ändere es nach der Anmeldung.**

Was es Schritt für Schritt tut:

1. Es prüft das System: Distribution, Python 3.11 oder neuer, Speicher, Festplatte, Kerne und NVIDIA-GPU.
2. Es installiert die Systempakete: Python, Apache, ffmpeg, MariaDB (wenn du MySQL wählst und keins da ist) und certbot (wenn du Let's Encrypt wählst).
3. Es legt den Systembenutzer `entrenamodelosml` und diese Ordner an:
   - `/opt/entrenamodelosml`: das Programm und seine Python-Umgebung (`venv`).
   - `/etc/entrenamodelosml`: `config.toml` und das HTTPS-Zertifikat.
   - `/var/lib/entrenamodelosml`: die Daten (Projekte, Modelle, Sicherungen und Protokolle).
4. Es installiert das Programm in der Python-Umgebung. Forderst du die Netze an, installiert es auch TensorFlow für die CPU oder, falls vorhanden, für die GPU.
5. Es schreibt `config.toml` mit dem für den Server empfohlenen **Ressourcenprofil**. 16 GB und 4 Kerne ergeben zum Beispiel das Profil „mittel“: 2 Trainingsprozesse, höchstens 200 Epochen und 500 MB pro Projekt.
6. Es legt die Datenbank und den Administrator an und lädt die vortrainierten Netze herunter (MobileNet und YAMNet).
7. Es richtet die systemd-Dienste und die Apache-Site mit HTTPS ein. Apache liefert die Website aus und reicht `/api/` an den Python-Server auf `127.0.0.1:8000` weiter (oder den nächsten freien Port). Vorhandene Apache-Sites bleiben unberührt.

Optionen (auch als Umgebungsvariablen `EMML_*`):

| Option | Was es tut |
|---|---|
| `--si` | Nichts fragen: nimmt die Angaben und, wenn etwas fehlt, den empfohlenen Wert |
| `--bd sqlite\|mysql` | Datenbank. Standard ist MySQL, wenn es schon einen MySQL- oder MariaDB-Server gibt, sonst SQLite |
| `--dominio NOMBRE` | Name, unter dem man im Klassenraum hineinkommt. Standard ist der Name des Rechners |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (Standard) genügt für das Schulnetz: Der Browser verlangt beim ersten Mal eine Bestätigung. `letsencrypt` braucht eine öffentliche Domain und offene Ports 80 und 443 (mit `--correo`) |
| `--certificado`, `--clave-certificado` | Verwendet ein Zertifikat, das der Server schon hat (vollständiger Pfad beider Dateien) |
| `--puerto-web N` | Port der Website. Standard ist 443 (80 ohne HTTPS) |
| `--puerto-interno N` | Interner Port zwischen Apache und der Plattform. Standard ist 8000 oder der nächste freie |
| `--redes si\|no` | Installiert TensorFlow für die neuronalen Netze. Empfohlen ab 8 GB RAM |
| `--gpu auto\|si\|no` | Verwendet die NVIDIA-GPU, falls vorhanden |
| `--admin USUARIO` | Erster Administrator. Das Passwort kommt aus `EMML_CLAVE_ADMIN`; fehlt es, wird es abgefragt (oder mit `--si` erzeugt) |
| `--sin-pesos` | Lädt die vortrainierten Netze nicht herunter (das geschieht beim ersten Gebrauch) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | MySQL-Daten. Ist der Server `localhost`, legt das Installationsprogramm Datenbank und Benutzer an |
| `--mysql-existente` | Verwendet eine vorhandene Datenbank und einen vorhandenen Benutzer, ohne das Root-Passwort von MySQL zu brauchen |
| `--mysql-prefijo TEXTO` | Stellt diesen Text vor jeden Tabellennamen, um die Datenbank zu teilen (zum Beispiel `ml_`) |

Das Installationsprogramm lässt sich erneut ausführen: `config.toml`, die Daten und die Datenbank bleiben erhalten. Sein Protokoll liegt in `/var/log/entrenamodelosml-instalacion.log`; nur root kann es lesen, denn es kann das erzeugte Passwort enthalten.

**Selbst signiertes Zertifikat:** Es gilt für `NOMBRE`, `localhost` und die IPs des Servers und ist 10 Jahre gültig. Damit keine Warnung erscheint, installiere `/etc/entrenamodelosml/tls/certificado.pem` als vertrauenswürdiges Zertifikat auf den Rechnern im Klassenraum. Du kannst dort auch das Zertifikat der Schule ablegen, mit seinem Schlüssel in `clave.pem`.

## Täglicher Gebrauch

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # die Trainings ansehen
sudo systemctl restart entrenamodelosml-trabajador     # nach dem Ändern der Trainingsprozesse in der Verwaltung
```

## Sicherungen

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # erstellen (bei laufender Plattform)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # erstellen und auf ein Laufwerk kopieren
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- Die Sicherungen liegen in `/var/lib/entrenamodelosml/copias`. Sie enthalten die Datenbank und alle Dateien und funktionieren für SQLite und MySQL.
- **Das Wiederherstellen löscht den aktuellen Stand:** Es fragt nach, hält die Dienste an und startet sie wieder.
- Die automatische tägliche Sicherung schaltest du in der Oberfläche ein (Verwaltung → Sicherungen).

## Aktualisieren

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Antwortet `git pull` mit „You are not currently on a branch“, steht der Code auf einer bestimmten Version. Wähle die neue über ihr Tag, zum Beispiel `git fetch --tags && git checkout v2.1.2`, und führe danach `actualizar.sh` aus.

Das geschieht der Reihe nach:

1. eine Sicherung (`--sin-copia`, um sie zu überspringen);
2. es hält die Dienste an und kopiert das neue Programm;
3. es aktualisiert die Python-Abhängigkeiten (TensorFlow bleibt, falls vorhanden) und das Schema der Datenbank;
4. es startet wieder.

`config.toml`, die Daten und die Apache-Site bleiben unberührt. Geht etwas schief, starten die Dienste wieder.

## Deinstallieren

```bash
sudo ./instalacion/desinstalar.sh             # entfernt Programm, Dienste und Site; Daten und Konfiguration bleiben
sudo ./instalacion/desinstalar.sh --purgar    # LÖSCHT zusätzlich Daten, Sicherungen, Konfiguration, Tabellen der Datenbank und Benutzer
```

Ohne `--purgar` stellt ein neuer Lauf von `instalar.sh` die Plattform mit allen Daten wieder her.

## Später von SQLite zu MySQL wechseln

Unter Verwaltung → Datenbank wird alles nach MySQL kopiert. Danach trägst du die angezeigte Zeile in `config.toml` ein und startest die Dienste neu. Siehe [administracion.md](administration.md).

## Die Plattform außerhalb der Schule öffnen

Lies zuerst [Die Plattform außerhalb der Schule öffnen](installation.md#die-plattform-außerhalb-der-schule-öffnen-nat-und-https). Danach, wenn die öffentliche Domain auf den Router zeigt und die Ports 80 und 443 an den Server weitergeleitet werden:

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

Das Installationsprogramm holt das Zertifikat mit certbot und richtet Apache mit Umleitung auf HTTPS ein. Das Zertifikat erneuert sich über den Timer `certbot.timer` selbst; das kannst du mit `sudo certbot renew --dry-run` prüfen.

War die Plattform schon mit dem selbst signierten Zertifikat installiert, kannst du das Installationsprogramm mit diesen Optionen erneut ausführen: Daten und Konfiguration bleiben erhalten.

### Nur bestimmte IP-Adressen zulassen

Wird die Plattform nur aus der Schule oder zusätzlich von einem bekannten Ort benutzt, kannst du sie für das übrige Internet schließen. Füge in `/etc/apache2/sites-available/entrenamodelosml.conf` innerhalb des `<VirtualHost>` mit `DocumentRoot` vor `</VirtualHost>` ein:

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Ersetze die Adressen durch das Schulnetz und die öffentlichen IPs, die hineindürfen, und übernimm die Änderung:

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

Von jeder anderen Adresse antwortet Apache mit „Forbidden“ (403). `actualizar.sh` rührt diese Datei nicht an, aber `instalar.sh` schreibt sie neu: Führst du es wieder aus, wiederhole die Änderung.

## Häufige Probleme

| Was passiert | Was tun |
| --- | --- |
| Der Browser erlaubt weder Kamera noch Mikrofon | Geh über `https://` hinein, nicht über `http://`. Bestätige beim selbst signierten Zertifikat beim ersten Mal die Warnung oder installiere `/etc/entrenamodelosml/tls/certificado.pem` als vertrauenswürdiges Zertifikat auf den Rechnern |
| „Die Plattform antwortet noch nicht“ am Ende der Installation | `sudo journalctl -u entrenamodelosml-web -n 50`. Steht dort, dass Port 8000 belegt ist, nutzt ihn ein anderes Programm: Führe `instalar.sh` noch einmal aus, dann wird ein anderer gewählt (siehe [belegte Ports](installation-existing-server.md#fall-3-belegte-ports)) |
| Apache meldet „503 Service Unavailable“ | Der Webdienst steht: `sudo systemctl restart entrenamodelosml-web`, dann sieh in sein Protokoll |
| Ein Training bleibt „in der Warteschlange“ | `sudo systemctl status entrenamodelosml-trabajador`. Die Verwaltung (Reiter *Server*) zeigt, ob sich die Trainingsprozesse melden |
| Ich habe die Trainingsprozesse in der Verwaltung geändert, aber es passiert nichts | `sudo systemctl restart entrenamodelosml-trabajador` |
| Fehler 413 beim Importieren einer großen .zip-Datei | Die Grenze von Apache liegt bei 1 GB (`LimitRequestBody` in der Site). Dazu kommt das Kontingent des Projekts |
| pip scheitert mit `CERTIFICATE_VERIFY_FAILED` | Das Schulnetz untersucht HTTPS. Kopiere sein Zertifikat nach `/usr/local/share/ca-certificates/`, führe `sudo update-ca-certificates` aus und wiederhole mit `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` bekommt das Zertifikat nicht | Die Domain muss auf die öffentliche IP der Schule zeigen, und der Router muss Port 80 an den Server weiterleiten. Prüfe von außerhalb (zum Beispiel über mobile Daten), ob `http://ml.micentro.es` ankommt |
| Auf der Festplatte ist kein Platz | Die Daten liegen in `/var/lib/entrenamodelosml`. Sieh nach alten Sicherungen (`copias/`) und dem Ablauf der Projekte in der Verwaltung |
| Ich habe das Passwort des Administrators vergessen | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` legt einen weiteren Administrator an; mit ihm kannst du das Passwort des ersten ändern |

Protokolle:

- Die Plattform schreibt in das systemd-Journal (`journalctl -u entrenamodelosml-web` und `-u entrenamodelosml-trabajador`) und in `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. Die Aktivität der Benutzer steht getrennt in `registros/auditoria-AAAA-MM.log` (siehe [Protokoll](administration.md#protokoll)).
- Die Installation wird in `/var/log/entrenamodelosml-instalacion.log` festgehalten.
- Apache schreibt in `/var/log/apache2/entrenamodelosml-*.log`.
