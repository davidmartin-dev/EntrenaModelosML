# Kurzanleitung für Schülerinnen und Schüler

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../guia-alumnado.md).

Du bringst einem Computer bei, Dinge zu erkennen: Sätze, Fotos, Klänge oder Messwerte von Sensoren. Programmiert wird dabei nicht: Er bekommt **Beispiele** und lernt daraus. Was er lernt, nennen wir **Modell**.

Im [Bildführer](visual-guide.md#2-das-projekt) kannst du dir alle Seiten ansehen.

## Anmelden

1. Öffne im Browser die Adresse, die du von deiner Lehrkraft bekommst.
2. Gib unter **In mein Projekt** den Namen des Projekts und sein Passwort ein. Groß- und Kleinschreibung und Akzente im Namen spielen keine Rolle.
3. Hast du von deiner Lehrkraft einen **Gruppencode** bekommen, kannst du unter **Ein neues Projekt erstellen** ein eigenes Projekt anlegen. Schreib dir Name und Passwort gut auf: Ohne sie kommst du nicht wieder hinein.

![In das Projekt gehen](../img/guia/de/01-portada.webp)

Zuerst siehst du die Anleitung deiner Lehrkraft. Mit der Schaltfläche **Anleitung** kannst du sie jederzeit wieder lesen.

## Die vier Schritte

Oben hast du immer die vier Schritte. Du kannst jederzeit zwischen ihnen wechseln.

### 1. Daten: Beispiele sammeln

![Klassen und Beispiele](../img/guia/de/11-datos-imagen.webp)

- Lege für alles, was erkannt werden soll, eine **Klasse** an: „Stein“, „Papier“, „Schere“. Es braucht mindestens zwei.
- Füge jeder Klasse **Beispiele** hinzu:
  - bei Bildern Fotos mit der **Kamera** oder Dateien;
  - bei Klängen Aufnahmen mit dem **Mikrofon** (jede Sekunde ist ein Beispiel; mit **Wörter aufnehmen** jedes Wort);
  - bei Texten Sätze, einer pro Zeile;
  - bei Zahlen Zeilen mit Messwerten (zum Beispiel eines Sensors), eine pro Zeile, oder eine `.csv`-Datei. Alle Zeilen müssen dieselben Zahlen in derselben Reihenfolge haben.
- Was nichts taugt, markierst du und legst es in den **Papierkorb**. Von dort kannst du es zurückholen.

> **Der Trick:** Sorge für Vielfalt. Fotos mit verschiedenen Hintergründen, Lichtverhältnissen und Positionen; verschiedene Stimmen; kurze und lange Sätze. Soll es erkennen, wann nichts da ist, lege eine Klasse „nichts“ oder „Hintergrund“ an.

### 2. Modell erzeugen: trainieren

![Modell erzeugen](../img/guia/de/30-generar-modelo.webp)

1. Wähle einen Algorithmus. Fang mit einem **Zum Einstieg** an. Unter **Wie lernt es?** steht, was er macht.
2. Klicke auf **Trainieren**. Du siehst, wie lange es noch dauert; trainieren gerade andere Projekte, wartest du, bis du dran bist.
3. Am Ende erscheint dein Modell unter **Modelle des Projekts**. Öffne seinen **Steckbrief** (das Symbol mit den Balken), um zu sehen, wie gut es trifft, welche Klassen es verwechselt und wie es entscheidet.

### 3. Testen: Hat es gelernt?

![Testen](../img/guia/de/51-pruebas-imagen.webp)

Teste mit **neuen** Beispielen, die das Modell nicht gesehen hat: ein anderes Foto, eine andere Stimme, ein erfundener Satz, eine neu gemessene Zeile. Sieh dir an, welche Klasse es wählt und wie sicher es ist (der Prozentwert).

- Irrt es sich, geh zurück zu **1. Daten**, füge ähnliche Beispiele wie die falsch erkannten hinzu und trainiere noch einmal.
- Klicke auf **Warum?**, um zu sehen, welches Wort, welcher Moment, welcher Teil des Fotos oder welcher Messwert entschieden hat. Prüfe, ob es auf das Richtige achtet.
- Mit **Mit einem anderen Modell vergleichen** siehst du, ob das neue Modell besser ist als das alte.

Was du hier testest, wird nicht im Projekt gespeichert.

### 4. Downloads: mitnehmen

Wähle das Modell und lade es für das herunter, was du benutzen willst: **TurboWarp**, **App Inventor**, eine **Platine** (ESP32, Arduino, micro:bit oder CyberPi), **MicroPython**, **Python** oder eine **Webseite**. Die Schaltfläche **Anleitung** sagt dir, wie es geht. Es funktioniert ohne Internet.

![Downloads](../img/guia/de/60-descargas.webp)

## Wenn etwas nicht klappt

| Was passiert | Was tun |
| --- | --- |
| „Name oder Passwort falsch“ | Prüfe den Namen des Projekts. Hast du das Passwort vergessen, bitte deine Lehrkraft, es zu ändern |
| Kamera oder Mikrofon gehen nicht an | Klicke auf das Schloss in der Adressleiste und erlaube Kamera oder Mikrofon |
| Ich kann nicht trainieren | Es braucht zwei Klassen mit je 2 oder mehr Beispielen |
| Es dauert lange | Andere Trainings sind vorher dran. Füge inzwischen weitere Beispiele hinzu |
| Es trifft selten | Mehr Vielfalt bei den Beispielen, deutlicher verschiedene Klassen, oder probiere einen anderen Algorithmus |
