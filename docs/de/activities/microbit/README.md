# Aktivitäten mit micro:bit V2 (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/microbit/README.md).

Fünf Aktivitäten nach den [Projekten mit CreateAI](https://microbit.org/projects/make-it-code-it/) der Micro:bit Foundation. Die Platine sammelt die Daten, die Plattform trainiert das Modell, und die Platine nutzt es allein, ohne Computer und ohne Internet.

| Aktivität | Sensoren | Klassen | Stufe | Stunden |
| --- | --- | --- | --- | --- |
| [1. Trainingsuhr](1-exercise-timer.md) | Beschleunigungssensor | Bewegung, Ohne Bewegung | Klasse 7-8 | 2 |
| [2. Aktivitätsuhr](2-activity-timer.md) | Beschleunigungssensor | Gehen, Springen, Ruhig | Klasse 7-9 | 2 |
| [3. Geschichtenfreund](3-storytelling-friend.md) | Beschleunigungssensor | Springen, Rollen, Schlafen | Klasse 7-8 | 2-3 |
| [4. Lichtschalter](4-light-switch.md) | Beschleunigungssensor und Mikrofon | Klatschen, Winken, Ruhig | Klasse 8-10 | 2-3 |
| [5. Sportprotokoll](5-sports-logger.md) | Beschleunigungssensor | Ruhig, Gehen, Rennen | Klasse 9 bis Oberstufe | 3 |

Beginne mit 1: Sie hat nur zwei Klassen und lässt sich mit einer Stoppuhr überprüfen. 4 ist die schwierigste, weil die Gesten kurz sind.

**Du brauchst:** pro Gruppe einen micro:bit V2 mit USB-Kabel, Batteriehalter und Band oder Gummi sowie einen Computer mit Internet für MakeCode. Die Verwaltung muss die Module „Baum für micro:bit V2“ und „micro:bit V2 (MakeCode)“ installiert haben (siehe [Anleitung zu micro:bit](../../microbit.md)).

## Gemeinsame Schritte

1. **Projekt erstellen**, Typ **Zahlen (Sensoren)**, und die Klassen mit genau den Namen des Arbeitsblatts. Das Programm benutzt sie.
2. **Das Aufzeichnungsprogramm herunterladen** mit **Mit micro:bit aufzeichnen**: eine Platine und nur die Sensoren des Arbeitsblatts. In MakeCode importieren und auf die Platine laden.
3. **Aufnehmen.** Befestige die Platine, wähle mit **B** die Klasse und drücke **A**: Es werden 10 Zeilen aufgenommen, eine pro Sekunde. Mach mindestens **3 Durchgänge pro Klasse**. Beginne die Bewegung, bevor du A drückst, oder bitte jemand anderen, zu drücken.
4. **Die Zeilen übertragen.** Schließe die Platine an, lade die CSV-Datei aus **MY_DATA.HTM** herunter und importiere sie ins Projekt. Bewahre die Datei auf.
5. **Die Testzeilen aufnehmen.** Lösche das Gespeicherte (zweimal **A+B**) und nimm **1 weiteren Durchgang pro Klasse** auf, am besten mit einer anderen Person. Lade diese zweite CSV-Datei herunter, aber **importiere sie nicht**.
6. **Trainieren** mit **Baum für micro:bit V2**, einmal mit einem Baum und einmal mit dem kleinen Wald. Lies die **Prüfungen** im Steckbrief.
7. **Die Treffer messen.** Wähle unter **3. Testen** das Modell, kreuze **Mit einem anderen Modell vergleichen** an und lade die zweite CSV-Datei mit **Eine .csv-Datei testen** hoch. Es erscheint eine Tabelle mit den Treffern jeder Klasse und darunter die falschen Zeilen.
8. **Auf die Platine bringen.** Lade unter **4. Downloads** **micro:bit V2 (MakeCode)** herunter und importiere es in MakeCode.
9. **Das Programm einsetzen.** Klicke in MakeCode auf **JavaScript**, lösche alles in `main.ts`, füge das Programm des Arbeitsblatts ein und kehre zu **Blöcke** zurück. Klicke auf **Herunterladen**, um es auf die Platine zu laden.

Markiert MakeCode einen Namen wie `ClaseML.Springen` rot, heißt die Klasse des Projekts anders. Schreib `ClaseML.` und wähle den richtigen Namen aus der Liste. Umlautpunkte und Leerzeichen verschwinden: „Ohne Bewegung“ ist `ClaseML.OhneBewegung`.

**Irrt sich das Modell,** sieh nach, welche Klassen es verwechselt, lösche die schlecht aufgenommenen Zeilen und nimm mehr von diesen Klassen auf. Trainiere, lade herunter und füge das Programm wieder ein.

## Vergleich mit CreateAI

[micro:bit CreateAI](https://createai.microbit.org) macht dasselbe mit einem neuronalen Netz und nur mit dem Beschleunigungssensor. Beide Werkzeuge zu vergleichen ist ein guter Abschluss und hilft, diese Plattform zu verbessern.

CreateAI braucht Chrome oder Edge und [eine Platine mit Bluetooth oder zwei Platinen ohne](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Nutze bei beiden dieselben Klassen, dieselbe Person, dieselbe Lage der Platine und gleich viele aufgenommene Sekunden.
2. Trainiere in beiden und lade die Modelle nacheinander auf die Platine.
3. Schreib eine ungeordnete Liste mit 10 Wiederholungen jeder Klasse. Eine Person liest vor, eine andere macht 3 Sekunden lang die Bewegung, und eine dritte notiert die Antwort der Platine.
4. Wiederhole dieselbe Liste mit dem anderen Modell.

| Klasse | Treffer mit EntrenaModelosML | „Weiß nicht“ | Treffer mit CreateAI | Keine Antwort |
| --- | --- | --- | --- | --- |
| | von 10 | | von 10 | |
| | von 10 | | von 10 | |
| | von 10 | | von 10 | |

Bei 10 Wiederholungen kann ein Unterschied von ein oder zwei Treffern Zufall sein.

Für die Besprechung: Welches antwortet schneller? Welches erklärt, warum es so entscheidet? Wo bleiben die Daten jeweils?

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Daten | 30 oder mehr Zeilen pro Klasse, abwechslungsreich und mit immer gleich sitzender Platine | Wenige oder lauter gleiche Zeilen |
| Test | Misst mit Zeilen, die das Modell nicht kennt, und erklärt die Fehler | Sieht nur den Prozentwert im Steckbrief an |
| Programm | Läuft auf der Platine und hat eine eigene Änderung | Nutzt das Programm unverändert |
| Reflexion | Erklärt, was das Modell nicht erkennen kann und warum | Sagt, dass es sich irrt, ohne zu erklären, warum |
