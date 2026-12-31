# Arduino-Kit 3. Läuft die Maschine rund?

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-arduino/3-maquina.md).

**Stufe:** Klasse 10 bis Oberstufe · **Dauer:** 3 Stunden zu 50 Minuten · **Gruppen:** zu 3 · **Sensoren:** Beschleunigungssensor und Klang nach Tonhöhe

In Fabriken klebt man Sensoren an Motoren, um Fehler zu erkennen, bevor etwas kaputtgeht. Hier geschieht dasselbe mit einem kleinen Motor.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte) und [Klänge erkennen](../../arduino-kit.md#klänge-erkennen).

## Material und Sicherheit

Ein Spielzeugmotor mit 3 bis 5 V und eigenen Batterien, eine Pappscheibe von etwa 6 cm, Knete und ein Brett.

- Befestige den Motor am Brett und klebe den Beschleunigungssensor daneben. Das Klangmodul kommt eine Handbreit entfernt.
- **Halte den Motor an, bevor du die Scheibe berührst**, und nimm nur eine erbsengroße Kugel Knete, gut festgedrückt.
- Tragt Schutzbrillen und stellt euch nicht in die Ebene der Scheibe. Macht das nicht mit einem Ventilator oder einer anderen echten Maschine.
- Der Motor hat eigene Batterien: Schließe ihn nicht an die Platine an.

## Klassen und Aufnahme

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Aus** | Motor aus. Ein Durchgang in Stille, einer mit sprechenden Personen und einer mit leichtem Klopfen auf den Tisch |
| **Normal** | Scheibe ohne Knete. Nimm die Scheibe zwischen den Durchgängen ab und setze sie wieder auf |
| **Unwucht** | Knete am Rand. Ein Durchgang mit weniger, einer mit mehr und einer auf halbem Radius |

Leere Batterien ändern die Drehzahl. Wechsle die Klassen ab, statt zuerst alles Normale aufzunehmen: Sonst lernt das Modell vielleicht, wie leer die Batterien sind.

## Programm

```cpp
int folge = 0;                 // Sekunden in Folge mit Fehler

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  folge = clase == CLASE_UNWUCHT ? folge + 1 : 0;
  led(folge >= 3);
}
```

Die LED wartet drei Sekunden in Folge. So löst ein Schlag auf den Tisch keinen Alarm aus.

## Überprüfung

Eine Person bereitet den Motor vor, ohne dass die Gruppe es sieht, und deckt ihn mit einer Schachtel ab. Die Gruppe sagt nur anhand der Platine, wie er läuft. Wiederholt es 12-mal und notiert die Treffer.

Zählt die beiden Fehler getrennt: melden, obwohl alles gut ist, und schweigen, obwohl etwas nicht stimmt.

## Modell oder Regel?

Sucht im Diagramm eine Grenze für `eje_total_var`, die „Normal“ von „Unwucht“ trennt. Trifft sie so oft wie das Modell? Gilt sie noch, wenn das Brett bewegt wird?

## Zum Nachdenken

- Welcher der beiden Fehler ist bei einem Aufzug schlimmer? Und bei einem Drucker?
- Das Modell kennt nur einen Defekt. Was sagt es bei einer kaputten Scheibe?

## Zum Weitermachen

- Ändere die drei Sekunden auf eine und auf zehn. Was gewinnt und was verliert man?
- Trainiere ein Modell nur mit der Bewegung und ein anderes nur mit dem Klang. Welches verträgt den Lärm der Klasse besser?
