# Aktivität 4. Was mache ich gerade? Ein Bewegungsmelder

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../../actividades/04-movimientos-sensores.md).

**Stufe:** Klasse 9-10, Oberstufe und Berufsschule · **Dauer:** 3 Stunden zu je 50 Minuten · **Sozialform:** Gruppen zu 3 · **Projekttyp:** Zahlen (Sensoren)

Jede Gruppe misst mit einem Beschleunigungssensor, wie sich eine Person bewegt (stehen, gehen, rennen oder springen), trainiert einen Entscheidungsbaum, der das erkennt, und bringt ihn auf die Platine, die live sagt, welche Bewegung sie sieht. Anders als bei Bildern oder Klängen sind die Daten hier **Zahlen, bei denen die Klasse selbst entscheidet, was gemessen wird**: Was man aus jeder Sekunde zusammenfasst, ist Teil der Aufgabe.

## Ziele

- Verstehen, dass ein Modell aus Messwerten lernt und dass die Wahl der Messgrößen (die *Spalten*) so wichtig ist wie der Algorithmus.
- Einen Entscheidungsbaum lesen: welche Frage er bei jedem Schritt stellt und warum.
- Die Wichtigkeit jeder Spalte mit dem physikalischen Vorgang verbinden.
- Ein Modell auf einen Mikrocontroller bringen und mit echten Daten testen.

## Vorbereitung

- Ein Projekt vom Typ **Zahlen (Sensoren)** pro Gruppe.
- Pro Gruppe: eine **ESP32**-Platine (oder Raspberry Pi Pico) mit **MicroPython**, ein Beschleunigungssensor **MPU6050**, Kabel, ein USB-Kabel und ein USB-Akku oder ein langes Kabel. Ein Computer mit [Thonny](https://thonny.org).
- Das Messprogramm [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Es schreibt jede Sekunde eine Zeile mit 5 Zahlen: den Mittelwert jeder Achse (`media_x`, `media_y`, `media_z`), wie stark die Beschleunigung schwankt (`variacion`) und ihren höchsten Wert (`pico`).
- **Ohne Platinen:** Der Datensatz [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) hat 40 Zeilen pro Klasse mit denselben Spalten. Die Daten sind **simuliert**: Sie reichen für die Stunden 1 und 2, aber nicht für Schlüsse über echte Bewegungen. Man importiert sie, indem man die vier `.csv`-Dateien in den Editor zieht, eine in jede Klasse.

Anschlüsse des MPU6050: VCC an 3V3, GND an GND, SDA an Pin 21 und SCL an Pin 22 des ESP32 (beim Pico SDA an GP0 und SCL an GP1, dazu die Zeile `I2C_BUS` in `medir.py` ändern).

Anleitung für das Projekt (zum Kopieren und Einfügen):

```markdown
## Aufgabe: Was mache ich gerade?

Lege vier Klassen an: **ruhig**, **gehen**, **rennen** und **springen**.

1. Befestige die Platine an der Taille, immer gleich (dieselbe Lage und Ausrichtung).
2. Miss mit `medir.py` in Thonny **mindestens 30 Sekunden jeder Bewegung**. Jede Sekunde ist eine Zeile.
3. Füge die Zeilen in ihre Klasse ein. Die erste Zeile der Konsole enthält die Spaltennamen: Trage sie über *Namen der Spalten ändern* ein.
4. Trainiere mit *Entscheidungsbaum* und sieh dir den Baum im Steckbrief des Modells an. Notiere, welche Frage zuerst kommt.
5. Lade es für **MicroPython** herunter und lass die Platine live sagen, was du gerade machst.
```

## Stunde 1: messen

1. **(10 min) Einstieg.** Frage: Woher weiß eine Sportuhr, dass du rennst? Zeichne an die Tafel, was ein Beschleunigungssensor im Stehen messen würde (die Schwerkraft, 9,8 m/s², nach unten) und beim Springen (starke Ausschläge). Stelle die fünf Spalten vor: Gespeichert wird nicht jeder Messwert, sondern eine **Zusammenfassung jeder Sekunde**.
2. **(10 min) Aufbau.** Jede Gruppe schließt den MPU6050 an, öffnet `medir.py` in Thonny und führt es mit ruhig liegender Platine aus. `media_z` sollte nahe 9,8 liegen (oder -9,8, je nach Lage des Sensors) und `variacion` klein sein.
3. **(20 min) Messen.** Eine Person trägt die Platine an der Taille, eine bedient Thonny, die dritte notiert, was wann gemessen wird. Für jede Bewegung: starten, 30-40 Sekunden bewegen, anhalten, Zeilen kopieren und in ihre Klasse einfügen. Verwerft die ersten und letzten Zeilen, in denen noch keine Bewegung war.
4. **(10 min) Erster Blick.** Vergleicht im Editor die Zeilen von *ruhig* und *springen*. Welche Spalte ändert sich am meisten? Schreibt eine Vorhersage auf: „Das Modell nutzt vor allem die Spalte …“.

## Stunde 2: trainieren und verstehen

1. **(10 min) Trainieren.** Unter **2. Modell erzeugen** mit *Entscheidungsbaum*. Das dauert eine Sekunde. Öffnet den Steckbrief.
2. **(15 min) Den Baum lesen.** Der Steckbrief zeichnet den Baum: Jeder Kasten ist eine Frage wie „variacion ≤ 1,2?“. Geht ihn mit einer Zeile aus jeder Klasse durch. Fragen:
   - Welche Frage kommt zuerst? Stimmt sie mit eurer Vorhersage überein?
   - Was sagt die **Wichtigkeit jeder Spalte**? Hat eine 0 %? Warum hilft sie nicht?
3. **(10 min) Algorithmen vergleichen.** Trainiert auch *Random Forest* und *Nächste Nachbarn*. Vergleicht Treffer und Konfusionsmatrix. Welche zwei Bewegungen werden am häufigsten verwechselt? Ist das physikalisch nachvollziehbar?
4. **(15 min) Testen.** Schreibt unter **3. Testen** erfundene Zeilen: Was braucht es, damit das Modell *rennen* sagt? Testet auch mit der Platine neu gemessene Zeilen (bei mehreren wird jede getestet).

## Stunde 3: der Melder auf der Platine

1. **(15 min) Herunterladen.** Ladet unter **4. Downloads → MicroPython** die .zip-Datei herunter und folgt der **Anleitung**: das Modul des Modells und `main.py` mit Thonny auf die Platine kopieren. Kopiert auch `medir.py`.
2. **(10 min) Sensoren live.** Ersetzt in `main.py` die Zeile `leer_sensores = None` durch:

   ```python
   from medir import leer_sensores
   ```

   So nutzt `main.py` dieselbe Funktion, mit der die Daten gemessen wurden: Die Zeilen werden beim Lernen und beim Erkennen gleich berechnet. Startet `main.py`: Jede Sekunde erscheinen die Bewegung und ihre Konfidenz.
3. **(15 min) Auf die Probe stellen.** Mit der Platine an der Taille (und dem USB-Akku, falls vorhanden) testet jede Gruppe die vier Bewegungen und andere, die sie nicht gemessen hat: Treppen steigen, sich setzen, tanzen. Was sagt das Modell? Mit welcher Konfidenz?
4. **(10 min) Besprechung.**
   - Wenn ihr die Platine umdreht oder in die Tasche steckt, trifft das Modell dann noch? Warum?
   - Funktioniert das Modell einer Gruppe bei einer Person aus einer anderen Gruppe?
   - Welche Spalte würdet ihr hinzufügen, um *Treppen steigen* von *gehen* zu unterscheiden?
   - Eine Sportuhr macht genau das. Welche Daten über dich speichert sie?

## Zum Weitermachen

- Eine neue Klasse (*Treppe*, *Rad*) hinzufügen und messen.
- Die Zusammenfassung ändern: 2 Sekunden statt 1 messen (`MEDIDAS = 100`) oder eine Spalte ergänzen (zum Beispiel den kleinsten Wert). Dann muss man alles neu messen, weil sich die Spalten ändern.
- Je nach erkannter Bewegung eine LED einschalten oder einen Servo bewegen.
- Mit Arduino statt MicroPython: Das Ziel **ESP32-S3** mit der Eingabe „Die Sensoren der Platine“ erzeugt `sensores.h` mit einer Funktion `leerSensores()`, die man mit derselben Berechnung ergänzt.

## Bewertung

| Kriterium | Erreicht | Auf dem Weg |
| --- | --- | --- |
| Daten | 4 Klassen mit 30 oder mehr Zeilen, immer gleich gemessen | Wenige Zeilen oder Platine in verschiedenen Lagen |
| Verständnis | Erklärt die Fragen des Baums und die Wichtigkeit der Spalten | Liest die Trefferquote ab, ohne sie zu deuten |
| Vergleich | Vergleicht Algorithmen mit der Konfusionsmatrix | Probiert nur einen Algorithmus |
| Platine | Der Melder funktioniert live auf der Platine | Testet nur im Web |
| Reflexion | Verknüpft die Fehler mit der Physik und der Art der Messung | Erklärt die Fehler nicht |
