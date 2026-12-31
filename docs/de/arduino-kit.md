# Kit für Arduino UNO R4 WiFi (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../kit-arduino.md).

Der Arduino UNO R4 WiFi kann mit der Erweiterungsplatine und den Modulen des Schulkits messen und die Zeilen eines Projekts vom Typ **Zahlen (Sensoren)** erzeugen. Programmieren ist nicht nötig. Die Zeilen werden auf der Platine gespeichert, man kann also fern vom Computer messen.

![Fenster „Mit dem Arduino-Kit aufzeichnen“](../img/guia/de/24-kit-arduino.webp)

Du brauchst einen Computer mit der [Arduino-IDE](https://www.arduino.cc/en/software), Chrome oder Edge und ein USB-Datenkabel.

Es gibt [vier fertige Aktivitäten](activities/kit-arduino/README.md) für die Mittel- und Oberstufe.

## Die Daten aufzeichnen

1. Lege die Klassen des Projekts an. Das Programm enthält sie: Änderst du sie später, lade es neu herunter.
2. Klicke auf das Symbol der Platine mit „+kit“, **Mit dem Arduino-Kit aufzeichnen**, kreuze deine Sensoren an und lade die `.zip`-Datei herunter. Entpacke sie.
3. Öffne `conexiones.html` und stecke jedes Modul in seinen Anschluss, während die Platine ohne Strom ist. Die Seite lässt sich ausdrucken.
4. Installiere die Bibliotheken der Liste, öffne `datos_kit_arduino.ino` und lade es auf die Platine. Schließe den seriellen Monitor.
5. Öffne `lector.html` per Doppelklick und klicke auf **Verbinden**. Berühre oder verdecke jeden Sensor und sieh nach, ob er sich im Diagramm ändert.
6. Wähle die Klasse und nimm auf. Jede Aufnahme hat 10 Zeilen, eine pro Sekunde. Das geht auf der Seite oder an der Platine:

   | Modul | Was es tut |
   | --- | --- |
   | **Drehregler** (A1) | Wählt die Klasse |
   | **Taster** (D2) | Nimmt 10 Zeilen auf. Drückst du noch einmal, stoppt er |
   | **OLED-Bildschirm** (I2C) | Zeigt die Klasse, die gespeicherten Zeilen und die Messwerte |
   | **LED** (D3) und **Summer** (D5) | Melden Beginn und Ende |

7. Klicke auf **CSV speichern**. Klicke im Projekt auf **Importieren** und wähle diese Datei. Jede Zeile kommt in ihre Klasse.

Die Module der Tabelle sind optional. Hast du kein Potentiometer oder keinen Taster, **entferne das Häkchen** beim Herunterladen: Ein nicht angeschlossener Taster kann falsche Tastendrücke melden. Die LED-Matrix der Platine zeigt die Nummer der Klasse und ein Kreuz, wenn ein Sensor fehlt.

![Leseseite für die Daten der Platine](../img/guia/de/25-lector-placa.webp)

## Fern vom Computer messen

Versorge die Platine über einen USB-Akku und nimm mit Potentiometer und Taster auf. Schließe danach das Kabel an und öffne `lector.html`: Die Zeilen erscheinen von selbst. Klicke nach dem Speichern der CSV-Datei auf **Platine löschen**, um Platz zu schaffen.

- Die Zeilen bleiben auf der Platine, auch wenn sie ausgeschaltet oder das Kabel abgezogen wird.
- Mit dem Beschleunigungssensor passen 272 hinein, mit allen fünf Sensoren 177. Das Fenster zum Herunterladen sagt, wie viele es bei deiner Auswahl sind.
- Lädst du ein Programm mit anderen Sensoren oder Klassen, werden die alten Zeilen beim Start der Aufnahme gelöscht. Speichere sie vorher.

## Was jeder Sensor misst

Jede Zeile fasst eine Sekunde mit 50 Messungen zusammen.

| Sensor | Anschluss | Spalten |
| --- | --- | --- |
| Beschleunigungssensor | I2C | Für jede Achse: Mittelwert, Schwankung, Minimum und Maximum (`eje_x_media`, `eje_x_var` …) in m/s². Und die Gesamtkraft: `eje_total_media` und `eje_total_var` |
| Klang | A2 | `ruido_media`, `ruido_var` und `ruido_max`, von 0 bis 1023: wie stark das Signal alle 20 Millisekunden schwankt |
| Klang nach Tonhöhe | A2 | Zehn Spalten `bandas_`, [weiter unten](#klänge-erkennen) erklärt |
| Licht | A0 | `brillo_media` und `brillo_var`, von 0 bis 1023 |
| Temperatur und Feuchtigkeit | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Druck | I2C | `presion_aire` (hPa) |

- **Der Klang (Geräusch) ist nur der Pegel.** Er sagt, ob es still oder laut ist. Um zu erfahren, was klingt, nimm den Klang nach Tonhöhe.
- **Antworten Beschleunigungssensor, Druck oder Temperatur nicht,** meldet das die Platine und nimmt nicht auf. Bei Licht und Klang kann sie es nicht wissen: Prüfe sie im Diagramm.
- **Wiederholte Zeilen werden beim Importieren verworfen.** Temperatur, Feuchtigkeit und Druck ändern sich langsam: Verwende sie zusammen mit anderen Sensoren.

## Klänge erkennen

**Klang nach Tonhöhe (tief oder hoch)** nutzt dasselbe Klangmodul an A2. Jede Sekunde wird gemessen, welcher Teil des Klangs tief und welcher hoch ist. Der Klang wird weder aufgenommen noch gespeichert: Auf der Platine und in der CSV-Datei bleiben nur diese Zahlen.

| Spalten | Was sie sagen |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Prozentanteil des Klangs in jedem Bereich. Zusammen sind es 100. Die Grenzen liegen bei etwa 400, 750, 1400, 2300 und 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Mittlere und größte Stärke sowie Schwankung, in Dezibel der Platine (nicht die eines Schallpegelmessers) |
| `bandas_sonando` | Prozentanteil der Sekunde, der fast so laut ist wie das Maximum: wenig beim Klatschen, viel bei einem langen Pfiff |

Damit es gut klappt:

- **Wähle deutlich verschiedene Klänge**, etwa Klatschen, Pfeife, Stimme und Stille. Zwei Wörter lassen sich nicht unterscheiden.
- **Wiederhole den Klang während der ganzen Aufnahme.** Es sind 10 Zeilen, eine pro Sekunde: Klatsche in jeder Sekunde mindestens einmal.
- **Nimm 30 oder mehr Zeilen pro Klasse auf**, nah und fern und mit mehr als einer Person.
- **Füge eine Klasse „Klassenlärm“ hinzu** mit dem, was man normalerweise hört: Stühle, Schritte und Gespräche. Ohne sie verwechselt die Platine den Lärm mit einem der Klänge.
- **Die Antwort kommt ein bis zwei Sekunden später.** Ein sehr kurzer Klang kann auf zwei Messungen verteilt sein.

Mit diesem Sensor piept das Programm des Modells beim Klassenwechsel nicht, weil es sich selbst hören würde. Nimm die LED.

## Das Modell auf die Platine bringen

Die Platine misst und antwortet selbst, ohne Computer und Internet. Dafür braucht es zwei experimentelle Module, die die Verwaltung unter *Verwaltung > Module* installiert: **Baum für das Arduino-Kit** (`numeros_kit_arduino`) und **Arduino-UNO-R4-WiFi-Kit** (`kit_arduino`).

1. Trainiere unter **2. Modell erzeugen** mit **Baum für das Arduino-Kit**. Der Steckbrief sagt, wie viel Platz es auf der Platine braucht, und warnt vor Problemen mit den Daten. Die anderen Algorithmen für Zahlen gehen auch.
2. Lade unter **4. Downloads** **Arduino-UNO-R4-WiFi-Kit** herunter und entpacke es.
3. Lade bei gleich angeschlossenen Modulen das Programm `kit_….ino` auf die Platine. Es nutzt dieselben Bibliotheken wie die Aufzeichnung.

Jede Sekunde zeigt die LED-Matrix die Nummer der Klasse oder ein Fragezeichen, wenn die Sicherheit unter 60 % liegt. Das Display zeigt den Namen und die Prozentwerte. Wechselt die Klasse, leuchtet die LED auf und der Summer piept.

### Ändern, was es tut

Am Anfang des Programms steht **dein Teil**:

| Was | Wofür |
| --- | --- |
| `SEGURIDAD` | Prozentwert, unter dem die Antwort „weiß nicht“ lautet |
| `alEmpezar(clase)` | Läuft einmal, wenn die Klasse wechselt. Jede Klasse hat ihren Platz: `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | Läuft jede Sekunde. `valorDe("brillo_media")` liefert den Messwert eines Sensors |

### Prüfen, ob sie wie die Plattform antwortet

![Seite, die zeigt, was die Platine erkennt](../img/guia/de/65-placa-reconoce.webp)

1. Öffne die `lector.html` aus diesem Download und verbinde die Platine. Du siehst die Klasse, die Prozentwerte und die Messwerte.
2. Bewege die Platine oder verändere eine Minute lang, was sie misst, und speichere die CSV-Datei. Sie enthält die von der Platine gewählte Klasse.
3. Lade sie unter **3. Testen** hoch: Insgesamt müssen es 100 % sein. Dieser Wert sagt, dass beide Berechnungen gleich sind, nicht dass das Modell richtig liegt.

## Wenn etwas nicht klappt

| Was passiert | Was tun |
| --- | --- |
| Die Platine antwortet nicht | Prüfe, ob du das Programm des Projekts hochgeladen und ihren Anschluss gewählt hast |
| Der Anschluss lässt sich nicht öffnen | Schließe den seriellen Monitor und andere Tabs mit dem Lesegerät |
| Beim Hochladen fehlt eine Bibliothek | Installiere sie über *Werkzeuge > Bibliotheken verwalten* samt ihren Abhängigkeiten |
| Die LED-Matrix zeigt ein Kreuz | Ein Sensor antwortet nicht. Display und Lesegerät sagen, welcher |
| Die Platine antwortet immer dasselbe | Prüfe im Diagramm, ob sich die Messwerte ändern und jedes Modul im richtigen Anschluss steckt |
| Es fehlen Zeilen | Klicke auf **Noch einmal lesen** |

## Was getestet wurde

Die Datenaufzeichnung und das Programm mit dem Modell sind auf einem echten Arduino geprüft. Auf einer simulierten Platine gibt das Modell mit allen fünf Algorithmen dieselben Antworten wie die Plattform. Auf der Platine antworten Licht, Klang, Potentiometer, Taster, Beschleunigungssensor und Display, und der Speicher bleibt erhalten. Temperatur und Feuchtigkeit sowie Druck sind noch zu testen.

Der Klang nach Tonhöhe ist auf einem echten Arduino geprüft, und auf dem simulierten erkennt er dasselbe wie die Plattform. Am Computer, mit Aufnahmen aus dem Internet, die das Modell nicht kannte, und nachgeahmtem Mikrofon, lag es im Schnitt etwa 9 von 10 Mal richtig bei vier Klängen (Schläge oder Klatschen, Alarm oder Sirene, Lachen und Stille).
