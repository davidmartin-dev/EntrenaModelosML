# CyberPi (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../cyberpi.md).

Ein CyberPi von Makeblock kann mit seinen Sensoren messen und die Zeilen eines Projekts vom Typ **Zahlen (Sensoren)** erzeugen. Es geht mit der Platine allein oder mit jeder Kombination von Modulen: Du wählst die, die du hast. Die Plattform bereitet das Programm vor, und du lädst es mit [mBlock](https://ide.mblock.cc). Programmieren ist nicht nötig. Danach [bringst du das trainierte Modell auf die Platine](#das-modell-auf-die-platine-bringen).

![Fenster „Mit CyberPi aufzeichnen“](../img/guia/de/23-cyberpi.webp)

Du brauchst Chrome oder Edge auf einem Computer und das USB-Kabel, das während der Aufnahme angeschlossen sein muss.

Es gibt [vier fertige Aktivitäten](activities/cyberpi/README.md): eine nur mit der Platine, zwei mit Sensoren der Kits und eine mit der Smart Camera.

## Die Daten aufzeichnen

1. Lege die Klassen des Projekts an. Das Programm enthält sie: Änderst du sie später, lade es neu herunter.
2. Klicke auf das Symbol der Platine, **Mit CyberPi aufzeichnen**, kreuze deine Sensoren an und gib ein, wie viele du von jedem hast.
3. Lade das **Programm** (`.mblock`) und das **Lesegerät** (`lector.html`) herunter. Das Lesegerät passt für alle Projekte.
4. Öffne auf ide.mblock.cc die `.mblock`-Datei vom Computer und lade sie im Modus **Hochladen** auf die Platine.
5. Trenne in mBlock die Verbindung zur Platine oder schließe den Tab, ohne das Kabel abzuziehen.
6. Öffne **vor der Aufnahme** `lector.html` per Doppelklick, klicke auf **Verbinden** und wähle den Anschluss. Die Platine kann beim Verbinden neu starten und verliert dann ihre bisherigen Zeilen.
7. Auf der Platine:

   | Bedienelement | Was es tut |
   | --- | --- |
   | **A** | Blättert auf dem Sensorbildschirm weiter und wechselt zur Aufnahme. Von dort geht es zurück zu den Sensoren |
   | **Joystick**, nach oben oder unten | Wechselt die Klasse |
   | **B** | Nimmt 10 Zeilen auf, eine pro Sekunde. Zum Stoppen gedrückt halten |
   | **Joystick**, nach rechts | Sendet alle Zeilen noch einmal, falls das Lesegerät meldet, dass welche fehlen |

8. Klicke im Lesegerät auf **CSV speichern**. Klicke im Projekt auf **Importieren** und wähle diese Datei. Jede Zeile kommt in ihre Klasse.

**Prüfe die Sensoren vor der Aufnahme.** Ein nicht angeschlossener Sensor zeigt 0, genau wie einer, der 0 misst, und die Platine kann beides nicht unterscheiden. Berühre oder verdecke sie und sieh nach, ob sich der Wert ändert. Steht dort `FALLA`, kann diese Platine den Sensor nicht lesen: Lade das Programm ohne ihn herunter.

**Wiederholte Zeilen werden beim Importieren verworfen.** Bei Sensoren, die sich kaum ändern (Temperatur, Feuchtigkeit), bleiben vielleicht wenige übrig. Verändere die Situation während der Aufnahme ein wenig.

## Was jeder Sensor misst

Jede Zeile fasst eine Sekunde zusammen. Schnelle Sensoren werden 50 Mal gelesen, die übrigen teilen sich die restliche Zeit.

| Sensor | Spalten |
| --- | --- |
| Beschleunigungssensor | Für jede Achse: Mittelwert, Schwankung, Minimum und Maximum (`acel_x_media`, `acel_x_var` …) in m/s². Und die Gesamtkraft: `acel_fuerza_media` und `acel_fuerza_var` |
| Gyroskop | Für jede Achse: `giro_x_media` und `giro_x_var` … |
| Neigung | `cabeceo` und `balanceo`, in Grad |
| Licht und Lautstärke der Platine | `luz_placa`, `volumen_media` und `volumen_max` (von 0 bis 100) |
| Abstand, Ultraschall, Licht, Temperatur, Bodenfeuchte, Flamme, Schieberegler | Eine Spalte mit dem Mittelwert |
| Humiture | `aire_temp` y `aire_humedad` |
| Gas (MQ2), Magnet, Anwesenheit, Taste, Berührung | 1, wenn in dieser Sekunde etwas passiert ist |
| Klang | `sonido_media` y `sonido_max` |
| Joystick, Winkel, Farbe, Linie, Bewegung und Wissenschaftssensor | Eine Spalte pro Messgröße |
| Smart Camera | Ob sie die gelernte Farbe sieht (`cam_visto`), wo (`cam_x`, `cam_y`) und wie groß (`cam_ancho`, `cam_alto`). Sie speichert keine Fotos |
| mBot2 | Geschwindigkeit jedes Rades |

Bei zwei gleichen Modulen enden die Spalten des zweiten auf `_2`. Höchstens 60 Spalten sind möglich.

Halte bei der Smart Camera auf dem Sensorbildschirm einen kräftig farbigen Gegenstand davor und drücke **B**, damit sie die Farbe lernt.

## Das Modell auf die Platine bringen

Die Platine misst mit ihren Sensoren und antwortet selbst, ohne Computer und Internet. Dafür braucht es das experimentelle Modul **CyberPi (mBlock)** (`cyberpi_mblock`), das die Verwaltung unter *Verwaltung > Module* installiert.

1. Trainiere mit einem beliebigen Algorithmus für Zahlen. **Entscheidungsbaum** und **Random Forest** brauchen am wenigsten Platz.
2. Suche unter **4. Downloads** nach **CyberPi (mBlock)**, wähle **Python** und lade die `.mblock`-Datei herunter. Zum Programmieren mit Blöcken geh zu [Mit Blöcken](#mit-blöcken).
3. Öffne sie auf ide.mblock.cc und lade sie im Modus **Hochladen** auf die Platine. Die Sensoren müssen dieselben sein wie bei der Aufnahme.
4. Jede Sekunde zeigt der Bildschirm die Klasse und die Prozentwerte, und die Lichter wechseln mit der Klasse die Farbe. Liegt der Prozentwert unter 60 %, steht dort `NO LO SE`.

Halte **A** gedrückt, um die Sensoren live zu sehen, und drücke noch einmal **A**, um fortzufahren. Zeig der Smart Camera dort mit **B** die Farbe.

### Ändern, was es tut

Am Anfang des Programms steht der Teil, den die Schülerinnen und Schüler ändern können:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] ist der gerade gemessene Wert
```

`al_empezar` läuft beim Wechsel der Klasse, `en_cada_medida` jede Sekunde. `"?"` heißt „weiß nicht“. Steckt in diesem Teil ein Fehler, zeigt ihn der Bildschirm an, und das Programm beginnt nach fünf Sekunden von vorn.

### Mit Blöcken

Wähle beim Herunterladen **Blöcke**. Die `.zip`-Datei enthält die Erweiterung (`emml_modelo.mext`), das Modell als Text (`modell.txt`), ein Beispielprogramm und ein LEEME mit den Namen der Klassen und Spalten.

1. **Einmal pro Makeblock-Konto:** Klicke auf [ext.mblock.cc](https://ext.mblock.cc) auf **Import data**, wähle `emml_modelo.mext` und klicke auf **Preview**. Die Erweiterung ist für alle Modelle gleich.
2. Wähle den CyberPi und den Modus **Hochladen**. Setze an den Anfang **Modell verwenden** und füge dort den ganzen Text von `modell.txt` ein. Der Block wird sehr breit: Das ist normal.
3. Setze in ein **wiederhole fortlaufend** die Blöcke **messen und entscheiden** und **Antwort auf dem Bildschirm zeigen**. Lade es hoch.

| Block | Wozu er dient |
| --- | --- |
| **Modell verwenden** | Liest das Modell und wartet, bis seine Sensoren antworten |
| **messen und entscheiden** | Misst eine Sekunde und wählt die Klasse |
| **erkannte Klasse**, **ist die Klasse …?** | Die Antwort. `?` heißt „weiß nicht“ |
| **hat … gerade begonnen?** | Nur bei der Messung wahr, bei der die Klasse wechselt |
| **Sicherheit**, **Prozentwert von …** | Von 0 bis 100 |
| **Messwert von …** | Was diese Spalte gemessen hat |
| **Mindestsicherheit** | Darunter lautet die Antwort „weiß nicht“. Beginnt bei 60 |
| **Antwort zeigen**, **Messung über das Kabel senden** | Auf dem Bildschirm oder an `lector.html` |

Trainierst du neu, füge den neuen Text ein: Der Rest des Programms bleibt gleich. Solange die Erweiterung nicht veröffentlicht ist, muss man sie in jedes Projekt laden, und sie funktioniert nur mit dem Konto, in dem sie installiert wurde. `beispiel.mblock` lässt sich im Fenster von **Preview** gut öffnen. Der Text darf höchstens 24 KB groß sein. Ein Baum braucht weniger als 1 KB.

### Prüfen, ob sie wie die Plattform antwortet

Öffne `lector.html`, verbinde die Platine und lass sie messen. Die CSV-Datei enthält die von der Platine gewählte Klasse, ohne die Mindestsicherheit zu berücksichtigen. Bei Blöcken braucht es dafür **Messung über das Kabel senden**. Lade sie unter **3. Testen** hoch: Das Modell muss 100 % der Zeilen treffen, denn „clase“ ist die Antwort der Platine.

### Grenzen

- Das ganze Programm darf höchstens 60 KB groß sein. Passt es nicht, meldet das der Download. Ein Wald mit 50 Bäumen und 450 stark gemischten Zeilen braucht etwa 50 KB. **Nächste Nachbarn** speichert alle Zeilen und ist am schnellsten voll.
- Änderst du Namen oder Reihenfolge der Spalten, lässt es sich nicht herunterladen.
- Die Antwort kommt ein bis zwei Sekunden nach dem Ereignis.

## Was auf einer echten Platine getestet wurde

Mit der Firmware 44.01.016: das Kabel und die Module für Abstand, Licht, Temperatur, Humiture, Bodenfeuchte, Flamme, Magnet, Joystick, Schieberegler und MQ2. Die übrigen werden nach der Dokumentation von Makeblock gelesen, sind aber noch nicht getestet. Auch das Python-Programm mit dem Modell wurde auf der Platine getestet, ebenso die Blöcke in mBlock im Web.
