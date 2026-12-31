# Aktivitäten mit dem micro:bit-V2-Kit (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-microbit/README.md).

Fünf Aktivitäten für das Schulkit. Die Platine misst mit den Modulen des Kits und ihren eigenen Sensoren, die Plattform trainiert das Modell, und die Platine steuert die Ausgänge des Kits allein, ohne Computer und ohne Internet.

| Aktivität | Sensoren | Klassen | Stufe | Stunden | Lernsituation des Kits |
| --- | --- | --- | --- | --- | --- |
| [1. Der Blumentopf, der Bescheid sagt](1-plant-pot.md) | Bodenfeuchte und Licht (LDR) | Gut, Braucht Wasser, Zu viel Sonne | Klasse 7-9 | 2-3 | 6, La maceta inteligente |
| [2. Die Kiste, die merkt, wer sie anfasst](2-box.md) | Beschleunigungssensor, Erschütterung und Licht (LDR) | In Ruhe, Wird bewegt, Wird geklopft, Offen | Klasse 7-9 | 2-3 | 5, Alarma para una caja secreta |
| [3. Besser einparken](3-parking.md) | Ultraschall | Ruhig, Kommt langsam, Kommt schnell, Entfernt sich | Klasse 8-10 | 2 | 9, Aparcar con el oído |
| [4. Gesten mit dem Joystick](4-joystick.md) | Joystick | Ruhig, Kreis, Zickzack, Rütteln | Klasse 7-10 | 2 | 10, Atrapa la moneda |
| [5. Geräusche im Klassenzimmer](5-sounds.md) | Mikrofon der Platine, nach Tonhöhe | Klatschen, Pfeife, Stimme, Stille, Klassenlärm | Klasse 9 bis Oberstufe | 2-3 | Neu |

Beginne mit 4, die nur ein Modul braucht und in wenigen Minuten aufgenommen ist. Für 5 genügt die Platine, mit dem LED-Streifen sieht es aber besser aus.

Die Lernsituationen des Kits stehen auf der Seite [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html), auf Spanisch und für die 6. Klasse gedacht. Dort schreiben die Lernenden die Regeln selbst, hier lernt sie ein Modell. Darum sind diese Arbeitsblätter für die Klassen 7 bis Oberstufe. Beide Lösungen zu vergleichen ist die beste Frage jedes Arbeitsblatts.

**Du brauchst:** pro Gruppe das Kit mit den Batterien der Erweiterungsplatine, ein USB-Datenkabel und einen Computer mit Chrome oder Edge und Internet für MakeCode. Die Verwaltung muss die Module „Baum für das micro:bit-Kit“ und „micro:bit-V2-Kit“ installiert haben (siehe [Anleitung zum Kit](../../microbit-kit.md)).

## Gemeinsame Schritte

1. **Projekt erstellen**, Typ **Zahlen (Sensoren)**, und die Klassen mit genau den Namen des Arbeitsblatts. Das Programm benutzt sie.
2. **Das Aufzeichnungsprogramm herunterladen** mit **Mit dem micro:bit-Kit aufzeichnen**: Kreuze nur die Sensoren des Arbeitsblatts an.
3. **Verbinden:** jedes Modul, wie es in `conexiones.html` steht, bei ausgeschalteter Erweiterungsplatine und ohne USB-Kabel. Schalte danach die Batterien ein, importiere die `.mkcd`-Datei in MakeCode, lade sie auf die Platine und schließe den Tab.
4. **Die Sensoren prüfen**, im Diagramm von `lector.html`: Benutzt du einen, muss sich der Wert ändern.
5. **Aufnehmen.** Wähle die Klasse mit **B** und drücke **A**, oder mach es im Leseprogramm: Es werden 10 Zeilen aufgenommen, eine pro Sekunde. Mach mindestens **3 Durchgänge pro Klasse** und ändere jedes Mal etwas.
6. **Importieren.** Speichere die CSV-Datei im Leseprogramm und importiere sie ins Projekt. Doppelte Zeilen werden verworfen.
7. **Die Testzeilen aufnehmen.** Klicke auf **Platine löschen** und nimm **1 weiteren Durchgang pro Klasse** auf, am besten mit einer anderen Person. Speichere diese zweite CSV-Datei, aber **importiere sie nicht**.
8. **Trainieren** mit **Baum für das micro:bit-Kit**, einmal mit einem Baum und einmal mit dem Wald.
9. **Die Treffer messen.** Wähle unter **3. Testen** ein Modell, kreuze **Mit einem anderen Modell vergleichen** an und lade die zweite CSV-Datei hoch. Es erscheint eine Tabelle mit den Treffern jeder Klasse.
10. **Nachsehen, wie es entscheidet**, im Steckbrief des Modells: Nach welchem Messwert fragt es zuerst?
11. **Auf die Platine bringen.** Lade unter **4. Downloads** **micro:bit-Schulkit (V2, MakeCode)** herunter und importiere die `.mkcd`-Datei. Auf dem Blatt `conexiones.html` steht, wohin jeder Ausgang kommt. Drücke auf der Platine **A**, um sie zu testen.
12. **Das Programm einsetzen.** Klicke in MakeCode auf **JavaScript**, lösche alles in `main.ts`, füge das Programm des Arbeitsblatts ein und kehre zu **Blöcke** zurück. Klicke auf **Herunterladen**, um es auf die Platine zu laden.

Markiert MakeCode einen Namen wie `ClaseML.Ruhig` rot, heißt die Klasse des Projekts anders. Schreib `ClaseML.` und wähle den richtigen Namen aus der Liste. Umlautpunkte und Leerzeichen verschwinden: „Braucht Wasser“ ist `ClaseML.BrauchtWasser`.

**Irrt sich das Modell,** sieh nach, welche Klassen es verwechselt, und nimm davon mehr Zeilen auf. Trainiere danach, lade herunter und füge das Programm wieder ein.

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Daten | 25 oder mehr verschiedene Zeilen pro Klasse, mit abwechslungsreichen Situationen | Wenige oder fast gleiche Zeilen |
| Test | Misst mit Zeilen, die das Modell nicht kennt, und erklärt die Fehler | Sieht nur den Prozentwert im Steckbrief an |
| Programm | Läuft auf der Platine und hat eine eigene Änderung | Nutzt das Programm unverändert |
| Reflexion | Vergleicht das Modell mit einer Regel „falls ... dann“ und sagt, wann was besser ist | Sagt, dass es sich irrt, ohne zu erklären, warum |
