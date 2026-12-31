# CyberPi 3. Pflanze wässern?

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/cyberpi/3-riego.md).

**Stufe:** Klasse 8-10 · **Dauer:** 2 oder 3 Stunden zu 50 Minuten · **Gruppen:** zu 2 oder 3 · **Sensoren:** Bodenfeuchte und Licht

Die Platine prüft Erde und Licht und rät, ob man wässern soll. Ist die Erde trocken, aber die Sonne stark, wartet man besser, bis sie tiefer steht, weil sonst ein Teil des Wassers verdunstet.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte).

## Klassen und Aufnahme

Bereite zwei Töpfe vor, einen mit trockener und einen mit frisch gewässerter Erde, dazu eine Lampe als Sonne. Stecke nur die Zinken des Sensors in die Erde: Die Elektronik darf nicht nass werden.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Wässern** | Trockene Erde und wenig Licht. Ein Durchgang an jeder Stelle des Topfes |
| **Warten** | Trockene Erde und die Lampe nah am Lichtsensor, in verschiedenen Abständen |
| **Nicht wässern** | Feuchte Erde, einige Durchgänge mit Lampe und andere ohne |

Zieh den Sensor zwischen den Durchgängen heraus und stecke ihn wieder hinein. Für Zwischenwerte gib etwas Wasser in den trockenen Topf und nimm einen weiteren Durchgang auf: Die Gruppe entscheidet, ob noch gewässert werden muss.

## Programm mit Blöcken

```text
wenn CyberPi startet
Modell verwenden [Text aus modell.txt]
Mindestsicherheit [70] %
wiederhole fortlaufend
    messen und entscheiden (1 Sekunde)
    Antwort auf dem Bildschirm zeigen
    falls <ist die Klasse [Wässern]?> dann
        schalte die Lichter auf Blau
    sonst
        schalte die Lichter aus
```

## Programm in Python

Ändere auch `SEGURIDAD = 60` in `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Wassern":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Warten":
        cyberpi.led.on(120, 90, 0)
    elif clase == "Nicht wassern":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Boden: %d" % valores["suelo"])
```

## Überprüfung

Teste mit einem Topf, den du beim Aufnehmen nicht benutzt hast. Bevor ihr auf die Platine seht, sagt jede Person der Gruppe, ob sie wässern würde. Seid ihr euch einig? Und mit der Platine?

## Zum Nachdenken

- Zeichne den Baum des Modells. Fragt er zuerst nach der Erde oder nach dem Licht? Warum?
- Das Modell hat eure Maßstäbe gelernt. Was wäre, wenn jemand aufgenommen hätte, der sich mit Pflanzen nicht auskennt?
- Ein Kaktus und ein Farn brauchen nicht dasselbe. Taugt dasselbe Modell?

## Zum Weitermachen

- Ergänze den Sensor für Temperatur und Luftfeuchte (Humiture) und nimm an verschiedenen Tagen auf.
- Lass die Platine mit einem Akku laufen und notiere eine Woche lang, was sie rät.
