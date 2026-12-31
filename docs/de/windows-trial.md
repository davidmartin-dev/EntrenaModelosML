# Schnelltest unter Windows

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../prueba-windows.md).

[Castellano](../prueba-windows.md) · [Català](../ca/windows-trial.md) · [Euskara](../eu/windows-trial.md) · [Galego](../gl/windows-trial.md) · [English](../en/windows-trial.md) · **Deutsch** · [Français](../fr/windows-trial.md) · [Italiano](../it/windows-trial.md) · [Português](../pt/windows-trial.md)

> **Das ist ein Weg zum Ausprobieren, keine Installation.** Damit lernt eine einzelne Person die Plattform auf einem Windows-PC kennen, und zwar an genau diesem Gerät. Für den Unterricht muss sie auf einem Linux-Server installiert werden: [klassische Installation](installation-classic.md) oder [mit Docker](installation-docker.md).

## Was diesem Test fehlt

- **Er ist kein Dienst.** Die Plattform läuft, solange das PowerShell-Fenster offen ist. Beim Einschalten des Computers startet sie nicht von selbst.
- **Er läuft nur auf dem PC selbst** (`http://localhost:8000`). Es gibt kein HTTPS. Im Netz würden die Browser der anderen Geräte weder Kamera noch Mikrofon erlauben.
- **Ohne GPU.** TensorFlow nutzt die GPU nur unter Linux. Trainings mit neuronalen Netzen laufen auf dem Prozessor.
- **Die Verwaltung zeigt weniger an.** Prozessor, Speicher und Laufzeit bleiben leer, und das empfohlene Ressourcenprofil passt vielleicht nicht zum Gerät.
- **Die Skripte in `instalacion/` funktionieren nicht** (installieren, aktualisieren, sichern und deinstallieren). Sie brauchen bash, systemd und Apache.
- **Nur SQLite.** Die Datenbank ist eine Datei im Ordner `datos`.
- **Unter Windows wird nicht regelmäßig getestet.** Klappt etwas nicht, melde es in den [GitHub-Issues](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## Was du brauchst

- Windows 10 oder 11 mit 64 Bit, 8 GB RAM und etwa 6 GB freien Speicherplatz.
- Eine Internetverbindung während der Installation, um Python, die Bibliotheken und die vortrainierten Netze herunterzuladen.
- Administratorrechte auf dem Computer, nur für Schritt 1.

## 1. Die Werkzeuge installieren

Öffne **PowerShell als Administrator**: Startmenü, „PowerShell“ eingeben, Rechtsklick und „Als Administrator ausführen“. Kopiere diese Befehle:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Das installiert:

- **Python 3.12**, das die Plattform ausführt.
- **Git**, um den Code herunterzuladen.
- **ffmpeg**, das die Klänge umwandelt.
- **Die Bibliotheken von Visual C++**, die TensorFlow braucht.

Der letzte Befehl schaltet lange Pfade in Windows ein. Ohne sie kann die Installation von TensorFlow scheitern.

Hat dein Windows kein `winget`, lade die Programme von Hand herunter:

- [Python 3.12](https://www.python.org/downloads/windows/). Kreuze im Installationsprogramm „Add python.exe to PATH“ an.
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Entpacke es und füge seinen Ordner `bin` zum PATH hinzu.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Schließe PowerShell**, wenn alles fertig ist, damit die Änderungen am PATH greifen.

## 2. Die Plattform herunterladen

Öffne ein **normales** PowerShell-Fenster ohne Administratorrechte und gib ein:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Es geht auch ohne Git: auf GitHub „Code“ → „Download ZIP“. Entpacke es und wechsle mit `cd` in den Ordner.

## 3. Python vorbereiten und die Bibliotheken installieren

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- Der erste Befehl legt im Ordner `venv` eine eigene Python-Umgebung an, ohne den Rest des Computers zu verändern.
- `.[redes]` installiert TensorFlow, das MobileNet, YAMNet und die neuronalen Netze brauchen. Es belegt etwa 2 GB und dauert mehrere Minuten.
- Für einen leichteren Test nimm `pip install -e .`. Dann laufen nur die Algorithmen von scikit-learn: Naive Bayes und logistische Regression für Text und MFCC für Audio. Für Bilder bleibt keiner, und `descargar-pesos` ist nicht nötig.
- `descargar-pesos` lädt die vortrainierten Netze herunter.

Die Befehle rufen `venv\Scripts\…` direkt auf, man muss die Umgebung also nicht „aktivieren“. So umgeht man die Skriptsperre von Windows.

## 4. Starten

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- Die erste Zeile erlaubt die Anmeldung ohne HTTPS.
- Öffne **http://localhost:8000** im Browser. Beim ersten Mal erscheint der Assistent zum Anlegen des Verwaltungskontos.
- Zum Beenden drücke in PowerShell **Strg+C**.
- Um sie an einem anderen Tag wieder zu starten, öffne PowerShell, wechsle mit `cd $HOME\EntrenaModelosML` in den Ordner und wiederhole diesen Schritt.

Fragt Windows wegen der Firewall, kannst du abbrechen. Die Plattform ist nur auf dem Computer selbst erreichbar.

## Aktualisieren und löschen

- **Aktualisieren:** Beende die Plattform, führe `git pull` aus und wiederhole `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Alles löschen:** Lösche den Ordner `EntrenaModelosML`. Projekte, Modelle und Datenbank liegen darin, in `datos`. Die Werkzeuge aus Schritt 1 deinstallierst du unter „Apps“ in den Einstellungen.

## Häufige Probleme

- **`py` wird nicht erkannt.** Python ist nicht im PATH. Schließe PowerShell und öffne es neu. Hilft das nicht, installiere Python neu und kreuze „Add python.exe to PATH“ an.
- **Die Installation von TensorFlow scheitert.** Prüfe, ob du Python 3.12 nutzt (`py -3.12 --version`) und in Schritt 1 die langen Pfade eingeschaltet hast. Scheitert es weiter, installiere ohne `[redes]`.
- **Beim Hochladen von Klängen heißt es, der Server habe kein ffmpeg.** ffmpeg ist nicht im PATH. Prüfe `ffmpeg -version` in einem neuen PowerShell-Fenster.
- **Port 8000 ist belegt.** Nimm einen anderen: `venv\Scripts\entrenamodelosml servir --puerto 8080` und öffne `http://localhost:8080`.
- **Die Seite bleibt weiß.** Lade mit Strg+F5 neu. Hilft das nicht, melde es auf GitHub mit dem, was die Browserkonsole zeigt (F12).
