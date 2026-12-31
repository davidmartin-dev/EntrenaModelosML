# Kit für micro:bit V2 (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../kit-microbit.md).

Der micro:bit V2 kann mit seiner Erweiterungsplatine und den Modulen des Schulkits messen und die Zeilen eines Projekts vom Typ **Zahlen (Sensoren)** erzeugen. Programmieren ist nicht nötig. Module des Kits lassen sich mit den eingebauten Sensoren der Platine mischen.

![Fenster „Mit dem micro:bit-Kit aufzeichnen“](../img/guia/de/26-kit-microbit.webp)

Du brauchst einen Computer mit Chrome oder Edge, ein USB-Datenkabel und die Batterien der Erweiterungsplatine. Nutzt du nur die eingebauten Sensoren, geht auch [Mit micro:bit aufzeichnen](microbit.md).

Es gibt [fünf fertige Aktivitäten](activities/kit-microbit/README.md) für die Mittel- und Oberstufe.

## Die Daten aufzeichnen

1. Lege die Klassen des Projekts an. Das Programm enthält sie: Änderst du sie später, lade es neu herunter.
2. Klicke auf das Symbol der Platine mit „+kit“, **Mit dem micro:bit-Kit aufzeichnen**, kreuze Module und Sensoren an und lade die `.zip`-Datei herunter. Entpacke sie.
3. Öffne `conexiones.html` und schließe jedes Modul nach der Tabelle an, bei ausgeschalteter Erweiterungsplatine und ohne USB-Kabel. Die Seite lässt sich ausdrucken.
4. Schalte die Erweiterungsplatine mit ihren Batterien ein.
5. Klicke auf [makecode.microbit.org](https://makecode.microbit.org) auf **Importieren > Datei importieren**, wähle die `.mkcd`-Datei und lade sie auf die Platine. Schließe danach **diesen Tab**: Bleibt er offen, behält er die Daten vom Kabel.
6. Öffne `lector.html` per Doppelklick und klicke auf **Verbinden**. Benutze jeden Sensor und sieh nach, ob er sich im Diagramm ändert.
7. Wähle die Klasse und nimm auf. Jede Aufnahme hat 10 Zeilen, eine pro Sekunde. Das geht auf der Seite oder mit den Tasten:

   | Taste | Was es tut |
   | --- | --- |
   | **B** | Wechselt die Klasse. Das Display zeigt ihre Nummer |
   | **A** | Nimmt 10 Zeilen auf. Drückst du noch einmal, stoppt er |
   | **A+B**, zweimal hintereinander | Löscht alles auf der Platine Gespeicherte |

8. Klicke auf **CSV speichern**. Klicke im Projekt auf **Importieren** und wähle diese Datei. Jede Zeile kommt in ihre Klasse.

## Fern vom Computer messen

Die Batterien genügen. Die Zeilen werden auf der Platine gespeichert und bleiben auch nach dem Ausschalten. Schließe danach das Kabel an und öffne `lector.html`: Sie erscheinen von selbst. Sie stehen auch in der Datei `MY_DATA.HTM` auf dem Laufwerk MICROBIT.

- Das Fenster zum Herunterladen sagt ungefähr, wie viele Zeilen hineinpassen: etwa 1900 bei neun Spalten.
- **Ein anderes Programm auf der Platine löscht die Zeilen.** Speichere sie vorher.

## Wohin jedes Modul kommt

Bei eingeschaltetem Display lässt der micro:bit drei analoge Pins (P0, P1 und P2) und fünf digitale (P16, P15, P14, P13 und P8) frei. Das Programm vergibt sie der Reihe nach. Passen nicht alle, sagt es das Fenster.

- Das Signal kommt an den Pin aus der Tabelle, **VCC an 3V3** und **GND an GND**. Verwende keine 5 V: Das kann den micro:bit beschädigen.
- **Lege die Batterien ein**, auch wenn die Platine über USB angeschlossen ist. In den Tests haben die Module nur damit richtig gemessen.
- Verwende beim Aufnehmen und beim Erkennen dieselbe Stromversorgung.

## Was jedes Modul misst

Jede Zeile fasst eine Sekunde mit 50 Messungen zusammen (10 beim Ultraschall).

| Modul | Pins | Spalten |
| --- | --- | --- |
| Joystick (ohne seine Taste) | 2 analoge | Für jede Achse: Mittelwert, Schwankung, Minimum und Maximum (`joystick_x_media` …) |
| Erdfeuchte, LDR-Licht, NTC-Temperatur, Umgebungslicht, Ultraviolett, Wasserstand, Dampf, Drehregler | 1 analoger | `_media` und `_var`, von 0 bis 1023 (`tierra_media`, `ldr_var` …) |
| Vibration und Kraft | 1 analoger | `_media`, `_var` und `_max`, von 0 bis 1023 (`vibracion_max`, `apriete_media` …) |
| Ultraschall | 2 digitale | `eco_media`, `eco_min` und `eco_max` in Zentimetern und `eco_cambio`: negativ, wenn sich etwas nähert. Ohne Echo 400 |
| Reed, Lichtschranke, Berührung, Hall, Linienfolger, Hindernis, Anwesenheit, Endschalter | 1 digitaler | `_si`: Prozentanteil der Sekunde mit Signal. `_cambios`: wie oft es sich geändert hat |

Die Sensoren der Platine liefern dieselben Spalten wie unter [Mit micro:bit aufzeichnen](microbit.md).

- **Die Platine weiß nicht, ob ein Modul angeschlossen ist.** Ein offener Pin liefert springende Zahlen. Prüfe sie vor der Aufnahme im Diagramm.
- **Bei manchen Ja-Nein-Modulen ist das Signal umgekehrt** (100, wenn nichts passiert). Dem Modell ist das egal.
- **Ein Ja-Nein-Modul allein braucht kein Modell:** Ein „wenn … dann“ genügt. Verwende es zusammen mit anderen Sensoren.
- **Absichtlich fehlen** die Temperatur LM35 und das Gas MQ-2, die mehr als 3,3 V brauchen, die Flamme aus Sicherheitsgründen und das Mikrofon des Kits, weil das der Platine besser ist.

## Klänge erkennen

**Mikrofon, nach Tonhöhe (tief oder hoch)** gehört zu den Sensoren der Platine selbst und braucht keine Pins. Jede Sekunde wird gemessen, welcher Teil des Klangs tief und welcher hoch ist. Der Klang wird weder aufgenommen noch gespeichert: Auf der Platine und in der CSV-Datei bleiben nur diese Zahlen von 0 bis 100.

| Spalten | Was sie sagen |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Prozentanteil des Klangs in jedem Bereich. Die Grenzen liegen bei etwa 400, 750, 1400, 2200 und 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Mittlere und größte Stärke sowie Schwankung, in Dezibel der Platine (nicht die eines Schallpegelmessers) |
| `tonos_sonando` | Prozentanteil der Sekunde, der fast so laut ist wie das Maximum: wenig beim Klatschen, viel bei einem langen Pfiff |

Damit es gut klappt:

- **Wähle deutlich verschiedene Klänge**, etwa Klatschen, Pfeife, Stimme und Stille. Für Wörter gibt es [die eigenen Wörter](microbit.md#eure-eigenen-wörter), das ist ein anderer Projekttyp.
- **Wiederhole den Klang während der ganzen Aufnahme.** Es sind 10 Zeilen, eine pro Sekunde: Klatsche in jeder Sekunde mindestens einmal.
- **Nimm 30 oder mehr Zeilen pro Klasse auf**, nah und fern und mit mehr als einer Person.
- **Füge eine Klasse „Klassenlärm“ hinzu** mit dem, was man normalerweise hört: Stühle, Schritte und Gespräche. Ohne sie verwechselt die Platine den Lärm mit einem der Klänge.
- **Die Antwort kommt ein bis zwei Sekunden später.** Ein sehr kurzer Klang kann auf zwei Messungen verteilt sein.
- **Der Simulator von MakeCode liefert in diesen Spalten 0.** Probiere es auf der Platine aus.

## Das Modell auf die Platine bringen

Die Platine misst, entscheidet und steuert die Ausgänge des Kits selbst, ohne Computer und Internet. Dafür braucht es zwei experimentelle Module, die die Verwaltung unter *Verwaltung > Module* installiert: **Baum für das micro:bit-Kit** (`numeros_kit_microbit`) und **micro:bit-V2-Kit** (`kit_microbit`).

1. Trainiere unter **2. Modell erzeugen** mit **Baum für das micro:bit-Kit**. Der Steckbrief sagt, wie viel Platz es auf der Platine braucht, und warnt vor Problemen mit den Daten. Die anderen Algorithmen rechnen mit Nachkommastellen und taugen nicht für diesen Download.
2. Lade unter **4. Downloads** **micro:bit-Schulkit** herunter und entpacke es.
3. Öffne `conexiones.html`. Lass die Sensoren an denselben Pins und schließe die gewünschten Ausgänge an.
4. Importiere die `.mkcd`-Datei in MakeCode, lade sie auf die Platine und schalte die Batterien ein.
5. Drücke Taste **A**: Die Platine testet die Ausgänge der Reihe nach.

Das Display zeigt die Nummer der Klasse oder „?“, wenn die Sicherheit unter 60 % liegt. Die ersten drei Klassen schalten außerdem das Rot, Gelb und Grün der Ampel ein.

### Die Ausgänge

Sie nutzen die Pins, die die Sensoren frei lassen, und ändern sich daher von Projekt zu Projekt. Die Tabelle in `conexiones.html` sagt, welche es sind.

| Ausgang | Pins | Strom (rotes Kabel) | Block |
| --- | --- | --- | --- |
| Servo | Anschlüsse S1 bis S8 der Erweiterungsplatine | VIN | **bewege Servo** auf eine Gradzahl |
| Ampel | 3 | Keiner | **Ampel**: ein Licht |
| Streifen mit 30 LEDs | 1 | VIN | **Streifen**: LEDs in einer Farbe einschalten |
| Passiver Summer | 1 | 3V3 | **piepen**, und die Musikblöcke von MakeCode |

- Zuerst wird Platz für die Ampel reserviert, dann für den Summer und zuletzt für den Streifen. Passt etwas nicht, fehlt sein Block: Nimm weniger Sensoren.
- **piepen** klingt auch über den Lautsprecher der Platine, selbst ohne Summer.
- Nutzt das Modell das Mikrofon, hört die Platine ihr eigenes Piepen und das Geräusch des Servos.

### Die Blöcke des Modells

Unter **Mein Modell** stehen **wenn** eine Klasse **beginnt** und **endet**, **wird erkannt**, **erkannte Klasse**, **Stimmen**, **Messwert von** einer Spalte, **Mindestsicherheit** und **Klasse nach 2 gleichen Messungen wechseln**. Beispiel für das Öffnen einer Tür: wenn „nah“ beginnt, **bewege Servo** S8 auf 90 Grad.

### Prüfen, ob sie wie die Plattform antwortet

![Seite, die zeigt, was die Platine erkennt](../img/guia/de/65-placa-reconoce.webp)

1. Schließe den Tab von MakeCode, öffne die `lector.html` aus diesem Download und verbinde die Platine. Du siehst die Klasse, die Prozentwerte und die Messwerte.
2. Verändere eine Minute lang, was die Sensoren messen, und speichere die CSV-Datei. Sie enthält die von der Platine gewählte Klasse.
3. Lade sie unter **3. Testen** hoch: Insgesamt müssen es 100 % sein. Dieser Wert sagt, dass beide Berechnungen gleich sind, nicht dass das Modell richtig liegt.

## Wenn etwas nicht klappt

| Was passiert | Was tun |
| --- | --- |
| Die Platine antwortet nicht | Prüfe, ob du das Programm des Projekts geladen und ihren Anschluss gewählt hast |
| Der Anschluss lässt sich nicht öffnen, oder es fehlen viele Zeilen | Schließe den Tab von MakeCode und andere Tabs mit dem Lesegerät |
| Ein Modul ändert sich im Diagramm nicht | Prüfe die Batterien der Erweiterungsplatine und die drei Kabel des Moduls |
| Das Display zeigt einen Totenkopf | Der Speicher ist voll: Speichere die CSV-Datei und lösche die Platine |
| Es fehlen Zeilen | Klicke auf **Noch einmal lesen** |
| Servo oder Streifen reagieren nicht auf Taste A | Ihr rotes Kabel gehört an VIN, und die Batterien müssen eingeschaltet sein |
| Die Platine antwortet immer dasselbe | Prüfe im Diagramm, ob sich die Messwerte ändern und jeder Sensor am richtigen Pin steckt |

## Was getestet wurde

Datenaufzeichnung, Programm mit dem Modell und Ausgänge sind auf einem echten micro:bit geprüft. Erdfeuchte, LDR, Vibration, Kraft, Ultraschall und Joystick haben dort richtig gemessen. Mit dem früheren Testprogramm gab der Reed-Sensor kein Signal, und der NTC änderte sich kaum: Ob sie jetzt funktionieren, ist nicht bestätigt. Die übrigen Module wurden nicht einzeln getestet.

Auch das Mikrofon nach Tonhöhe ist auf einem echten micro:bit geprüft. Am Computer, mit Aufnahmen aus dem Internet, die das Modell nicht kannte, lag es im Schnitt etwa 9 von 10 Mal richtig bei vier Klängen (Schläge oder Klatschen, Alarm oder Sirene, Lachen und Stille).
