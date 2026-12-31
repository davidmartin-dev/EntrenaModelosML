# Daten mit micro:bit V2 aufzeichnen (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../microbit.md).

Ein micro:bit V2 kann mit seinen Sensoren messen und die Zeilen eines Projekts vom Typ **Zahlen (Sensoren)** erzeugen. Die Plattform bereitet das Programm für die Platine vor, und du lädst es mit [MakeCode](https://makecode.microbit.org). Programmieren ist nicht nötig.

![Fenster „Mit micro:bit aufzeichnen“](../img/guia/de/21-microbit-una-placa.webp)

## Mit einer Platine

1. Lege die Klassen des Projekts an (zum Beispiel *Ruhig*, *Gehen* und *Springen*). Das Programm enthält sie: Änderst du sie später, lade es neu herunter.
2. Klicke auf das Symbol der Platine, **Mit micro:bit aufzeichnen**, wähle die Sensoren und klicke auf **Programm herunterladen**.
3. Klicke auf makecode.microbit.org auf **Importieren**, **Datei importieren** und wähle die Datei `.mkcd`. Lade das Programm danach mit **Herunterladen** auf die Platine.
4. Auf der Platine:

   | Taste | Was es tut |
   | --- | --- |
   | **B** | Wechselt die Klasse. Der Bildschirm zeigt ihre Nummer |
   | **A** | Nimmt 10 Zeilen auf, eine pro Sekunde. Läuft schon eine Aufnahme, stoppt sie |
   | **A+B**, zweimal hintereinander | Löscht alles Gespeicherte. Beim ersten Mal erscheint „?“ |

   Die LED in der Ecke blinkt bei jeder Zeile. Das Häkchen zeigt an, dass die Aufnahme fertig ist, der Totenkopf, dass der Speicher voll ist.
5. Trenne die Platine und schließe sie wieder an. Öffne auf dem Laufwerk **MICROBIT** die Datei **MY_DATA.HTM** und lade die CSV-Datei herunter.
6. Klicke im Projekt auf **Importieren** und wähle die CSV-Datei. Jede Zeile kommt in ihre Klasse.

**Lade die CSV-Datei herunter, bevor du ein anderes Programm überträgst:** Beim Übertragen werden die gespeicherten Daten gelöscht.

## Mit zwei Platinen

Eine Platine misst, die andere hängt am Computer und speichert. Die messende kann an der Kleidung oder an einem Gegenstand sitzen, und ihre Tasten bleiben frei, um sie als Sensoren zu nutzen.

1. Wähle **Zwei Platinen** und für jedes Paar in der Klasse eine andere Funkgruppe.
2. Lade beide Programme herunter und übertrage jedes auf seine Platine.
3. Nimm mit den Tasten der speichernden Platine auf. Ein Kreuz auf ihrem Bildschirm zeigt an, dass von der anderen nichts ankommt.
4. Lade die CSV-Datei der speichernden Platine herunter, wie im vorigen Fall. Die Zeilen kommen auch über USB: in MakeCode über **Gerätedaten anzeigen** und die Schaltfläche zum Speichern des Rohtexts. Auch diese `.txt`-Datei lässt sich importieren.

![Mit zwei micro:bit per Funk aufzeichnen](../img/guia/de/22-microbit-dos-placas.webp)

## Was jeder Sensor misst

Jede Zeile fasst eine Sekunde mit 50 Messungen zusammen, in ganzen Zahlen.

| Sensor | Spalten |
| --- | --- |
| Beschleunigungssensor | Für jede Achse: Mittelwert, Schwankung, Minimum und Maximum (`media_x`, `var_x`, `min_x`, `max_x` …). Und die Gesamtkraft: `fuerza_media` und `fuerza_var`. In Tausendstel g: Liegt die Platine still, zeigt sie etwa 1000 Kraft |
| Mikrofon | `sonido_media` und `sonido_max` (Lautstärke, von 0 bis 255) und `golpes` (wie oft die Lautstärke plötzlich steigt). Wörter erkennt es nicht: Dafür gibt es das [Aktivierungswort](#das-aktivierungswort) |
| Licht | `luz` (von 0 bis 255), gemessen mit dem Bildschirm. Bemerkt nur starkes Licht: Bei normaler Zimmerbeleuchtung kann der Wert 0 sein |
| Temperatur | `temperatura` des Prozessors in °C. Meist etwas höher als die der Luft |
| Kompass | `campo_x`, `campo_y` und `campo_z` (Magnetfeld in µT). Die Platine kann eine Kalibrierung verlangen: Neige sie, bis der Bildschirm gefüllt ist |
| Tasten | `boton_a` und `boton_b`: 1, wenn sie in dieser Sekunde gedrückt wurden |
| Logo | `logo`: 1, wenn es in dieser Sekunde berührt wurde |

## Ein Modell für die Platine trainieren

Der Algorithmus **Baum für micro:bit V2** ist ein eigenes experimentelles Modul: Die Verwaltung installiert es mit seiner `.zip`-Datei unter *Verwaltung > Module*. Danach erscheint es in Zahlenprojekten unter **2. Modell erzeugen**.

- **Ein Baum** wird im Steckbrief gezeichnet und lässt sich lesen. **Ein kleiner Wald** vereint 10 Bäume, die abstimmen, und trifft bei Gesten meist besser.
- Das Modell rechnet wie die Platine mit ganzen Zahlen, damit beide dasselbe antworten.

Vor dem Lernen prüft es die Zeilen und hält das Ergebnis im Steckbrief des Modells unter **Prüfungen** fest:

| Was geprüft wird | Warnt | Bricht ab |
| --- | --- | --- |
| Größe | Mehr als 45 KB | Mehr als 100 KB (das leere Programm lässt etwa 173 KB frei) |
| Zeilen pro Klasse | Weniger als 20, oder eine Klasse mit mehr als dem Dreifachen einer anderen | Weniger als 5 |
| Spalten | Mehr als 18, oder eine, die sich nie ändert | Wenn es nicht die eines micro:bit sind |
| Werte | | Mit Nachkommastellen oder für den Sensor unmöglich |
| Ort | Wenn sich das Modell auf Licht, Temperatur oder Kompass stützt und es andere Sensoren gibt | |

Die Größe ist eine Schätzung, abgeglichen mit dem offiziellen Compiler. Das Modell lässt sich unter **Testen** benutzen und auch für TurboWarp, App Inventor, Python und HTML herunterladen.

## Das Modell auf die Platine bringen

Der Exporter **micro:bit V2 (MakeCode)** ist ein weiteres experimentelles Modul: Die Verwaltung installiert es mit seiner `.zip`-Datei unter *Verwaltung > Module*. Er erscheint nur bei Modellen des vorigen Algorithmus.

1. Wähle unter **4. Downloads** das Modell und lade **micro:bit V2 (MakeCode)** herunter.
2. Klicke auf makecode.microbit.org auf **Importieren**, **Datei importieren** und wähle die `.mkcd`-Datei. Schließe die Platine an und klicke auf **Herunterladen**.
3. Benutze die Platine wie beim Aufnehmen der Zeilen. Der Bildschirm zeigt die Nummer der Klasse oder „?“, wenn das Modell unsicher ist.

![Das in MakeCode geöffnete Projekt](../img/microbit-makecode.png)

Die Platine misst eine Sekunde, entscheidet und misst erneut, ohne Computer und Internet. Die Blöcke stehen in der Gruppe **Mein Modell**:

| Block | Wozu er dient |
| --- | --- |
| **wenn** eine Klasse **beginnt** | Etwas tun, wenn die Platine sie zu erkennen beginnt |
| **wenn** eine Klasse **endet** | Etwas tun, wenn sie nicht mehr erkannt wird. Liefert die **Dauer** in Millisekunden |
| eine Klasse **wird erkannt** | In einem „wenn“ verwenden |
| **erkannte Klasse** und **Stimmen** | Anzeigen, per Funk senden oder speichern |
| **Mindestsicherheit** | Bei weniger Stimmen lautet die Antwort **weiß nicht**. Beginnt bei 60 von 100 |
| **Klasse nach 2 gleichen Messungen wechseln** | Wechsel wegen einer einzelnen Sekunde vermeiden. Die Platine antwortet dann langsamer |
| **jede Messung über USB schreiben** | Klasse, Sicherheit und Spalten sehen und die Antwort mit der unter **Testen** vergleichen |

- „Weiß nicht“ erscheint, wenn die Stimmen verteilt sind. Bei etwas nie Gesehenem kann sich das Modell mit großer Sicherheit irren: Nimm auch eine Klasse mit anderen Dingen auf.
- Trainierst du neu, lade das Projekt noch einmal herunter. Hinzugefügte Blöcke werden nicht in das neue übernommen.
- Nutzt das Modell das Mikrofon, hört sich die Platine selbst, wenn das Programm einen Ton abspielt.

### Das Aktivierungswort

Beim Herunterladen von **micro:bit V2 (MakeCode)** kannst du das spanische **Aktivierungswort** „música“ wählen. Das Projekt enthält dann den Block **beim Hören von „música“** in der Gruppe **Wort**. Er funktioniert gleichzeitig mit deinem Modell und ohne Internet.

- Das Wort ist fertig trainiert und lässt sich nicht austauschen. Für eigene Wörter siehe [Eure eigenen Wörter](#eure-eigenen-wörter).
- **Es trifft nicht immer.** Beim Test mit einer Platine wurden 18 von 20 gehört. Bei Aufnahmen anderer Stimmen waren es 80 bis 85 von 100, und etwa einmal pro Stunde Sprache wurde das Wort fälschlich gehört. Verwende es für nichts Wichtiges.
- Hört die Platine es nicht, senke die Mindestsicherheit oder geh näher heran. Löst es von selbst aus, erhöhe sie auf 80.
- Die Platine hört ständig zu, speichert oder sendet den Ton aber nicht.
- Es braucht etwa ein Drittel des Prozessors und rund 50 KB. Das erste Herunterladen dauert länger, weil MakeCode diesen Teil über das Internet kompilieren muss.
- Im Simulator tut der Block nichts: Man muss ihn auf der Platine ausprobieren.

Das Netz wurde mit [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/) von MLCommons trainiert (CC-BY 4.0).

### Eure eigenen Wörter

Die Platine kann auf **ein bis drei von der Gruppe aufgenommene Wörter** hören. Dafür braucht es zwei weitere experimentelle Module, die die Verwaltung unter *Verwaltung > Module* installiert: **Wörter für micro:bit V2** (`audio_palabras`) und **Wörter auf dem micro:bit V2 (MakeCode)** (`microbit_palabras`). Das erste braucht TensorFlow, wie die anderen Algorithmen mit Netzen.

1. Lege ein **Klang**-Projekt mit einer Klasse pro Wort und einer weiteren namens **Andere Wörter** an.
2. Öffne in der Klasse des Wortes das **Mikrofon** und klicke auf **Wörter aufnehmen**. Sag es mehrmals, mit einer Sekunde Stille dazwischen. Jedes Mal entsteht ein Beispiel. Hast du schon eine lange Aufnahme, kreuze vor dem Hochladen **Jedes Wort der Aufnahme als Beispiel speichern** an.
3. Nimm in **Andere Wörter** mit **Aufnehmen** Gespräche, andere Wörter und den Klassenlärm auf: eine halbe Minute oder mehr.
4. Trainiere mit **Wörter für micro:bit V2** und lies die Hinweise im Steckbrief.
5. Lade unter **4. Downloads** **Wörter auf dem micro:bit V2 (MakeCode)** herunter und importiere es in MakeCode wie die anderen.

Was es gelingen lässt:

- **Wörter mit drei oder mehr Silben**, die sich nicht ähneln.
- **Aufnehmen soll, wer die Platine benutzt**, mindestens 3 Mal. Stimmen ohne Aufnahme werden viel schlechter erkannt.
- **24 oder mehr Aufnahmen** von jedem Wort, mit etwas wechselndem Abstand und Lautstärke.

| Block | Wozu er dient |
| --- | --- |
| **beim Hören von** einem Wort | Etwas tun, wenn die Platine es erkennt |
| **Mindestsicherheit** | Beginnt bei 70 von 100. Erhöhe sie, wenn es von selbst auslöst, und senke sie, wenn das Wort nicht gehört wird |
| **Sicherheit für** ein Wort **jetzt** | Sehen, wie sie sich beim Sprechen ändert |

Um zu messen, wie gut es auf deiner Platine klappt, lass „beim Hören“ eine Variable um eins erhöhen und die Zahl anzeigen. Sag das Wort 20 Mal und sieh nach, wie viele gezählt wurden. Lass die Platine danach 10 Minuten in einem Gespräch, ohne es zu sagen: Alles, was sie zählt, sind Fehlalarme.

Das Ausgangsnetz und die Vergleichswörter sind spanisch. Bei Wörtern aus anderen Sprachen kann es mehr Fehlalarme geben.

Es gibt [fünf fertige Aktivitäten](activities/microbit/README.md), angelehnt an die von CreateAI, mit einem Programm zum Einfügen.

## Tipps

- Wähle nur die nötigen Sensoren. Mit weniger Spalten passen mehr Zeilen hinein, und das Modell ist leichter zu verstehen.
- Verwende in einem Projekt immer dieselben Sensoren: Alle Zeilen müssen dieselben Spalten haben.
- Die Plattform verwirft wiederholte Zeilen. Bei Sensoren, die sich wenig ändern, wie nur der Temperatur, bleiben wenige übrig.
- Nimm jede Klasse mehrmals auf, mit verschiedenen Personen und gleich sitzender Platine.
- Der micro:bit V1 ist nicht geeignet: Er hat weder Datenaufzeichnung noch Mikrofon noch Touch-Logo.

## Eine eigene CSV-Datei mit Spalte „clase“

**Importieren** nimmt jede CSV-Datei mit Kopfzeile und einer Spalte namens `clase` (oder `class`, `classe`, `Klasse`, `klasea`, `etiqueta` oder `label`) an beliebiger Stelle. Fehlende Klassen werden angelegt.
