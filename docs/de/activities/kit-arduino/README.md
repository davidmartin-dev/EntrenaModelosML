# Aktivitäten mit dem Arduino-UNO-R4-WiFi-Kit (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-arduino/README.md).

Vier Aktivitäten für das Schulkit. Die Platine misst mit den Modulen des Kits, die Plattform trainiert das Modell, und die Platine nutzt es allein, ohne Computer und ohne Internet.

| Aktivität | Sensoren | Klassen | Stufe | Stunden | Lernsituation des Kits |
| --- | --- | --- | --- | --- | --- |
| [1. Der Würfel, der sich selbst erkennt](1-cube.md) | Beschleunigungssensor | Seite 1 bis Seite 6, Schütteln | Klasse 7-9 | 2-3 | 6, El cubo inteligente |
| [2. Wie geht es im Klassenzimmer zu?](2-classroom.md) | Licht und Klang nach Tonhöhe | Leer, Still, In Gruppen, Schulpause | Klasse 8-10 | 2-3 | 2, Medidor de luz del aula |
| [3. Läuft die Maschine rund?](3-machine.md) | Beschleunigungssensor und Klang nach Tonhöhe | Aus, Normal, Unwucht | Klasse 10 bis Oberstufe | 3 | Neu |
| [4. Was klingt da?](4-sounds.md) | Klang nach Tonhöhe | Klatschen, Pfeife, Stimme, Stille, Klassenlärm | Klasse 9 bis Oberstufe | 2-3 | Neu |

Beginne mit 1: Sie braucht nur einen Sensor und lässt sich mit bloßem Auge überprüfen.

Die Lernsituationen des Kits stehen auf der Seite [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html), auf Spanisch. Dort schreiben die Lernenden die Regeln selbst, hier lernt sie ein Modell. Beide Lösungen zu vergleichen ist die beste Frage jedes Arbeitsblatts.

**Du brauchst:** pro Gruppe das Kit, ein USB-Datenkabel und einen Computer mit der Arduino-IDE und Chrome oder Edge. Für den Betrieb ohne Kabel eine Powerbank. Die Verwaltung muss die Module „Baum für das Arduino-Kit“ und „Arduino-UNO-R4-WiFi-Kit“ installiert haben (siehe [Anleitung zum Kit](../../arduino-kit.md)).

## Gemeinsame Schritte

1. **Projekt erstellen**, Typ **Zahlen (Sensoren)**, und die Klassen mit den Namen und in der Reihenfolge des Arbeitsblatts. Das Programm benutzt sie.
2. **Das Aufzeichnungsprogramm herunterladen** mit **Mit dem Arduino-Kit aufzeichnen**: Kreuze nur die Sensoren des Arbeitsblatts an sowie Potentiometer, Taster und Display, falls vorhanden.
3. **Verbinden:** jedes Modul, wie es in `conexiones.html` steht, bei stromloser Platine, und dann das Programm hochladen.
4. **Die Sensoren prüfen**, im Diagramm von `lector.html`: Bewegst oder verdeckst du einen, muss sich der Wert ändern.
5. **Aufnehmen.** Wähle die Klasse und nimm auf: Es sind 10 Zeilen, eine pro Sekunde. Mach mindestens **3 Durchgänge pro Klasse** und ändere jedes Mal etwas.
6. **Importieren.** Speichere die CSV-Datei im Leseprogramm und importiere sie ins Projekt. Doppelte Zeilen werden verworfen.
7. **Die Testzeilen aufnehmen.** Klicke auf **Platine löschen** und nimm **1 weiteren Durchgang pro Klasse** auf, am besten mit einer anderen Person. Speichere diese zweite CSV-Datei, aber **importiere sie nicht**.
8. **Trainieren** mit **Baum für das Arduino-Kit**, einmal mit einem Baum und einmal mit dem Wald.
9. **Die Treffer messen.** Wähle unter **3. Testen** ein Modell, kreuze **Mit einem anderen Modell vergleichen** an und lade die zweite CSV-Datei hoch. Es erscheint eine Tabelle mit den Treffern jeder Klasse.
10. **Nachsehen, wie es entscheidet**, im Steckbrief des Modells: Nach welchem Messwert fragt es zuerst?
11. **Auf die Platine bringen.** Lade unter **4. Downloads** **Arduino-Schulkit (UNO R4 WiFi)** herunter. Ersetze in „dein Teil“ des Programms `alEmpezar` und `enCadaMedida` durch die des Arbeitsblatts. Lass den Rest, wie er ist.

Sagt die IDE, dass es einen Namen wie `CLASE_SCHUTTELN` nicht gibt, heißt die Klasse des Projekts anders. Die richtigen Namen stehen in der Zeile `enum` des Programms, ohne Umlautpunkte und Leerzeichen.

**Irrt sich das Modell,** sieh nach, welche Klassen es verwechselt, und nimm davon mehr Zeilen auf. Trainiere danach und bring das Modell wieder auf die Platine.

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Daten | 25 oder mehr verschiedene Zeilen pro Klasse, mit abwechslungsreichen Situationen | Wenige oder fast gleiche Zeilen |
| Test | Misst mit Zeilen, die das Modell nicht kennt, und erklärt die Fehler | Sieht nur den Prozentwert im Steckbrief an |
| Programm | Läuft auf der Platine und hat eine eigene Änderung | Nutzt das Programm unverändert |
| Reflexion | Vergleicht das Modell mit einer Regel „falls ... dann“ und sagt, wann was besser ist | Sagt, dass es sich irrt, ohne zu erklären, warum |
