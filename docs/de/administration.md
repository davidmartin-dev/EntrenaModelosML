# Verwaltungsoberfläche

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../administracion.md).

Nur Konten mit der Rolle Administrator sehen sie, unter *Verwaltung*. Sie ist in Reiter gegliedert. Die Leitung jeder Schule hat ihre eigene Ansicht, *Meine Schule* (siehe unten). Alle Bildschirme stehen auch im [Bildführer](visual-guide.md#5-verwaltung).

Alle Tabellen lassen sich mit einem Klick auf einen Spaltentitel sortieren; ein weiterer Klick kehrt die Reihenfolge um. Reihenfolge, Suche und Seite bleiben bis zur Abmeldung gemerkt.

## Konten und Projekte

Lehrkräfte, Leitungen und Administratoren mit ihren Ressourcen (Texte, Bilder, Audios, Speicherplatz), Konten anlegen, Passwörter zurücksetzen, aktivieren und deaktivieren, dazu die Liste aller Projekte. Bei mehr als einer Schule erscheinen die Spalte *Schule* und beim Anlegen eines Kontos die Schulauswahl. Die Schaltfläche *Rolle oder Schule ändern* ernennt Leitungen oder verschiebt ein Konto in eine andere Schule (nur wenn es keine Gruppen hat).

![Konten und Projekte](../img/guia/de/92-admin-cuentas.webp)

## Schulen

Eine Installation kann mehrere Schulen bedienen (ADR 0015). Jede Schule hat ihre Konten, Gruppen und Projekte und sieht nichts von den anderen. Nach der Installation gibt es eine einzige Schule, das „Centro por defecto“ (benenne es um), und alles läuft wie in 1.0: Solange es nur eine Schule gibt, erscheint keine Auswahl.

![Schulen](../img/guia/de/93-admin-centros.webp)

- Schulen **anlegen, umbenennen, aktivieren oder deaktivieren und löschen**. Eine deaktivierte Schule sperrt ihre Lehrkräfte, ihre Leitung und ihre Schülerinnen und Schüler aus, ohne etwas zu löschen. Löschen lässt sich nur eine leere Schule.
- **Kontingente** (Festplattensymbol): gesamter Speicherplatz der Schule (0 = unbegrenzt) und Standardkontingent ihrer Projekte (leer = das des Servers). Ist der Platz der Schule voll, werden neue Beispiele mit dem Hinweis „Der Speicherplatz der Schule ist voll“ abgelehnt.
- **Verwalten** (Gebäudesymbol) öffnet die Ansicht der Schule, dieselbe, die ihre Leitung sieht.
- In der **Übersicht** zeigt die Auswahl *Schule* die ganze Installation oder eine Schule.

### Was zu jeder Schule gehört und was zur ganzen Installation

| Für die ganze Installation (Verwaltung) | Für jede Schule |
| --- | --- |
| Module und Exporter samt Abhängigkeiten installieren und entfernen | Sie in der Schule aktivieren oder deaktivieren (Leitung) |
| Trainingsprozesse, Ressourcenprofil, höchste Epochenzahl | Kontingente der Schule (legt die Verwaltung fest) |
| Standardablauf | Eigener Ablauf der Schule (Leitung) |
| Tägliche Sicherungen von allem, Wiederherstellen, Umzug der Datenbank | Sicherungen der Schule zum Herunterladen (Leitung) |

## Meine Schule (Leitung)

Konten mit der Rolle *Schulleitung* sehen *Meine Schule* im Menü, mit fünf Reitern:

- **Konten und Projekte**: die Lehrkräfte der Schule (anlegen, Passwort zurücksetzen, aktivieren und deaktivieren) und alle Projekte der Schule. Die Leitung ernennt keine Administratoren und keine weiteren Leitungen.
- **Module und Exporter**: die von der Verwaltung auf dem Server aktivierten. Was hier deaktiviert wird, verschwindet in den Projekten der Schule aus dem Schritt *Modell erzeugen* oder aus dem Schritt *Downloads*. Was die Verwaltung nicht aktiviert hat, lässt sich hier nicht aktivieren.
- **Ablauf und Speicher**: eigene Fristen, um ungenutzte Projekte zu archivieren und zu löschen (sonst gelten die des Servers), mit der Liste der betroffenen Projekte; dazu der belegte Platz im Verhältnis zum Kontingent.
- **Sicherungen der Schule**: eine Sicherung nur mit Konten, Gruppen, Projekten, Beispielen und Modellen der Schule. Die letzten 5 bleiben erhalten. Sie wird mit demselben Befehl wie die anderen Sicherungen in einer leeren Installation wiederhergestellt (etwa um die Schule auf einen eigenen Server zu bringen); danach legt man mit `entrenamodelosml crear-admin` einen Administrator an. Sie enthält keine Passwörter von Administratoren.
- **Protokoll**: die Aktivität der eigenen Schule, mit denselben Filtern wie in der Verwaltung (siehe [Protokoll](#protokoll)).

Die **Übersicht** der Leitung fasst ihre Schule zusammen: Konten, Gruppen, Projekte, belegter Platz und die Trainingswarteschlange ihrer Projekte. Die Leitung sieht und verwaltet auch die Gruppen und Projekte aller Lehrkräfte ihrer Schule.

![Module und Exporter der Schule](../img/guia/de/82-centro-modulos.webp)

## Module

![Module installieren und Liste der Algorithmen](../img/guia/de/95-admin-modulos.webp)

- **Ein Modul oder einen Exporter installieren**: Lade eine .zip-Datei mit dem Ordner des Moduls hoch (oder mit seinen Dateien im Hauptverzeichnis). Enthält sie `modulo.py`, ist es ein Algorithmus; enthält sie `exportador.py`, ein Exporter. Vor dem Kopieren wird geprüft: nichts außerhalb seines Ordners, höchstens 50 MB und 2000 Dateien, gültiges Manifest und eine `id`, die kein eingebautes Modul hat. Um eine installierte Version zu ersetzen, kreuze *Ersetzen, falls schon installiert* an.
- Ein **Algorithmus** bleibt deaktiviert, und sein Test mit künstlichen Daten jeder Art kommt in die Warteschlange (er trainiert, sagt voraus und prüft, falls er Ziele hat, das portable Modell). Besteht er, wird er von selbst aktiviert (außer bei `habilitar_al_instalar = false`); scheitert er, bleibt er mit Begründung deaktiviert.
- Fehlen ihm Python-Pakete, bietet die Zeile an, sie mit `pip` in der Umgebung des Servers zu installieren (dieselbe wie die der Trainingsprozesse), und testet ihn danach. Erlaubt sind nur Paketnamen mit Version (`scikit-learn>=1.3`); von den pip-Optionen nur der PyTorch-Index ohne CUDA (`pip_indice`) und `--ignore-requires-python` (`pip_ignorar_version_python`). Das lässt sich mit `[modulos] instalar_dependencias = false` abschalten. Das Manifest kann `paquetes_pip` angeben, wenn der Name für pip vom Importnamen abweicht (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Deaktivieren** nimmt einen Algorithmus aus der Liste der Klasse. **Entfernen** (nur bei installierten) löscht seinen Ordner; fertig trainierte Modelle bleiben, lassen sich aber bis zur Neuinstallation weder testen noch herunterladen.
- **Exporter**: Man kann sie deaktivieren (das Ziel übernimmt ein anderer Exporter, oder es verschwindet aus *Downloads*) und installierte entfernen. Fehlen einem Python-Pakete, erscheinen seine Ziele erst, wenn du sie über die Schaltfläche seiner Zeile installierst (das Fenster sagt, wie viel Platz sie brauchen).
- **Experimentelle Module** (2.0): „Versteht Sätze“, „Geräuscherkenner für Platinen“, ESP-NN und ESP-DL gehören nicht zur Plattform. Lade ihre .zip-Datei aus den *releases* des Repositorys herunter (oder erzeuge sie mit `python modulos-experimentales/empaquetar.py`) und lade sie hier hoch. Sie tragen das Etikett „Experimentell“ in der Verwaltung, bei der Wahl des Algorithmus und bei den Downloads. ESP-DL braucht PyTorch (Version ohne CUDA, etwa 1,2 GB); „Versteht Sätze“ lädt sein Satzmodell (433 MB) beim ersten Gebrauch herunter. Siehe `modulos-experimentales/README.md`.
- Das Beispielmodul `ejemplos/modulos/texto_centroide` wird mit `python ejemplos/modulos/empaquetar.py` gepackt und dient dazu, all das auszuprobieren.

Ein Modul ist Code, den der Server ausführt: Installiere nur Module, denen du vertraust.

## Server

![Zustand des Servers und Ressourcenprofil](../img/guia/de/97-admin-servidor.webp)

Prozessor, Speicher, Datenlaufwerk, Warteschlange und aktive Trainingsprozesse (jeder meldet sich alle 10 s; nach einer Minute ohne Meldung zählt er nicht mehr). Wird alle 5 Sekunden aktualisiert.

**Ressourcenprofil**: klein, mittel oder groß, mit einer Empfehlung nach Kernen und Speicher.

| Profil | Höchste Epochenzahl | Kontingent pro Projekt | Eingaben pro Test |
|---|---|---|---|
| Klein (weniger als 8 GB oder 4 Threads) | 100 | 200 MB | 10 |
| Mittel | 200 | 500 MB | 20 |
| Groß (ab 32 GB und 12 Threads) | unbegrenzt | 1000 MB | 30 |

Empfohlen sind halb so viele Trainingsprozesse wie Threads, mit 4 GB pro Prozess und höchstens 8. Alle Werte lassen sich von Hand ändern (Profil *Eigenes*). Die höchste Epochenzahl begrenzt den Epochenparameter jedes Algorithmus (`coste.parametro_epocas` im Manifest). Die Zahl der Trainingsprozesse gilt nach dem Neustart des Dienstes, alles andere sofort.

**Grenzen pro Training**: Im Abschnitt `[cola]` von `config.toml` begrenzen `max_minutos` und `max_memoria_mb` Zeit und Speicher jedes Trainings (0, der Anfangswert, heißt unbegrenzt). Wer die Grenze überschreitet, wird angehalten und gilt als fehlgeschlagen, mit sichtbarer Begründung. Pausen zählen nicht. Ein Netz braucht rund 1000 MB, also stelle nicht weniger als 2000 ein. Die Grenzen gelten nach dem Neustart des Dienstes der Trainingsprozesse.

Die Einstellungen der Oberfläche liegen in der Datenbank (Tabelle `ajustes`) und **gehen vor config.toml**. In config.toml stehen die Anfangswerte.

**Neue Version:** Einmal am Tag fragt der Server bei GitHub nach der letzten veröffentlichten Version. Ist sie neuer als die installierte, steht das auf der Anmeldeseite der Lehrkräfte, mit einem Link zu den Änderungen. Testversionen zählen nicht, und es werden keine Daten gesendet. Ohne Internetzugang gibt es keinen Hinweis. Um ihn abzuschalten, setze `avisar_versiones = false` in `[general]` von config.toml und starte den Dienst neu.

## Ablauf

![Ablauf der Projekte](../img/guia/de/98-admin-caducidad.webp)

Für den Datenschutz (DSGVO): Projekte nach N Tagen ohne Besuch archivieren und nach M Tagen im Archiv endgültig löschen. 0 schaltet den jeweiligen Schritt ab; anfangs ist beides aus. *Betroffene Projekte anzeigen* zeigt die Liste vor dem Speichern. Geprüft wird stündlich, solange der Server läuft; *Jetzt anwenden* tut es sofort. Projekte mit laufendem oder wartendem Training bleiben unberührt. In der Konsole: `entrenamodelosml caducidad --revisar` und `entrenamodelosml caducidad`. Die Tage in diesem Reiter gelten für den Server: Schulen, die unter *Meine Schule* eigene festlegen, nutzen ihre.

## Sicherungen

![Sicherungen](../img/guia/de/99-admin-copias.webp)

Eine Sicherung ist eine .zip-Datei in `<datos>/copias/` mit der Datenbank (eine logische Kopie, Tabelle für Tabelle, für SQLite und MySQL) und den Dateien der Projekte sowie der installierten Module und Exporter. Nicht enthalten sind Zwischenspeicher, vortrainierte Netze, Protokolle (auch nicht das Aktivitätsprotokoll) und temporäre Dateien.

- In der Oberfläche: erstellen (mit Fortschrittsbalken), herunterladen und löschen. Optional eine tägliche Sicherung zur gewählten Uhrzeit, wobei die letzten N bleiben.
- In der Konsole: `entrenamodelosml copia crear`, `copia listar`.
- **Wiederherstellen** geht nur in der Konsole, bei angehaltenem Dienst: `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Die Installation muss leer sein (oder `--forzar`, das den Bestand löscht). Die Sicherung einer früheren Version wird in einer neuen Installation wiederhergestellt: Das Schema wird vor dem Laden der Zeilen aktualisiert.

## Datenbank

![Auf MySQL oder MariaDB umziehen](../img/guia/de/100-admin-bd.webp)

Mit SQLite kann man in der Oberfläche zu MySQL oder MariaDB umziehen:

1. Lege eine leere Datenbank und einen Benutzer an:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. Gib unter *Datenbank* die Daten ein und klicke auf *Verbindung testen* und dann auf *Migrieren*. Das Schema wird angelegt, alle Tabellen werden kopiert, und es wird geprüft, dass keine Zeile fehlt. SQLite bleibt unberührt. Teilen sich mehrere Anwendungen die Datenbank, gib ein Präfix für die Tabellen an (zum Beispiel `ml_`): siehe [MySQL ohne Root](installation-existing-server.md#fall-4-mysql-ohne-root-mit-einer-fertigen-datenbank).
3. Trage die angezeigten Zeilen unter `[base_datos]` in config.toml ein und starte den Dienst neu.

Mach das außerhalb des Unterrichts: Was sich während des Kopierens ändert, kommt nicht nach MySQL. In der Konsole: `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (bei Bedarf mit `--prefijo ml_`).

## Protokoll

![Protokoll der ganzen Installation](../img/guia/de/101-admin-auditoria.webp)

Was jeder Benutzer getan hat, wann und von welcher IP-Adresse. Die Verwaltung sieht die ganze Installation, die Leitung unter *Meine Schule → Protokoll* nur ihre Schule.

### Suchen

Angezeigt werden die neuesten Einträge, die **alle** Filter erfüllen. Ohne Filter die letzten.

| Filter | Wonach er sucht |
| --- | --- |
| Profil | Verwaltung, Leitung, Lehrkraft, Schülerinnen und Schüler, System (automatische Aufgaben und Konsole) oder unbekannt (jemand, der nicht hineinkam) |
| Benutzer | Teil des Benutzernamens, ohne Unterschied bei Großschreibung und Akzenten. Schülerinnen und Schüler haben kein Konto: Ihr „Benutzer“ ist der Name des Projekts |
| Schule | Eine oder *Keine (gesamter Server)* für alles, was zu keiner Schule gehört. Nur in der Verwaltung |
| Gruppe | Teil des Gruppennamens |
| Modul | Teil des Namens oder der `id` des Algorithmus oder Exporters |
| Aktivität | Ein bestimmtes Ereignis (*Modell gelöscht*) oder eine ganze Kategorie (*Trainings und Modelle (alles)*) |
| Vom Tag, bis zum Tag | Beide Tage eingeschlossen, in der Zeit deines Computers |
| Höchstzahl der Einträge | 10, 20, 50, 100, 200, 500 oder 1000. Gibt es mehr, steht es über der Tabelle |

Die Spaltentitel sortieren die angezeigten Einträge. Die Filter bleiben bis zur Abmeldung gemerkt. Was versucht wurde, aber nicht klappte, erscheint rot als *Nicht ausgeführt*, mit Begründung.

### Was festgehalten wird

| Kategorie | Ereignisse |
| --- | --- |
| Zugänge | Anmeldungen, fehlgeschlagene Anmeldungen, Abmeldungen, Änderungen von Passwort und Profil, unerlaubte Zugriffe |
| Konten, Schulen und Gruppen | Anlegen, ändern und löschen |
| Projekte | Anlegen, öffnen (Lehrkräfte, Leitung und Verwaltung), ändern, archivieren, wiederherstellen, löschen und exportieren |
| Klassen und Beispiele | Klassen anlegen, ändern und löschen; Beispiele hinzufügen, verschieben, in den Papierkorb legen, wiederherstellen und löschen, mit ihrer Anzahl |
| Trainings und Modelle | Anfordern, anhalten, fortsetzen, abbrechen und wie jedes Training endet; Modelle ändern, löschen, testen und herunterladen |
| Module und Exporter | Installieren, entfernen, aktivieren, deaktivieren und prüfen; ihre Pakete installieren |
| Server und Sicherungen | Einstellungen, Ablauf, Sicherungen und Umzug der Datenbank |

- **Nicht gespeichert** werden Passwörter, der Inhalt der Beispiele und das, was getestet wird. Bei einer Änderung steht da, welches Feld sich geändert hat, nicht der Wert.
- Das Ansehen von Listen und Steckbriefen wird nicht festgehalten. Aufeinanderfolgende Tests desselben Modells werden zusammengefasst (einer pro Minute), ebenso das Öffnen eines Projekts (einmal alle 10 Minuten).
- Die Leitung sieht außerdem, was die Verwaltung in ihrer Schule tut. Eine fehlgeschlagene Anmeldung mit einem Projektnamen, den es in mehreren Schulen gibt, lässt sich keiner zuordnen: Nur die Verwaltung sieht sie.
- Ein Eintrag behält die damaligen Namen, auch wenn es das Konto oder die Gruppe nicht mehr gibt.

### Die Dateien

Die Protokolle sind Textdateien in `<datos>/registros/`, eine pro Monat: `auditoria-AAAA-MM.log`. Jede Zeile ist ein Ereignis in JSON mit der Uhrzeit in UTC und lässt sich mit jedem Werkzeug lesen:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

In der Oberfläche kann man sie weder ändern noch löschen. Aufbewahrt werden 12 volle Monate und der laufende; das änderst du in `config.toml`, es gilt nach dem Neustart:

```toml
[auditoria]
conservar_meses = 12   # 0 = für immer
```

Sie enthalten Benutzernamen und IP-Adressen, also personenbezogene Daten: Bewahre sie nicht länger als nötig auf und schreibe es auf die Seite *Nutzungsbedingungen und Datenschutz* (sie enthält schon einen Abschnitt; änderst du die Frist, ändere sie auch dort). Die Sicherungen enthalten sie nicht: Um sie getrennt aufzubewahren, kopiere die Dateien. Das Protokoll beginnt mit der Installation von 2.0 (mit 2.0.0rc3, wenn du die Testversionen benutzt hast); ältere Einträge gibt es nicht.
