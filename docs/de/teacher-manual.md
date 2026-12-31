# Handbuch für Lehrkräfte

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../manual-docente.md).

Mit EntrenaModelosML bringen deine Schülerinnen und Schüler einem Computer bei, Texte, Bilder, Klänge oder Zahlen von Sensoren zu erkennen. Das geschieht in vier Schritten:

1. Beispiele für jede **Klasse** sammeln: „Katze“ und „Hund“, „Begrüßung“ und „Abschied“, „ja“ und „nein“ …
2. Damit ein Modell **trainieren**.
3. Es mit neuen Beispielen **testen**.
4. Es **mitnehmen**: zu TurboWarp, App Inventor, auf eine ESP32- oder Arduino-Platine, nach Python oder auf eine Webseite.

Alles geschieht auf dem Server der Schule: Die Fotos und Stimmen der Schülerinnen und Schüler verlassen ihn nicht.

Dieses Handbuch erklärt, was Lehrkräfte tun können. Einen Überblick über alles gibt der [Bildführer](visual-guide.md) mit Bildern aller Seiten. Für die Klasse gibt es eine [Kurzanleitung](student-guide.md) zum Austeilen, und unter [Aktivitäten](activities/README.md) findest du zweiundzwanzig fertige Unterrichtsaktivitäten.

## Inhalt

1. [Anmelden](#1-anmelden)
2. [Gruppen und Projekte](#2-gruppen-und-projekte)
3. [Was die Schülerinnen und Schüler tun](#3-was-die-schülerinnen-und-schüler-tun)
4. [Die Arbeit der Klasse verfolgen](#4-die-arbeit-der-klasse-verfolgen)
5. [Tipps für den Unterricht](#5-tipps-für-den-unterricht)
6. [Häufige Fragen](#6-häufige-fragen)

---

## 1. Anmelden

Öffne im Browser die Adresse, die du von der Verwaltung der Plattform bekommst, zum Beispiel `https://aula-ml.local`. Auf der Startseite gehen die Schülerinnen und Schüler in ihr Projekt. Du klickst unten auf **Zugang für Lehrkräfte** und meldest dich mit Benutzername und Passwort an: Das Konto legt die Verwaltung an.

![Startseite](../img/guia/de/01-portada.webp)

![Zugang für Lehrkräfte](../img/guia/de/70-acceso-docentes.webp)

- Ändere beim ersten Mal das Passwort mit **Mein Passwort ändern**.
- Nach 5 Fehlversuchen in 10 Minuten wird das Konto eine Weile gesperrt.
- Sprache (Spanisch, Katalanisch, Baskisch, Galicisch, Englisch, Deutsch, Französisch, Italienisch oder Portugiesisch), Design (hell, dunkel oder wie das System) und Farben (einfarbig oder farbig) stellst du unten rechts ein. Was du dort wählst, wird nur in diesem Browser gespeichert.
- Unter **Mein Profil** wählst du Sprache und Stil, die für deine Sitzungen und für die Schülerinnen und Schüler deiner Gruppen voreingestellt sind (wählt jemand in der Fußzeile etwas anderes, gilt das).
- In der Fußzeile stehen auch „Über EntrenaModelosML“ und die „Nutzungsbedingungen und Datenschutz“, die man am besten mit der Klasse liest.

![Stil „Farbig“: Jeder Schritt des Projekts hat seine Farbe](../img/guia/de/06-estilo-color.webp)

## 2. Gruppen und Projekte

### Gruppen

Eine Gruppe ist eine Schulklasse: „8b“, „Robotik 10“ … Lege sie an, indem du ihren Namen unter **Gruppen** einträgst und auf **+** klickst. Wählst du eine Gruppe, siehst du ihre Projekte und ihren **Code**.

![Gruppen und Projekte](../img/guia/de/71-mis-grupos.webp)

- **Mit dem Gruppencode** (zum Beispiel `WNGBBKQL`) legen die Schülerinnen und Schüler auf der Startseite eigene Projekte an (*Ein neues Projekt erstellen*). Wird er außerhalb der Klasse bekannt, erzeuge mit der Pfeil-Schaltfläche einen neuen: Der alte gilt dann nicht mehr.
- **Die Gruppe schließen**: Mit der Schaltfläche daneben legt der Code keine Projekte mehr an, etwa wenn alle da sind. Die vorhandenen Projekte funktionieren weiter und die Gruppe lässt sich wieder öffnen.
- Wenn du alle Projekte lieber selbst anlegst, gib den Code nicht weiter. Die Verwaltung kann dieses Formular sogar von der Startseite entfernen.

### Projekte

Jedes Projekt hat einen **Namen**, einen **Typ** (Texte, Bilder, Klänge oder Zahlen) und ein **Passwort** mit mindestens 8 Zeichen. Die Schülerinnen und Schüler kommen mit Name und Passwort hinein, ohne eigenes Konto und ohne E-Mail.

- **Ein Projekt pro Person**, wenn jede und jeder ein eigenes macht.
- **Ein Projekt pro Team**, wenn in Gruppen gearbeitet wird: Alle nutzen gleichzeitig dasselbe Passwort und sehen die Änderungen der anderen.

Um ein Projekt anzulegen, fülle **Neues Projekt** aus und klicke auf die Schaltfläche zum Erstellen. Die **Anleitung** ist freiwillig. Sie wird in Markdown geschrieben (Überschriften mit `##`, Listen mit `1.` oder `-`, **fett** mit `**`), und der Reiter **Vorschau** zeigt das Ergebnis. Die Klasse sieht sie beim Betreten in einem Fenster und später über die Schaltfläche **Anleitung**.

![Neues Projekt mit Anleitung](../img/guia/de/72-nuevo-proyecto.webp)

Der Name jedes Projekts ist ein Link: Ein Klick öffnet es, und du siehst dasselbe wie die Klasse. Das sind die Symbole in jeder Zeile. Bleibt die Maus über einem Symbol stehen, erscheint sein Name:

| Symbol | Was es tut |
| --- | --- |
| Dokument | Die Anleitung ansehen oder schreiben |
| Stift | Den Namen ändern |
| Schlüssel | Das Passwort ändern. Beendet offene Sitzungen: nützlich, wenn es Außenstehende kennen |
| Diskette | Das Speicherkontingent dieses Projekts ändern (sonst gilt das allgemeine der Schule) |
| Ordner mit Pfeil | Das Projekt in eine andere Gruppe verschieben (erscheint, wenn die Schule mehr als eine hat). Daten, Modelle und Passwort bleiben erhalten |
| Kiste | Archivieren: Das Projekt ist nur noch lesbar und niemand kommt hinein. Es lässt sich wiederherstellen |
| Papierkorb | Endgültig löschen (nur bei archivierten Projekten) |

Die Liste hat eine Suche, und man kann wählen, wie viele Projekte pro Seite erscheinen.

**Ein Projekt aus einer .zip importieren** (unten in der Gruppe) erstellt ein Projekt mit den Beispielen einer .zip-Datei: Jeder Ordner darin ist eine Klasse. So verteilt man einen vorbereiteten Datensatz oder holt ein Projekt aus einem früheren Schuljahr zurück. Klasse und Lehrkraft können ein Projekt auf seiner Datenseite als .zip-Datei **exportieren**.

![Ein Projekt aus einer .zip-Datei importieren](../img/guia/de/73-importar-proyecto.webp)

## 3. Was die Schülerinnen und Schüler tun

Öffnest du ein Projekt, siehst du dasselbe wie deine Klasse. Die vier Schritte stehen oben.

### Schritt 1: Daten

![Klassen und Bildbeispiele](../img/guia/de/11-datos-imagen.webp)

- **Klassen:** Man legt sie links an, benennt sie mit dem Stift um und ordnet sie mit den Pfeilen. Es braucht mindestens zwei mit je zwei oder mehr Beispielen.
- **Bildbeispiele:** Dateien hochladen, auf die Seite ziehen oder mit der **Kamera** fotografieren. Mit **Serie** entstehen 4 Fotos pro Sekunde, solange man gedrückt hält.

  ![Kamera](../img/guia/de/13-camara.webp)

- **Klangbeispiele:** Dateien oder das **Mikrofon**. Jede aufgenommene Sekunde ist ein Beispiel. Mit **Wörter aufnehmen**, oder wenn man vor dem Hochladen **Jedes Wort der Aufnahme als Beispiel speichern** ankreuzt, ist jedes Beispiel ein ganzes Wort: Dazwischen muss eine Sekunde Stille liegen. Sinnvoll ist eine Klasse „Hintergrund“ mit Stille und Klassenlärm.

  ![Klassen und Klangbeispiele](../img/guia/de/14-datos-sonido.webp)

- **Textbeispiele:** Sätze schreiben oder einfügen, einer pro Zeile, oder `.txt`-Dateien hochladen.

  ![Klassen und Textbeispiele](../img/guia/de/16-datos-texto.webp)

- **Zahlenbeispiele** (Projekte vom Typ *Zahlen (Sensoren)*): Jedes Beispiel ist eine Zeile mit Messwerten, etwa eines Beschleunigungssensors. Man schreibt oder fügt sie zeilenweise ein (getrennt durch Kommas, Semikolons oder Leerzeichen; bei Semikolons ist das Komma das Dezimalzeichen) oder lädt `.csv`-Dateien hoch. Die erste Zeile legt fest, wie viele Zahlen jede Zeile hat; hat die `.csv`-Datei eine Kopfzeile, liefert sie die Spaltennamen. Die Namen ändert man mit dem Stift neben **Spalten**.

  ![Klassen und Zahlenzeilen](../img/guia/de/17-datos-numeros.webp)

  Hat die `.csv`-Datei eine Spalte `clase`, ordnet **Importieren** jede Zeile ihrer Klasse zu. Mit micro:bit-V2-Platinen bereitet die Schaltfläche **Mit micro:bit aufzeichnen** (experimentell) das Programm vor, das misst und diese Datei erzeugt: siehe [Daten mit micro:bit V2 aufzeichnen](microbit.md). **Mit CyberPi aufzeichnen** (experimentell) macht dasselbe mit der Platine von Makeblock und ihren Modulen: siehe [Daten mit CyberPi aufzeichnen](cyberpi.md). **Mit dem Arduino-Kit aufzeichnen** (experimentell) ist für den Arduino UNO R4 WiFi mit den Modulen des Schulkits: siehe [Arduino-Kit](arduino-kit.md). **Mit dem micro:bit-Kit aufzeichnen** (experimentell) mischt die Module seines Kits mit den Sensoren der Platine: siehe [micro:bit-Kit](microbit-kit.md).

- **Verschieben und löschen:** Man markiert Beispiele und verschiebt sie in eine andere Klasse oder in den **Papierkorb**. Von dort lassen sie sich zurückholen oder endgültig löschen.

  ![Papierkorb des Projekts](../img/guia/de/19-papelera.webp)

- **Doppelte:** Die Plattform verwirft wiederholte Beispiele.
- **Datenschutz:** Fotos werden ohne Orts- und Kameradaten gespeichert.
- Oben sieht man den **belegten Speicher** des Projekts und sein Kontingent.

### Schritt 2: Modell erzeugen

![Modell erzeugen](../img/guia/de/30-generar-modelo.webp)

- Die Schülerinnen und Schüler wählen einen **Algorithmus**. Die Algorithmen *Zum Einstieg* funktionieren gut mit wenigen Beispielen; die *Fortgeschrittenen* sind zum Experimentieren oder für die Platinen. Jeder erklärt unter **Wie lernt es?** und im Fenster **Mehr erfahren …**, wie er lernt.

  ![„Wie lernt es?“, aufgeklappt](../img/guia/de/31-como-aprende.webp)

- **Erweiterte Optionen anzeigen** zeigt weitere Parameter: Epochen, Datenerweiterung, für die Prüfung reservierte Beispiele … **Standardwerte** stellt die Empfehlung wieder her.

  ![Erweiterte Optionen eines Faltungsnetzes](../img/guia/de/33-opciones-avanzadas.webp)

- Vor dem Training sieht man, wie lange es dauert und wann es beginnt, je nach Warteschlange des Servers.
- Während des Trainings sieht man den Fortschritt. Man kann es **anhalten**, **fortsetzen** oder **abbrechen**. Startet der Server neu, läuft das Training danach von selbst weiter.

  ![Training läuft](../img/guia/de/34-entrenando.webp)

- Jedes Training erzeugt ein Modell unter **Modelle des Projekts**. Mit den Symbolen in jeder Zeile öffnet man den Steckbrief, testet das Modell, lädt es herunter, benennt es um oder löscht es.

  ![Modelle des Projekts](../img/guia/de/36-modelos.webp)

- Der **Steckbrief** sagt, wie gut es trifft, gemessen mit Beispielen, die das Modell beim Lernen nicht gesehen hat. Er zeigt auch die Treffer pro Klasse und die **Konfusionsmatrix**, also welche Klassen verwechselt werden. Ein guter Ausgangspunkt, um in der Klasse über die Gründe für Fehler zu sprechen.

  ![Steckbrief des Modells](../img/guia/de/40-ficha-modelo.webp)

- In Zahlenprojekten zeichnet der Steckbrief beim **Entscheidungsbaum** den Baum: die Fragen, die er jeder Zeile stellt, bis er bei einer Klasse ankommt. Bäume und Wälder zeigen auch die **Wichtigkeit jeder Spalte**, also wie stark das Modell sie genutzt hat. So sieht man am direktesten, wie ein Modell entscheidet (siehe [Aktivität 4](activities/04-movement-sensors.md)).

  ![Entscheidungsbaum im Steckbrief](../img/guia/de/41-ficha-arbol.webp)

#### Wie das Modell entscheidet

Der Steckbrief zeichnet das Innere des Modells. Bei Zahlenmodellen erscheint die Zeichnung von selbst; bei den anderen klickst du auf **Modell zeichnen**.

| Zeichnung | Modelle | Worauf achten |
| --- | --- | --- |
| **Baum** | Entscheidungsbaum | Welche Frage zuerst kommt und wo sich die Klassen mischen |
| **Wald** | Random Forest | Bei welchen Bäumen es keine Einigkeit gibt. Klicke auf einen, um ihn groß zu sehen |
| **Neuronales Netz** | Kleines Netz | Welche Messwerte am meisten wiegen. Die gestrichelte Linie zieht ab |
| **Zonenkarte** | Alle Zahlenmodelle | Welche Zeilen nahe an einer Grenze liegen |
| **Wörter** | Bayes und Regression | Ob es Wörter gibt, die keine Rolle spielen sollten |
| **Mittlerer Klang** | Alle Klangmodelle | Ob man die Klassen mit bloßem Auge unterscheidet |
| **So ist es aufgebaut** | Alle | Was hineingeht, in was es verwandelt wird, wie entschieden wird und was herauskommt. Bei einem Netz: seine Schichten |

- **So ist es aufgebaut** zeigt die Zahlen des Modells (Gewichte, Schichten, gespeicherte Beispiele). Die Bildchen auf den Karten sind erfunden. Lässt sich das Modell nicht lesen, etwa weil sein Algorithmus entfernt wurde, erscheint das theoretische Modell ohne Zahlen.
- **Folge dem Weg einer Zeile** markiert, wo sie entlanggeht, und erklärt jeden Schritt.
- **Mehr Details** ergänzt Prozentwerte, Gewichte und die Rechnung eines Neurons, für die Oberstufe.
- **Zeichnung herunterladen** liefert eine SVG-Datei für einen Bericht oder eine Präsentation. Sie bleibt beim Vergrößern scharf.
- Die Punkte sind Zeilen des Projekts, die beim Training schon da waren. Löschst du sie später, erscheinen sie nicht mehr.

![Neuronales Netz mit der Rechnung eines Neurons](../img/guia/de/43-red-neuronal.webp)

![Zonenkarte eines Baums](../img/guia/de/44-mapa-zonas.webp)

![Aufbau eines Bildmodells](../img/guia/de/48-como-esta-hecho.webp)

Die übrigen Zeichnungen stehen im [Bildführer](visual-guide.md#wie-das-modell-entscheidet).

Unter **Testen** folgt die Schaltfläche **Warum?** bei jedem Ergebnis dem Weg dieser Zeile. Bei Text, Klang oder Fotos zeigt sie, welches Wort, welcher Moment oder welcher Teil entscheidet. So entdeckt man Tricks, etwa ein Modell, das auf den Hintergrund des Fotos schaut. Nichts davon wird auf dem Server gespeichert.

![„Warum?“ bei einem Foto](../img/guia/de/56-porque-imagen.webp)

### Schritt 3: Testen

Hier prüft man das Modell mit neuen Beispielen: Dateien, Kamera (Foto für Foto oder live), Mikrofon (eine Sekunde oder fortlaufend) oder geschriebene Sätze, die sich auch schon beim Tippen testen lassen. Was getestet wird, wird nicht im Projekt gespeichert.

![Tests mit einem Bild](../img/guia/de/51-pruebas-imagen.webp)

![Tests mit Text](../img/guia/de/50-pruebas-texto.webp)

In Zahlenprojekten schreibt man neue Zeilen (bei mehreren wird jede getestet) oder lädt eine `.csv`-Datei hoch. Hat die `.csv`-Datei eine Spalte „clase“, wie die Datei eines micro:bit, werden die Treffer jeder Klasse gezählt und die falsch erkannten Zeilen gezeigt.

![Tests mit Zahlenzeilen](../img/guia/de/57-pruebas-csv.webp)

Mit **Mit einem anderen Modell vergleichen** testet man zwei Modelle mit denselben Eingaben, zum Beispiel zwei Algorithmen oder dasselbe Modell vor und nach dem Hinzufügen von Beispielen.

![Zwei Modelle vergleichen](../img/guia/de/54-comparar-modelos.webp)

Achte auf den Prozentwert, nicht nur auf die Siegerklasse. Liegt das Modell richtig, ist sich aber wenig sicher (zum Beispiel 44 %), frag die Klasse nach dem Warum: Gibt es unter den Beispielen ähnliche Fotos, mit demselben Licht und demselben Ausschnitt?

### Schritt 4: Downloads

Das Modell funktioniert außerhalb der Plattform und ohne Internetverbindung.

![Downloads](../img/guia/de/60-descargas.webp)

| Ziel | Wofür |
| --- | --- |
| TurboWarp | Erweiterung mit Blöcken („erkannte Klasse“, „Sicherheit“ …) und ein Beispielprojekt |
| App Inventor | Erweiterung `.aix` und eine Beispiel-App `.aia` für das Handy |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Arduino-Projekt zum Hochladen auf die Platine (nur Modelle, die hineinpassen; für Bilder zum Beispiel MobileNet 96) |
| MicroPython | Python-Modul für ESP32 oder Raspberry Pi Pico mit MicroPython, das man mit Thonny lädt (Zahlen, und Text mit *Wörter zählen* oder *Wichtige Wörter*) |
| micro:bit V2, CyberPi und Schulkits | Experimentell. Programm für die Platine mit eingebautem Modell. Sie erscheinen, wenn die Verwaltung das jeweilige Modul installiert hat: siehe [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [Arduino-Kit](arduino-kit.md) und [micro:bit-Kit](microbit-kit.md) |
| Python-3-Bibliothek | Für ein Programm auf dem Computer oder einem Raspberry Pi |
| Webseite (HTML) | Eine Seite, die sich per Doppelklick öffnet und das Modell mit Kamera, Mikrofon oder Tastatur testet |

Jedes Ziel hat eine Schaltfläche **Anleitung** mit den nötigen Schritten. Den Downloads liegt eine `LEEME.md` mit einer technischen Zusammenfassung des Modells bei.

![Anleitung für TurboWarp](../img/guia/de/61-descargas-instrucciones.webp)

## 4. Die Arbeit der Klasse verfolgen

**Übersicht** (oben) fasst deine Gruppen zusammen. Sie aktualisiert sich von selbst:

- die Warteschlange der Trainings deiner Projekte, mit Anhalten, Fortsetzen und Abbrechen;
- die Projekte, in denen gerade jemand arbeitet, und die letzten Aktivitäten;
- die Projekte ohne Aktivität seit 14 Tagen und die, die am meisten Platz belegen.

![Übersicht](../img/guia/de/78-panel-docente.webp)

Unter **Meine Gruppen** kannst du jedes Projekt öffnen, um zu helfen oder nachzusehen. Du siehst die Modelle mit ihren Steckbriefen und wer sie trainiert hat (*Lehrkraft* oder *Schüler/innen*).

![Ein Projekt, von der Lehrkraft geöffnet](../img/guia/de/79-proyecto-docente.webp)

### Wenn du die Schule leitest

Bedient der Server mehrere Schulen, hat jede ein Konto für die Schulleitung. Damit siehst du im Menü zusätzlich **Meine Schule**:

- **Konten und Projekte**: Du legst Konten für die Lehrkräfte der Schule an, setzt ihr Passwort zurück oder deaktivierst ihr Konto und siehst alle Projekte der Schule.
- **Module und Exporter**: Du kannst für deine Schule Algorithmen oder Downloads abschalten, die ihr nicht nutzen wollt (zum Beispiel die experimentellen). Installieren oder entfernen kann sie nur die Verwaltung des Servers.
- **Ablauf und Speicher**: wie viele Tage ohne Nutzung vergehen, bis Projekte archiviert und gelöscht werden, und wie viel Speicher die Schule belegt.
- **Sicherungen der Schule**: eine Kopie der Daten der Schule zum Herunterladen und Aufbewahren.
- **Protokoll**: wer in deiner Schule wann was getan hat.

Die **Übersicht** und **Meine Gruppen** zeigen dir die ganze Schule. Niemand aus einer anderen Schule sieht etwas von deiner, und du nichts von ihrer. Die Schülerinnen und Schüler kommen wie immer hinein; zwei Schulen dürfen Projekte mit demselben Namen haben.

![Meine Schule aus Sicht der Schulleitung](../img/guia/de/81-centro-cuentas.webp)

## 5. Tipps für den Unterricht

- **Fang mit Texten an.** Das Training dauert Sekunden, und man versteht sofort, was ein Beispiel ist. Danach Bilder; Klänge sind am schwierigsten.
- **Wenige, deutlich verschiedene Klassen** am Anfang: 2 oder 3. Später ist es ein gutes Experiment, eine ähnliche Klasse hinzuzufügen.
- **Vielfalt vor Menge.** Zwanzig Fotos mit verschiedenen Hintergründen, Lichtverhältnissen und Winkeln sind mehr wert als hundert gleiche. Dasselbe gilt für Stimmen und Sätze.
- **Eine Klasse „nichts“ oder „Hintergrund“.** Für die Kamera (der leere Tisch) und das Mikrofon (Stille und Klassenlärm), damit das Modell weiß, wann es nichts zu erkennen gibt.
- **Mit Ungesehenem testen.** Nimm unter *Testen* immer neue Beispiele oder die einer anderen Person. Der Steckbrief misst zwar schon mit reservierten Beispielen, aber den Fehler live zu sehen, lehrt mehr.
- **Sprecht über Verzerrungen.** Wenn alle Fotos von „Katze“ eine schwarze Katze zeigen, was passiert bei einer weißen? Wenn nur eine Person die Sprachbefehle aufnimmt, klappt es dann bei einer anderen?
- **Die Warteschlange ist gemeinsam.** Trainieren 30 Projekte gleichzeitig, wartet jedes, bis es dran ist. Die Zeitschätzung berücksichtigt das bereits. Bei vielen Bildern ist „k Nachbarn“ fast sofort fertig, wenn vorher mit MobileNet trainiert wurde.
- **Datenschutz.** Vermeide Fotos von Gesichtern, wenn sie nicht nötig sind. Archiviere oder lösche die Projekte am Ende des Schuljahres; die Plattform kann das selbst erledigen, wenn die Verwaltung den Ablauf einschaltet.

## 6. Häufige Fragen

**Die Klasse hat das Passwort des Projekts vergessen.** Ändere es mit dem Schlüssel-Symbol und gib das neue weiter.

**Kamera oder Mikrofon funktionieren nicht.** Die Adresse muss mit `https://` beginnen. Der Browser fragt beim ersten Mal um Erlaubnis: Wurde sie verweigert, ändert man das über das Schloss in der Adressleiste.

**Ein Training steht lange „in der Warteschlange“.** Sieh in der **Übersicht** nach: Andere Projekte sind vorher dran. Bewegt sich nichts, sag der Verwaltung des Servers Bescheid.

**„Zum Trainieren braucht es mindestens zwei Klassen mit 2 Beispielen“.** Eine leere Klasse oder eine mit nur einem Beispiel zählt nicht.

**Das Modell trifft im Steckbrief gut, versagt aber beim Testen.** Meist fehlt Vielfalt: Die Testbeispiele unterscheiden sich von denen des Trainings (anderes Licht, anderer Hintergrund, andere Stimme). Füge solche Beispiele hinzu und trainiere neu.

**Der Download für die Platine erscheint nicht.** Der Algorithmus passt nicht hinein, oder das Modul dieser Platine ist nicht installiert. Für ESP32-Platinen trainierst du Bilder mit *MobileNet 96 px* oder dem *Kleinen Faltungsnetz* und Klänge mit der *Klangerkennung (Spektrogramm)* oder dem *Fingerabdruck des Klangs*. Der Arduino UNO R4 nimmt Zahlenmodelle und Textmodelle mit *Wörter zählen* oder *Wichtige Wörter*. Die Platinen im Unterricht (micro:bit V2 und die Kits) haben ihren eigenen Algorithmus.

**„Im Projekt ist kein Platz mehr“.** Leere den Papierkorb des Projekts oder lösche unbenutzte Modelle. Du kannst auch mit dem Disketten-Symbol das Kontingent erhöhen.

**Kann man es zu Hause benutzen?** Nur wenn der Server aus dem Internet erreichbar ist. Das entscheidet die Schule (siehe [Installation](installation.md#die-plattform-außerhalb-der-schule-öffnen-nat-und-https)).
