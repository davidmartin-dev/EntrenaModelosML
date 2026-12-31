# Auf 2.0 und 2.1 aktualisieren

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../actualizar-2.0.md).

Hast du schon 2.1.1, geh direkt zu [Von 2.1.1 auf 2.1.2](#von-211-auf-212). Mit 2.1.0 geh zu [Von 2.1.0 auf 2.1.2](#von-210-auf-212). Mit 2.0 geh zu [Von 2.0 auf 2.1](#von-20-auf-21). Der Rest der Anleitung ist für alle, die von 1.0 kommen; sie können in einem Schritt auf 2.1 wechseln.

2.0 wird über 1.0 installiert, ohne dass etwas verloren geht: Konten, Passwörter, Gruppen, Projekte, Beispiele, Modelle und Downloads bleiben gleich. Die Datenbank aktualisiert sich selbst. Diese Anleitung sagt, was sich ändert, wie man aktualisiert und wie man notfalls zurückkehrt.

## Was 2.0 bringt

- **Projekte mit Zahlen** (Sensoren) mit vier neuen Algorithmen: Entscheidungsbaum, Random Forest, nächste Nachbarn und kleines neuronales Netz. Sie sind schon aktiviert.
- **Neue Downloads:** MicroPython (ESP32 und Raspberry Pi Pico) und maßgeschneiderter C-Code für die Platinen, kleiner und schneller.
- **Mehrere Schulen** auf demselben Server, mit der Rolle **Schulleitung**. Mit einer einzigen Schule bleibt alles wie in 1.0 (siehe [multicentro.md](multi-school.md)).
- **Neun Sprachen** in der Oberfläche und in den Downloads: Neu sind Deutsch, Französisch, Italienisch und Portugiesisch. Die Handbücher gibt es auf Spanisch und Englisch.
- **Protokoll:** Aufzeichnung der Benutzeraktivität mit Filtern, für Verwaltung und Leitung (siehe [administracion.md](administration.md#protokoll)).
- **Bereits genutzte Server:** Das Installationsprogramm lässt andere Apache-Websites in Ruhe und erlaubt ein Präfix für die Tabellen (siehe [instalacion-servidor-existente.md](installation-existing-server.md)).
- Optionale **experimentelle Module** („Versteht Sätze“, „Geräuscherkenner für Platinen“, ESP-NN und ESP-DL). Sie installieren sich nicht selbst: siehe [administracion.md](administration.md#module).

Die vollständige Liste steht im [CHANGELOG](../../CHANGELOG.md).

Die Voraussetzungen ändern sich nicht: dasselbe System, derselbe Speicher und dieselben Python-Abhängigkeiten.

## Vor dem Aktualisieren

1. Gib den Lehrkräften Bescheid: Die Plattform steht ein bis zwei Minuten still. Am besten außerhalb des Unterrichts und ohne laufende Trainings (*Übersicht → Warteschlange*).
2. Mach eine Sicherung und bewahre sie außerhalb des Servers auf. `actualizar.sh` macht selbst noch eine, aber es ist gut, eine zur Hand zu haben:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # klassische Installation
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Aktualisieren

**Klassische Installation** (im Ordner, in den du den Code heruntergeladen hast):

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker:**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

Beim Start durchläuft die Datenbank zwei Migrationen:

- 0007 ergänzt die Spalten der Projekte mit Zahlen;
- 0008 legt die Tabelle der Schulen an und ordnet alle Konten, Gruppen und Projekte einer Schule namens **„Centro por defecto“** zu.

Melde dich als Administrator an und prüfe die Version unter *Verwaltung → Server* (2.1.2).

## Von 2.1.1 auf 2.1.2

Im Ordner des Codes:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # klassische Installation
docker compose up -d --build              # Docker, im Ordner docker/
```

Es gibt keine Migrationen der Datenbank, `config.toml` gilt weiter und die trainierten Modelle auch. Danach:

1. Lade die Seite in jedem Browser mit Strg + F5 neu. Sonst fehlen vielleicht die Symbole, oder es erscheint ein Text wie „recursos.numeros_n“, bis der Browser die Dateien erneuert.
2. **Nur wenn du ESP-DL nutzt**, lade `espdl-0.2.1.zip` unter *Verwaltung → Module* mit angekreuztem *Ersetzen, falls schon installiert* hoch und klicke auf die Schaltfläche zum Installieren seiner Pakete, falls das mit 0.2.0 nicht ging. Die anderen Module ändern sich nicht.

Zurück zu 2.1.1: `git checkout v2.1.1` und derselbe Befehl zum Aktualisieren. Die Datenbank ist dieselbe.

## Von 2.1.0 auf 2.1.2

**Prüfe vorher den Ablauf jeder Schule** unter *Meine Schule → Ablauf und Speicher* (das sieht die Leitung). Bis 2.1.0 griff er nicht, wenn der Ablauf der Installation abgeschaltet war, was am Anfang so ist. Seit 2.1.1 greift er, und in der ersten Minute nach dem Aktualisieren werden ungenutzte Projekte archiviert und **solche, die schon länger als festgelegt archiviert waren, endgültig gelöscht**. Um die Liste vorher zu sehen, ohne etwas zu ändern:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # klassische Installation
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, im Ordner docker/
```

Soll nichts gelöscht werden, trage bei den Löschtagen der Schule 0 ein.

Danach, im Ordner des Codes:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # klassische Installation
docker compose up -d --build              # Docker, im Ordner docker/
```

Es gibt keine Migrationen der Datenbank, `config.toml` gilt weiter, und neu zu installieren ist nur ein Modul, ESP-DL, falls du es nutzt (siehe voriger Abschnitt). `actualizar.sh` kann eine neuere Version von FastAPI installieren, der Server braucht also Internet. Lade die Seite in jedem Browser mit Strg + F5 neu.

Zurück zu 2.1.0: `git checkout v2.1.0` und derselbe Befehl zum Aktualisieren. Die Datenbank ist dieselbe, aber vom Ablauf gelöschte Projekte kommen nur mit der vorherigen Sicherung zurück.

## Von 2.0 auf 2.1

Prüfe vorher den Ablauf der Schulen, wie im vorigen Abschnitt erklärt.

Der Befehl ist derselbe, im Ordner des Codes:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # klassische Installation
docker compose up -d --build              # Docker, im Ordner docker/
```

Es gibt weder Migrationen der Datenbank noch Änderungen in `config.toml`, und die trainierten Modelle gelten weiter. Danach:

1. Lade die Seite in jedem Browser mit Strg + F5 neu, wenn du die neuen Schaltflächen nicht siehst.
2. Um Modelle auf Platinen zu bringen, installiere unter *Verwaltung → Module* die .zip-Dateien der Version, ohne sie zu entpacken (siehe [die experimentellen Module](../../modulos-experimentales/README.md)). Zum Aufzeichnen von Daten mit den Platinen braucht man keines. Installiere nur, was du benutzen wirst:

| Platine | Module |
| --- | --- |
| micro:bit V2, ohne Kit | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, eigene Wörter | `audio_palabras` (braucht TensorFlow) und `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Arduino-UNO-R4-WiFi-Kit | `numeros_kit_arduino` y `kit_arduino` |
| micro:bit-V2-Kit | `numeros_kit_microbit` y `kit_microbit` |

Hast du eines vor der endgültigen Version ausprobiert, installiere die .zip-Datei von 2.1.2 darüber.

Zurück zu 2.0: `git checkout v2.0.1` und `sudo ./instalacion/actualizar.sh`. Die Datenbank ist dieselbe. Entferne vorher die installierten Module aus der Tabelle, denn sie brauchen 2.1.

## Von einer Testversion

Von 2.0.0rc1, rc2 oder rc3 auf 2.1.2, im Ordner des Codes:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # klassische Installation
docker compose up -d --build              # Docker, im Ordner docker/
```

`git pull` geht nicht, wenn der Code auf einem Tag steht („You are not currently on a branch“). Daten und `config.toml` bleiben erhalten. Es gibt keine neuen Migrationen.

`actualizar.sh` rührt Apache nicht an. Ist bei der Installation von rc1 eine andere Website des Servers verschwunden, folge der Problemtabelle in [instalacion-servidor-existente.md](installation-existing-server.md#häufige-probleme).

## Nach dem Aktualisieren

1. **Gib der Schule einen Namen:** *Verwaltung → Schulen*, Stift bei „Centro por defecto“. Den Namen sehen nur Verwaltung und Leitung.
2. Soll der Server **weitere Schulen** bedienen, lege sie an und gib ihnen ein Leitungskonto (siehe [multicentro.md](multi-school.md)). Sonst ist nichts weiter zu tun: Eine einzige Schule läuft wie in 1.0.
3. Prüfe unter *Verwaltung → Module*, ob die Algorithmen für Zahlen aktiviert sind (das sind sie von Anfang an), und installiere auf Wunsch experimentelle Module.
4. 2.0 **hält die Aktivität der Benutzer fest**, mit ihrer IP-Adresse (siehe [Protokoll](administration.md#protokoll)). Aufbewahrt wird sie ein Jahr; für eine andere Frist ergänze in `config.toml` `[auditoria]` und `conservar_meses`. Hattest du die Seite *Nutzungsbedingungen und Datenschutz* geändert (`locales/paginas/terminos.*.md`), ergänze den Abschnitt „Registro de actividad“.
5. Optional: Unter *Mein Profil* kann jede Lehrkraft eine der neuen Sprachen wählen.

Mit 1.0 trainierte Modelle lassen sich weiter testen und herunterladen, auch in den neuen Sprachen. Neu trainieren ist nicht nötig.

## Sicherungen von 1.0

Eine mit 1.0 erstellte Sicherung lässt sich in einer leeren 2.0 wiederherstellen (`copia.sh restaurar` oder in Docker `entrenamodelosml copia restaurar`). Ihr ganzer Inhalt kommt in das „Centro por defecto“. Umgekehrt geht es nicht: Eine Sicherung von 2.0 lässt sich nicht in 1.0 wiederherstellen.

## Zurück zu 1.0

Sollte etwas schiefgehen, kehrt man mit der Sicherung von vor dem Aktualisieren zu 1.0 zurück. `actualizar.sh` legt sie in `/var/lib/entrenamodelosml/copias` mit Datum und Uhrzeit der Aktualisierung ab. Die Datenbank von 2.0 taugt nicht für 1.0, man muss also mit einer leeren Datenbank beginnen:

1. Geh zurück zum Code von 1.0: `git checkout v1.0.0`.
2. Leg die Datenbank von 2.0 beiseite:
   - SQLite: Halte die Dienste an und benenne `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` um (und die Dateien `-wal` und `-shm`, falls vorhanden);
   - MySQL oder MariaDB: Lege eine neue, leere Datenbank an und trage sie in `config.toml` ein.
3. Installiere 1.0 darüber (`sudo ./instalacion/actualizar.sh --sin-copia`) und stelle die vorherige Sicherung wieder her: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Was nach dem Aktualisieren mit 2.0 gemacht wurde (Projekte mit Zahlen, weitere Schulen), geht dabei verloren.

## Wie getestet wurde

Mit einer Installation von 1.0.0 mit Daten (Verwaltung, eine Lehrerin, eine Gruppe, ein Textprojekt mit trainiertem Modell), mit SQLite auf 2.0 aktualisiert:

- Verwaltung, Lehrerin und Klasse kommen mit ihren Passwörtern von 1.0 hinein;
- alles liegt im „Centro por defecto“, und die neuen Algorithmen erscheinen aktiviert;
- das Modell von 1.0 lässt sich testen und für TurboWarp, HTML, Python und MicroPython herunterladen (auf Deutsch);
- Projekte mit Zahlen lassen sich anlegen, und erneutes Training klappt;
- eine Sicherung von 1.0 lässt sich in einer leeren 2.0 wiederherstellen, und die Rückkehr zu 1.0 mit der vorherigen Sicherung klappt.

Mit MySQL 8.0 und MariaDB 10.11 wurde der Übergang der Datenbank von 1.0.0 auf 2.0.0 mit denselben Daten getestet: Passwörter, „Centro por defecto“, das Modell von 1.0, Trainings und Projekte mit Zahlen.

Von 2.0.1 auf 2.1.0, mit SQLite und denselben Schritten wie `actualizar.sh`: Die Text- und Zahlenmodelle von 2.0 geben dieselben Antworten und lassen sich ebenso herunterladen, die .zip-Dateien der Module lassen sich installieren, und nach der Rückkehr zu 2.0.1 läuft alles weiter.

Von 2.1.0 auf 2.1.1 und zurück, mit `actualizar.sh` und MariaDB auf Ubuntu 26.04 sowie mit Docker und SQLite, beides ohne TensorFlow: Ein Textmodell gibt dieselben Antworten, lässt sich in jeder Version neu trainieren, und der Ablauf einer Schule archiviert und löscht genau das, was `caducidad --revisar` angekündigt hat.

Von 2.1.1 auf 2.1.2 und zurück, mit MariaDB: mit `actualizar.sh` auf Ubuntu 26.04 und mit den Docker-Images, beides ohne TensorFlow. Das Textmodell gibt dieselben Antworten und lässt sich in jeder Version neu trainieren.

Nicht getestet: die Aktualisierung mit GPU und mit Docker und MySQL.
