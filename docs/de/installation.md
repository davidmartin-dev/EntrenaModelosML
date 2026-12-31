# Installation von EntrenaModelosML

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../instalacion.md).

Es gibt zwei Wege, die Plattform auf dem Server der Schule zu installieren. Beide liefern dasselbe Ergebnis: die Website mit HTTPS, die Prozesse, die die Modelle trainieren, und die Sicherungen.

- **[Klassische Installation](installation-classic.md)**: Apache und systemd auf Debian oder Ubuntu.
- **[Installation mit Docker](installation-docker.md)**: Container mit Caddy.

Läuft auf dem Server schon Apache mit anderen Websites, MySQL ohne Root-Zugang oder sind Ports belegt, lies auch **[Auf einem bereits genutzten Server installieren](installation-existing-server.md)**.

Um die Plattform auf einem Windows-PC ohne Server kennenzulernen, gibt es den [Schnelltest unter Windows](windows-trial.md). Er ist nur zum Ausprobieren, nicht für den Unterricht.

| | Klassisches Paket | Docker-Paket |
|---|---|---|
| Für wen | Ein Debian-/Ubuntu-Server, eigens dafür oder mit anderen Websites | Ein Server, der schon Docker nutzt, oder zum Ausprobieren |
| Webserver | Apache mit HTTPS | Caddy mit HTTPS |
| Datenbank | SQLite oder MySQL/MariaDB, lokal oder extern | SQLite oder MariaDB im Container (oder externes MySQL) |
| Dienste | systemd: `entrenamodelosml-web` und `entrenamodelosml-trabajador` | Container `api`, `trabajadores`, `caddy` und `mysql` |
| Dauer (getestet) | 2 min (SQLite, ohne Netze) · 4 min (MySQL, mit Netzen) | 4,5 min für das Image + weniger als 1 min für den Start |

Die Zeiten wurden auf einem frisch installierten Ubuntu 26.04 mit 4 Kernen und guter Verbindung gemessen. Bei langsamer Verbindung zählt vor allem das Herunterladen von TensorFlow (etwa 600 MB).

## Voraussetzungen

- Ubuntu 24.04 oder neuer, oder Debian 12 oder neuer. Getestet auf Ubuntu 26.04 (Python 3.14).
- Mindestens 4 GB RAM; empfohlen sind 8 GB für die neuronalen Netze und 16 GB für 30 Projekte in der Warteschlange.
- Mindestens 2 Kerne (4 oder mehr empfohlen) und 10 GB freier Speicherplatz, dazu die Daten.
- Internetverbindung während der Installation. Danach funktioniert die Plattform ohne Internet.
- Optional: eine NVIDIA-GPU mit Treiber (`nvidia-smi` muss funktionieren).

**Warum HTTPS nötig ist:** Der Browser erlaubt Kamera und Mikrofon nur auf HTTPS-Seiten (oder auf `localhost`). Ohne HTTPS können die Schülerinnen und Schüler im Browser weder Ton aufnehmen noch fotografieren.

## Die Plattform außerhalb der Schule öffnen (NAT und HTTPS)

Normalerweise wird die Plattform nur im Schulnetz benutzt, und so wird sie auch installiert. Soll die Klasse von zu Hause hineinkommen, muss der Server aus dem Internet erreichbar sein. Er steht fast immer hinter dem Router der Schule (NAT), deshalb braucht es drei Dinge.

### 1. Ein öffentlicher Name

Der Server braucht eine Domain, die auf die öffentliche IP der Schule zeigt, zum Beispiel `ml.micentro.es`.

- Hat die Schule eine eigene Domain, bitte die zuständige Person, einen `A`-Eintrag mit der öffentlichen IP anzulegen.
- Ändert sich die öffentliche IP, nutze einen dynamischen DNS-Dienst, den der Router aktualisieren kann.
- Die öffentliche IP siehst du, wenn du vom Server aus eine beliebige „Wie ist meine IP“-Seite öffnest.

### 2. Ports im Router weiterleiten

Leite im Router (oder in der Firewall der Schule) die Ports **TCP 80 und 443** der öffentlichen IP an die lokale IP des Servers weiter, zum Beispiel `192.168.1.50`. Port 80 wird gebraucht, um das Zertifikat von Let's Encrypt zu holen und zu erneuern und um Aufrufe über `http://` auf HTTPS umzuleiten.

- Gib dem Server eine feste lokale IP (oder eine Reservierung im DHCP), damit die Weiterleitung nicht abreißt.
- **CGNAT:** Teilt der Anbieter die öffentliche IP auf mehrere Kunden auf, lassen sich keine Ports öffnen. Dann musst du eine öffentliche IP anfordern oder einen Tunnel nutzen (zum Beispiel Cloudflare Tunnel oder Tailscale Funnel), der den Server ohne offene Ports veröffentlicht.
- **In der Schule:** Manche Router lassen den Zugriff auf die eigene öffentliche IP von innen nicht zu (*NAT loopback* oder *hairpin*). Funktioniert `https://ml.micentro.es` von zu Hause, aber nicht im Klassenraum, lege im DNS der Schule einen Eintrag an, der diesen Namen auf die lokale IP des Servers lenkt. Zum Testen genügt auch eine Zeile in `/etc/hosts` eines Rechners.

### 3. Ein echtes Zertifikat

Stehen Name und Ports bereit, fordere ein Zertifikat von Let's Encrypt an. Es ist kostenlos und erneuert sich selbst:

- Klassisches Paket: `--https letsencrypt` (siehe [instalacion-clasica.md](installation-classic.md#die-plattform-außerhalb-der-schule-öffnen)).
- Docker: `EMML_TLS=deine-email` (siehe [instalacion-docker.md](installation-docker.md#die-plattform-außerhalb-der-schule-öffnen)).

Bei einem selbst signierten Zertifikat müsste jeder Browser von außen eine Warnung bestätigen, und manche Handys erlauben die Kamera nicht.

### Vor dem Öffnen: Sicherheit

- Verwende lange Passwörter für die Konten der Lehrkräfte und der Verwaltung. Die Begrenzung der Versuche (`[seguridad]` in `config.toml`) bremst, wer Passwörter durchprobiert.
- Schalte ab, dass Schülerinnen und Schüler mit dem Gruppencode Projekte anlegen, wenn ihr das nicht nutzt: `alta_alumnado = false` in `[general]`.
- Öffne nur die Ports 80 und 443. Bei der klassischen Installation mit `ufw`: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. Öffne niemals Port 8000 oder den Port 3306 von MySQL.
- Halte System und Plattform aktuell (`sudo apt upgrade` und `actualizar.sh` oder `docker compose up -d --build`).
- Schalte in der Verwaltung die tägliche Sicherung ein und bewahre Kopien außerhalb des Servers auf (`copia.sh exportar`).
- Sieh ab und zu nach den fehlgeschlagenen Anmeldungen, die die Übersicht der Verwaltung zeigt.
- Denk an die DSGVO: Fotos und Stimmen der Schülerinnen und Schüler sind personenbezogene Daten. Stelle in der Verwaltung den Ablauf der Projekte ein.

## Häufige Probleme

Jede Anleitung hat ihre eigene Problemtabelle: [klassisch](installation-classic.md#häufige-probleme) und [Docker](installation-docker.md#häufige-probleme). Die häufigsten in beiden Fällen:

- **Der Browser erlaubt Kamera oder Mikrofon nicht:** Geh über `https://` hinein, nicht über `http://`.
- **„Die Plattform antwortet noch nicht“:** Sieh in `journalctl -u entrenamodelosml-web` (klassisch) oder `docker compose logs api` (Docker) nach.
- **Ein Training bleibt „in der Warteschlange“:** Prüfe, ob der Dienst der Trainingsprozesse läuft.
- **Fehler 413 beim Importieren einer großen .zip-Datei:** Die Grenze von Apache und Caddy liegt bei 1 GB; dazu kommt das Kontingent des Projekts.
- **pip scheitert mit `CERTIFICATE_VERIFY_FAILED`:** Das Netz untersucht HTTPS. Installiere das Zertifikat der Schule im System (`/usr/local/share/ca-certificates/` und `update-ca-certificates`) und setze vor der Installation `PIP_CERT=/etc/ssl/certs/ca-certificates.crt`.

## Tests der Phase 8

Alle Tests liefen auf einem frisch installierten Ubuntu 26.04 in Containern. Beim klassischen Paket kam ein Ersatz für `systemctl` zum Einsatz, weil der Testrechner systemd nicht in einem Container starten kann.

| Test | Ergebnis |
|---|---|
| Klassisch, SQLite, ohne Netze, 16 GB | In 2 min installiert. Getestet: `copia.sh` (erstellen, auflisten, exportieren und wiederherstellen), `actualizar.sh`, `desinstalar.sh`, Neuinstallation mit den Daten und `--purgar` |
| Klassisch, MySQL (vom Skript installiertes MariaDB 11.8), mit Netzen, 16 GB | In 4 min installiert. Vollständiger Durchlauf im Browser |
| Docker, SQLite, Grenze von 8 GB | Image in 4,5 min, Start in 13 s. Das Profil erkennt 8 GB. Vollständiger Durchlauf, Sicherung und Erhalt der Daten nach `down`/`up` |
| Docker, MariaDB, 16 GB | Start in 21 s. Vollständiger Durchlauf und Sicherung |

Der vollständige Durchlauf ist `tests/e2e/recorrido_fase8.mjs` und läuft immer über HTTPS:

1. Der vom Installationsprogramm angelegte Administrator meldet sich an.
2. Er legt ein Bildprojekt an und importiert 180 Blumenfotos.
3. Eine Schülerin oder ein Schüler geht in das Projekt.
4. Ein Modell wird mit MobileNet in 35 bis 45 s trainiert.
5. Es wird mit dem Foto einer Sonnenblume getestet: Heraus kommt „girasol 100 %“.

Die Browserkonsole zeigt keine Fehler.

Die GPU-Variante wurde nicht getestet: Der Testrechner hat keine GPU.
