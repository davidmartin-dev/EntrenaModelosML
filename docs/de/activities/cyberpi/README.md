# Aktivitäten mit CyberPi (experimentell)

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/cyberpi/README.md).

Vier Aktivitäten für den CyberPi von Makeblock. Die Platine sammelt die Daten, die Plattform trainiert das Modell, und die Platine nutzt es allein, ohne Computer und ohne Internet. Jedes Arbeitsblatt enthält das Programm mit Blöcken und in Python: Such dir eins aus.

| Aktivität | Material | Klassen | Stufe | Stunden |
| --- | --- | --- | --- | --- |
| [1. Trainingsuhr](1-exercise-timer.md) | Nur die Platine | Bewegung, Pause | Klasse 7-8 | 2 |
| [2. Die bewachte Kiste](2-guarded-box.md) | Abstand und Licht | Geschlossen, Offen, Hand drin | Klasse 7-9 | 2 |
| [3. Pflanze wässern?](3-watering.md) | Bodenfeuchte und Licht | Wässern, Warten, Nicht wässern | Klasse 8-10 | 2-3 |
| [4. Befehle mit einem farbigen Gegenstand](4-colour-commands.md) | Smart Camera | Links, Rechts, Nah, Nichts | Klasse 9 bis Oberstufe | 3 |

Beginne mit 1, sie braucht kein Modul. 4 ist **nicht mit einer echten Smart Camera getestet**: Probiere sie selbst aus, bevor du sie im Unterricht einsetzt.

**Hast du andere Sensoren?** Tausche die des Arbeitsblatts aus. Aufzeichnungsprogramm und Modell passen sich deiner Auswahl an. Nimm einen, der sich zwischen den Klassen deutlich ändert.

**Du brauchst:** pro Gruppe einen CyberPi mit USB-Kabel, die Module des Arbeitsblatts und einen Computer mit Chrome oder Edge und Internet für mBlock. Für den Betrieb ohne Kabel einen Akku. Die Verwaltung muss das Modul „CyberPi (mBlock)“ installiert haben (siehe [Anleitung zu CyberPi](../../cyberpi.md)).

**Zum Programmieren mit Blöcken** installieren die Lehrkräfte vorher die Erweiterung mit einem Makeblock-Konto (siehe [Mit Blöcken](../../cyberpi.md#mit-blöcken)). Solange sie nicht veröffentlicht ist, läuft sie nur mit dem Konto, das sie installiert hat. Mit Python braucht man kein Konto, um das Projekt zu öffnen.

## Gemeinsame Schritte

1. **Projekt erstellen**, Typ **Zahlen (Sensoren)**, und die Klassen mit genau den Namen des Arbeitsblatts. Das Programm benutzt sie.
2. **Das Aufzeichnungsprogramm herunterladen** mit **Mit CyberPi aufzeichnen**: Kreuze nur die Sensoren des Arbeitsblatts an. Lade auch `lector.html` herunter.
3. **Das Aufzeichnungsprogramm hochladen**, auf ide.mblock.cc im Modus **Hochladen**. Trenne die Platine in mBlock, ohne das Kabel abzuziehen, und verbinde sie in `lector.html`.
4. **Die Sensoren prüfen**, auf dem Bildschirm. Ein nicht angeschlossener Sensor zeigt 0: Berühre oder verdecke ihn und sieh, ob sich der Wert ändert.
5. **Aufnehmen.** Wähle die Klasse mit dem Joystick und drücke **B**: Es werden 10 Zeilen aufgenommen, eine pro Sekunde. Mach mindestens **3 Durchgänge pro Klasse** und ändere jedes Mal etwas. Doppelte Zeilen werden beim Importieren verworfen.
6. **Importieren.** Speichere die CSV-Datei im Leseprogramm und importiere sie ins Projekt.
7. **Die Testzeilen aufnehmen.** Zieh das Kabel ab und stecke es wieder an, damit die Platine bei null beginnt, lade die Seite des Leseprogramms neu, verbinde und nimm **1 weiteren Durchgang pro Klasse** auf, am besten mit einer anderen Person. Speichere diese zweite CSV-Datei, aber **importiere sie nicht**.
8. **Trainieren** mit **Entscheidungsbaum** und mit **Random Forest**.
9. **Die Treffer messen.** Wähle unter **3. Testen** ein Modell, kreuze **Mit einem anderen Modell vergleichen** an und lade die zweite CSV-Datei hoch. Es erscheint eine Tabelle mit den Treffern jeder Klasse.
10. **Auf die Platine bringen.** Suche unter **4. Downloads** nach **CyberPi (mBlock)** und wähle **Python** oder **Blöcke**.
    - **Python:** Öffne die Datei `.mblock` und ersetze `al_empezar` und `en_cada_medida` durch die des Arbeitsblatts. Lass den Rest, wie er ist.
    - **Blöcke:** Öffne mBlock mit der Erweiterung, baue das Programm des Arbeitsblatts und füge den Text aus `modell.txt` in **Modell verwenden** ein.

Zeigt die Platine die Klasse richtig an, aber dein Programm tut nichts, prüfe, wie du den Namen geschrieben hast. In Python steht er ohne Umlautpunkte, so wie auf dem Bildschirm.

**Irrt sich das Modell,** sieh nach, welche Klassen es verwechselt, und nimm davon mehr Zeilen auf. Trainiere danach und bring das Modell wieder auf die Platine.

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Daten | 25 oder mehr verschiedene Zeilen pro Klasse, mit abwechslungsreichen Situationen | Wenige oder fast gleiche Zeilen |
| Test | Misst mit Zeilen, die das Modell nicht kennt, und erklärt die Fehler | Sieht nur den Prozentwert im Steckbrief an |
| Programm | Läuft auf der Platine und hat eine eigene Änderung | Nutzt das Programm unverändert |
| Reflexion | Erklärt, was das Modell nicht erkennen kann und warum | Sagt, dass es sich irrt, ohne zu erklären, warum |
