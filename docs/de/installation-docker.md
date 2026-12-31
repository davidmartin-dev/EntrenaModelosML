# Installation mit Docker (Caddy + Container)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../instalacion-docker.md).

Für einen Server, der schon Docker nutzt, oder um die Plattform auszuprobieren, ohne am System etwas zu ändern. Sieh dir vorher die [Voraussetzungen](installation.md#voraussetzungen) an.

Nötig ist Docker mit dem Plugin `compose` (Docker Engine 24 oder neuer).

## Installieren

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML/docker
cp .env.ejemplo .env
nano .env                                  # Domain, Passwort des Administrators, Trainingsprozesse …
docker compose up -d --build               # mit SQLite
```

Trage für MariaDB in `.env` die Zeile `EMML_BD_URL=mysql+pymysql://entrenamodelosml:CLAVE@mysql/entrenamodelosml?charset=utf8mb4` ein, wobei `CLAVE` dein `EMML_MYSQL_CLAVE` ist, und starte mit:

```bash
docker compose --profile mysql up -d --build
```

Bei einer vorhandenen MySQL-Datenbank, die sich mehrere Anwendungen teilen, setze auch `EMML_BD_PREFIJO` (siehe [MySQL ohne Root](installation-existing-server.md#mit-docker)).

Mit einer NVIDIA-GPU braucht es das NVIDIA Container Toolkit. Setze `EMML_VARIANTE=gpu` in `.env` und starte mit:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Die Website liegt unter `https://EMML_DOMINIO/`.

## Container und Volumes

| Container | Was es tut |
|---|---|
| `api` | Website und API (Port 8000, nur im Docker-Netz). Beim Start richtet er die Datenbank ein und legt den Administrator aus `.env` an, falls es ihn nicht gibt |
| `trabajadores` | Die Trainingswarteschlange: `EMML_TRABAJADORES` Prozesse |
| `caddy` | HTTPS auf den Ports 80 und 443. Mit `EMML_TLS=internal` nutzt er sein eigenes Zertifikat (lokales Netz), mit einer E-Mail-Adresse Let's Encrypt |
| `mysql` | MariaDB 11.8, nur mit `--profile mysql` |

| Volume | Enthält |
|---|---|
| `datos` | Projekte, Modelle, Sicherungen, SQLite und vortrainierte Netze |
| `config` | `config.toml` (wird beim ersten Mal angelegt) |
| `caddy` | Zertifikate von Caddy |
| `mysql` | Datenbank von MariaDB |

Was in `.env` steht, geht vor `config.toml`: die Datenbank und die Trainingsprozesse. Die Einstellungen in der Oberfläche gehen vor beidem.

## Bilder

Das Image wird mit `docker/Dockerfile` auf Basis von Ubuntu 26.04 gebaut. Es gibt drei Varianten:

- `cpu`: mit TensorFlow für die CPU. Belegt komprimiert 1 GB und auf der Festplatte 4,4 GB.
- `gpu`: mit TensorFlow und CUDA.
- `basica`: ohne neuronale Netze, nur scikit-learn.

Die vortrainierten Netze stecken im Image, daher braucht man für sie kein Internet. Untersucht das Schulnetz HTTPS mit einem eigenen Zertifikat, gib es beim Bauen mit:

```bash
docker build -f docker/Dockerfile --secret id=ca,src=/ruta/ca-del-centro.crt -t entrenamodelosml:cpu ..
```

## Täglicher Gebrauch, Sicherungen und Aktualisierung

```bash
docker compose logs -f trabajadores                    # die Trainings ansehen
docker compose exec api entrenamodelosml copia crear   # Sicherung im Volume datos (/datos/copias)
docker compose exec api entrenamodelosml copia listar
docker compose cp api:/datos/copias/copia-...zip .     # eine Sicherung aus dem Container holen

git pull && docker compose up -d --build               # aktualisieren (das Schema wird beim Start aktualisiert)

# wiederherstellen (löscht den aktuellen Stand)
docker compose stop trabajadores
docker compose exec api entrenamodelosml copia restaurar copia-...zip --forzar
docker compose restart api trabajadores
```

Antwortet `git pull` mit „You are not currently on a branch“, wähle die neue Version über ihr Tag, zum Beispiel `git fetch --tags && git checkout v2.1.2`, und wiederhole `docker compose up -d --build`.

Beim Deinstallieren behält `docker compose down` die Volumes. `docker compose down -v` löscht auch die Volumes: **alle Daten**.

## Die Plattform außerhalb der Schule öffnen

Lies zuerst [Die Plattform außerhalb der Schule öffnen](installation.md#die-plattform-außerhalb-der-schule-öffnen-nat-und-https). Trage danach, wenn die öffentliche Domain auf den Router zeigt und die Ports 80 und 443 an den Server weitergeleitet werden, in `.env` ein:

```bash
EMML_DOMINIO=ml.micentro.es
EMML_TLS=tic@micentro.es        # eine E-Mail-Adresse statt „internal“: Caddy holt das Zertifikat bei Let's Encrypt
```

Starte danach Caddy mit `docker compose up -d` neu. Caddy erneuert das Zertifikat selbst und speichert es im Volume `caddy`.

## Häufige Probleme

| Was passiert | Was tun |
| --- | --- |
| Der Browser erlaubt weder Kamera noch Mikrofon | Geh über `https://` hinein. Mit `EMML_TLS=internal` warnt der Browser beim ersten Mal. Um das zu vermeiden, installiere auf den Rechnern die Zertifizierungsstelle von Caddy: `docker compose cp caddy:/data/caddy/pki/authorities/local/root.crt .` |
| `api` wird nicht *healthy* | `docker compose logs api`. Erscheint bei MariaDB „La base de datos no responde“, prüfe `EMML_BD_URL` und ob `EMML_MYSQL_CLAVE` in beiden Zeilen gleich ist |
| Ich habe `EMML_MYSQL_CLAVE` geändert, und es verbindet sich nicht mehr | MariaDB nutzt das Passwort nur beim Anlegen des Volumes. Ändere es innen (`docker compose exec mysql mariadb -uroot -p`) oder lege das Volume `mysql` neu an (löscht die Datenbank) |
| Die Ports 80 oder 443 sind belegt | Ein anderer Webserver nutzt sie. Ändere `EMML_PUERTO_HTTP` und `EMML_PUERTO_HTTPS` in `.env` oder halte diesen Server an |
| Ein Training bleibt „in der Warteschlange“ | `docker compose ps` y `docker compose logs trabajadores` |
| Ich habe die Trainingsprozesse in der Verwaltung geändert, aber es passiert nichts | `docker compose restart trabajadores` (`.env` geht vor, wenn `EMML_TRABAJADORES` einen Wert hat) |
| Das Image lässt sich nicht bauen: `CERTIFICATE_VERIFY_FAILED` | Das Netz untersucht HTTPS: Baue mit `--secret id=ca,src=ca-del-centro.crt` (siehe [Images](#bilder)) |
| Docker Hub antwortet „too many requests“ | Warte ein paar Minuten oder melde dich mit `docker login` an |
| Ich habe das Passwort des Administrators vergessen | `docker compose exec -e ENTRENAMODELOSML_CLAVE_ADMIN=nueva-clave api entrenamodelosml crear-admin otro_admin` legt einen weiteren Administrator an; mit ihm kannst du das Passwort des ersten ändern |
