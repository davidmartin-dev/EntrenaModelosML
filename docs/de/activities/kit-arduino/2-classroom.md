# Arduino-Kit 2. Wie geht es im Klassenzimmer zu?

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../../actividades/kit-arduino/2-aula.md).

**Stufe:** Klasse 8-10 · **Dauer:** 2 oder 3 Stunden zu 50 Minuten, dazu Aufnahmen zu verschiedenen Tageszeiten · **Gruppen:** zu 3 oder 4 · **Sensoren:** Licht und Klang nach Tonhöhe

Die Platine erkennt, was im Klassenzimmer geschieht, und schaltet die LED ein, wenn der Lärm zu lange dauert. Erweitert Lernsituation 2 des Kits, *Medidor de luz del aula*, die das Licht mit Schwellenwerten einteilt.

Lies vorher die [gemeinsamen Schritte](README.md#gemeinsame-schritte) und [Klänge erkennen](../../arduino-kit.md#klänge-erkennen).

## Bevor es losgeht

Die Platine nimmt den Ton nicht auf: Sie speichert nur, wie viel tief und wie viel hoch klingt und wie laut. Sagt trotzdem allen im Raum, dass gemessen wird und wozu.

## Klassen und Aufnahme

Lass die Platine immer am selben Platz, weit weg von der Person, die am meisten spricht, und nicht in der Sonne.

| Klasse | So wird sie aufgenommen |
| --- | --- |
| **Leer** | Niemand da. Ein Durchgang mit Licht, einer ohne und einer bei heruntergelassenem Rollladen |
| **Still** | Die Klasse liest oder schreibt eine Arbeit |
| **In Gruppen** | Gruppenarbeit mit normaler Unterhaltung |
| **Schulpause** | Hereinkommen, Hinausgehen oder Stundenwechsel, mit Stühlen und lauten Stimmen |

Nimm jede Klasse an zwei Tagen oder zu zwei verschiedenen Uhrzeiten auf. Wird „Schulpause“ immer morgens und „Leer“ immer nachmittags aufgenommen, lernt das Modell vielleicht das Sonnenlicht und nicht den Lärm.

## Programm

```cpp
int folge = 0;                 // Sekunden mit Lärm ohne Pause

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  folge = clase == CLASE_SCHULPAUSE ? folge + 1 : 0;
  led(folge >= 10);
}
```

## Überprüfung

Lasst die Platine 20 Minuten laufen. Jede Minute notiert eine Person, was im Raum geschieht, und eine andere, was die Platine sagt. Wie oft stimmen sie überein?

## Modell oder Regel?

Probiert diese Regel: „Steigt `bandas_fuerza` über eine Zahl, ist es laut.“ Sucht im Diagramm des Leseprogramms die beste Zahl. Unterscheidet sie die vier Fälle? Und „Leer“ von „Still“?

## Zum Nachdenken

- Im Steckbrief des Modells steht vielleicht der Hinweis, dass es vom Ort abhängt. Würde es in einem anderen Raum klappen?
- Ist es gerecht, mit dieser Platine einen Eintrag ins Klassenbuch zu begründen? Wer entscheidet, was zu laut ist?

## Zum Weitermachen

- Trainiere ein weiteres Projekt nur mit dem Klang und vergleiche die Treffer.
- Ergänze Temperatur und Luftfeuchte. Dieses Modul wurde noch nicht auf einer echten Platine getestet und ändert sich langsam.
