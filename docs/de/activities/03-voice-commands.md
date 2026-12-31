# Aktivität 3. Ein Roboter, der aufs Wort hört

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../actividades/03-ordenes-voz.md).

**Stufe:** Klasse 10, Oberstufe oder Berufsschule · **Dauer:** 3 oder 4 Stunden zu je 50 Minuten · **Sozialform:** Teams zu 3 · **Projekttyp:** Klänge

Jedes Team trainiert ein Modell, das vier Sprachbefehle und die Stille erkennt, und bewegt damit eine Figur in TurboWarp oder, mit mehr Zeit, eine ESP32-S3-Platine mit Mikrofon. Es ist die anspruchsvollste der ersten drei: Klänge schwanken stark (Stimmen, Abstand, Lärm), und die Klasse „Hintergrund“ ist unverzichtbar.

## Ziele

- Repräsentative Tondaten sammeln: mehrere Stimmen, Abstände und Hintergrundgeräusche.
- Algorithmen vergleichen (MFCC-Fingerabdruck gegen Netz mit Spektrogramm): Treffer, Größe und Geschwindigkeit.
- Das Modell in einem System nutzen, das handelt: Konfidenzschwelle und fortlaufende Erkennung.

## Vorbereitung

- Ein Klangprojekt pro Team.
- Computer mit Mikrofon (oder Headsets). Die Adresse muss mit `https://` beginnen.
- Für die Variante mit Platine: eine ESP32-S3 mit Mikrofon (zum Beispiel XIAO ESP32S3 Sense) und die Arduino-IDE mit installiertem ESP32-Kern. Die Anleitung unter **Downloads** nennt, was gebraucht wird.
- Optional: der Datensatz `ejemplos/` *audio_ordenes* (240 englische Aufnahmen aus Speech Commands), um mit einem großen Datensatz zu vergleichen.

Anleitung für das Projekt (zum Kopieren und Einfügen):

```markdown
## Aufgabe: Sprachbefehle

Klassen: **vor**, **zurueck**, **links**, **rechts** und **hintergrund**.

1. Nimm jeden Befehl **20 Mal** oder öfter mit dem **Mikrofon** auf: Jede Sekunde ist ein Beispiel, sag den Befehl also einmal pro Sekunde.
2. **Alle im Team** sollen aufnehmen, aus verschiedenen Abständen.
3. Nimm bei **hintergrund** 30 Sekunden Stille, Klassenlärm und Leute auf, die über anderes reden.
4. Trainiere mit *Fingerabdruck des Klangs* und mit *Geräuscherkenner (Spektrogramm)* und vergleiche.
```

## Stunde 1: aufnehmen

1. **(10 min) Einstieg.** Hört euch dasselbe Wort von drei Personen an. Klingt es gleich? Was ändert sich? Erkläre, dass das Modell nicht das Wort bekommt, sondern eine Sekunde Klang, die die Plattform in eine Art Bild des Klangs verwandelt (Spektrogramm).
2. **(30 min) Aufnahme.** Abwechselnd in einer ruhigen Ecke und danach im normalen Klassenraum. Jede aufgenommene Sekunde ist ein Beispiel: Der Befehl sollte in der Mitte der Sekunde liegen. Hört euch einige Beispiele an und legt abgeschnittene in den Papierkorb.
3. **(10 min) Hintergrund.** Nimm die Klasse **hintergrund** auf. Ohne sie bewegt sich der Roboter bei jedem Geräusch.

## Stunde 2: trainieren und vergleichen

1. **(15 min) Zwei Modelle.** Trainiert *Klangfingerabdruck (MFCC + Bäume)* und *Geräuscherkenner (Spektrogramm)*. Vergleicht in den Steckbriefen Treffer, Größe und Trainingszeit.
2. **(20 min) Tests.** Unter **3. Testen** mit *Mit einem anderen Modell vergleichen* und fortlaufendem Mikrofon. Lasst jemanden aus einem anderen Team probieren: Wird die Stimme verstanden?
3. **(15 min) Verbessern.** Nehmt auf, was nicht klappt (andere Stimme, weiter weg, mehr Lärm), und trainiert neu.

## Stunde 3 (und 4): ein Roboter, der gehorcht

**Variante A, TurboWarp.** Ladet unter **4. Downloads → TurboWarp** die Erweiterung und programmiert:

- `ununterbrochen zuhören [einschalten]` beim Klick auf die grüne Flagge;
- `wenn [links] erkannt wird` → drehen und gehen; genauso mit den anderen Befehlen;
- Befehle mit `Konfidenz von [erkannte Klasse]` unter 70 ignorieren, damit Lärm die Figur nicht bewegt.

**Variante B, ESP32-S3-Platine.** Wählt unter **4. Downloads → ESP32-S3** eure Platine und *Das Mikrofon der Platine*. Öffnet das Projekt in der Arduino-IDE, folgt der `LEEME.md` (Einstellungen der Platine, PSRAM und Partitionen) und ladet es hoch. Der serielle Monitor zeigt den erkannten Befehl und seine Konfidenz. Aufgabe: für jeden Befehl eine andere LED einschalten oder zwei Servos oder ein Roboterauto bewegen.

**(15 min) Besprechung:**

- Welcher Algorithmus kam mit neuen Stimmen besser zurecht? Und auf der Platine: Welcher passt hinein und welcher antwortet schneller?
- Was passierte, bevor ihr eine gute Klasse „Hintergrund“ hattet?
- Welche Risiken hat ein Sprachassistent, der immer zuhört? Wo liegen die Aufnahmen dieser Plattform? (Auf dem Server der Schule, nicht im Internet.)

## Zum Weitermachen

- *YAMNet* verwenden (genauer, passt aber nicht auf die Platine) und über das Gleichgewicht zwischen Genauigkeit und Größe sprechen.
- Auf der Platine messen, wie lange jede Erkennung dauert.
- Ein Aktivierungswort („Roboter“) als eigene Klasse hinzufügen, sodass der Roboter erst gehorcht, wenn er es gehört hat.

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Audiodaten | Mehrere Stimmen und Abstände, vollständige Klasse „Hintergrund“ | Nur eine Stimme oder ohne „Hintergrund“ |
| Vergleich | Vergleicht zwei Algorithmen anhand von Daten (Treffer, Größe, Zeit) | Wählt ohne Vergleich |
| Test mit anderen Personen | Testet mit fremden Stimmen und verbessert | Testet nur mit der eigenen Stimme |
| System | Nutzt eine Konfidenzschwelle und reagiert im Klassenraum gut | Wird von jedem Geräusch ausgelöst |
| Reflexion | Spricht über Datenschutz und Grenzen des Modells | Stellt keinen Bezug zu echten Anwendungen her |
