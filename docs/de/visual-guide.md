# Bildführer

> Mit KI übersetzt. Bei Abweichungen gilt das [spanische Original](../guia-visual.md).

Alle Seiten von EntrenaModelosML, in der Reihenfolge ihrer Benutzung und danach gruppiert, wer sie sehen kann. Zu jedem Bild gibt es einen kurzen Kommentar; Einzelheiten stehen im [Handbuch für Lehrkräfte](teacher-manual.md), in der [Kurzanleitung](student-guide.md) und im [Verwaltungsbereich](administration.md).

## Wer welchen Teil sieht

| Teil | Schüler/innen | Lehrkraft | Schulleitung | Verwaltung |
| --- | :-: | :-: | :-: | :-: |
| [1. Seiten ohne Anmeldung](#1-seiten-ohne-anmeldung) | ✓ | ✓ | ✓ | ✓ |
| [2. Das Projekt: Daten, Modell, Tests und Downloads](#2-das-projekt) | ✓ (das eigene) | ✓ (die der eigenen Gruppen) | ✓ (die der eigenen Schule) | ✓ (alle) |
| [3. Lehrkraft: Übersicht, Gruppen und Projekte](#3-lehrkraft) | | ✓ | ✓ | ✓ |
| [4. Schulleitung: Meine Schule](#4-schulleitung) | | | ✓ | ✓ (über *Schulen*) |
| [5. Verwaltung](#5-verwaltung) | | | | ✓ |

Schülerinnen und Schüler kommen mit Namen und Passwort ihres Projekts hinein, ohne Konto und ohne E-Mail. Alle anderen melden sich über **Zugang für Lehrkräfte** mit Benutzername und Passwort an.

Schulen, Personen und Projekte in den Bildern sind erfunden. Die Namen der Klassen („margarita“, „andando“ …) schreibt jedes Projekt selbst, deshalb ändern sie sich nicht mit der Sprache.

## 1. Seiten ohne Anmeldung

### Startseite

Links geht es in ein bestehendes Projekt. Rechts wird ein neues erstellt, mit dem Code der Lehrkraft; die Verwaltung kann dieses Formular entfernen. Der Link **Zugang für Lehrkräfte** steht darunter.

![Startseite](../img/guia/de/01-portada.webp)

### Ein Projekt mit dem Gruppencode erstellen

Der Code verbindet das Projekt mit der Gruppe der Lehrkraft. Man wählt, was erkannt werden soll (Texte, Bilder, Klänge oder Zahlen), und das lässt sich danach nicht mehr ändern. Name und Passwort am besten aufschreiben: Ohne sie kommt man nicht wieder hinein.

![Ein neues Projekt erstellen](../img/guia/de/05-crear-proyecto.webp)

### Fußzeile: Sprache, Design und Farben

Sie steht auf allen Seiten. Was hier gewählt wird, gilt nur in diesem Browser und geht dem Profil der Lehrkraft vor.

![Fußzeile](../img/guia/de/02-pie.webp)

So sieht der Stil **Farbig** aus, in dem jeder Schritt seine Farbe hat, im hellen und im dunklen Design:

![Farbiger Stil im hellen Design](../img/guia/de/06-estilo-color.webp)

![Farbiger Stil im dunklen Design](../img/guia/de/07-estilo-oscuro.webp)

### Über und Nutzungsbedingungen

![Über EntrenaModelosML](../img/guia/de/03-acerca.webp)

Die Bedingungen sagen, was gespeichert wird, wo und wie lange. Eine gute Lektüre für die Klasse, bevor es losgeht.

![Nutzungsbedingungen und Datenschutz](../img/guia/de/04-terminos.webp)

## 2. Das Projekt

Das Folgende sehen die Schülerinnen und Schüler in ihrem Projekt. Lehrkraft, Schulleitung und Verwaltung sehen beim Öffnen dasselbe. Oben stehen immer die vier Schritte, zwischen denen man wechseln kann.

### Anleitung der Lehrkraft

Sie erscheint beim ersten Betreten von selbst. Danach öffnet man sie mit der Schaltfläche **Anleitung**.

![Anleitung des Projekts](../img/guia/de/10-instrucciones.webp)

### Schritt 1. Daten

#### Bilder

Links stehen die Klassen mit der Zahl ihrer Beispiele, rechts die Beispiele der gewählten Klasse. Oben sieht man den belegten Speicher und die Schaltflächen, um eine .zip-Datei zu importieren, das Projekt zu exportieren und den Papierkorb zu öffnen. Der gelbe Streifen gibt Tipps zu den vorhandenen Daten.

![Klassen und Bildbeispiele](../img/guia/de/11-datos-imagen.webp)

Sind Beispiele markiert, kann man sie in eine andere Klasse verschieben oder in den Papierkorb legen. Man kann sie auch auf eine andere Klasse ziehen.

![Markierte Beispiele zum Verschieben oder Wegwerfen](../img/guia/de/12-seleccionar-mover.webp)

**Kamera** öffnet dieses Fenster. **Foto machen** macht eines; mit **Serie** werden es vier pro Sekunde, solange man gedrückt hält.

![Fotos mit der Kamera aufnehmen](../img/guia/de/13-camara.webp)

#### Klänge

Jedes Beispiel dauert eine Sekunde und lässt sich mit seiner Taste ▶ anhören. Eine lange Aufnahme wird in Stücke von einer Sekunde geteilt oder, wenn das Kästchen angekreuzt ist, in eines pro Wort.

![Klassen und Klangbeispiele](../img/guia/de/14-datos-sonido.webp)

![Mit dem Mikrofon aufnehmen](../img/guia/de/15-microfono.webp)

#### Texte

Man schreibt oder fügt einen Satz pro Zeile ein oder lädt eine .txt- oder .csv-Datei hoch. Doppelte Sätze werden verworfen.

![Klassen und Textbeispiele](../img/guia/de/16-datos-texto.webp)

#### Zahlen (Sensoren)

Jedes Beispiel ist eine Zeile mit Messwerten. Die erste Zeile legt fest, wie viele Spalten es gibt. Die Namen der Spalten ändert man mit dem Stift.

![Klassen und Zahlenzeilen](../img/guia/de/17-datos-numeros.webp)

![Namen der Spalten](../img/guia/de/18-columnas.webp)

### Daten mit Platinen aufzeichnen

Zahlenprojekte haben vier weitere Schaltflächen, eine pro Platine: **micro:bit V2**, **CyberPi**, **Arduino-Kit** und **micro:bit-Kit**. Alle sind experimentell. Der Weg ist immer derselbe:

1. Im Projekt werden die Klassen angelegt.
2. Man wählt die Sensoren und lädt das Programm für die Platine herunter.
3. Die Platine misst eine Zeile pro Sekunde und gibt ihr die gewählte Klasse.
4. Man speichert eine CSV-Datei und lädt sie mit **Importieren** hoch. Jede Zeile landet von selbst in ihrer Klasse.

![Schaltflächen der Platinen in einem Zahlenprojekt](../img/guia/de/20-botones-placas.webp)

**micro:bit V2.** Mit nur einer Platine werden die Zeilen in ihrem Speicher abgelegt. Unter den Sensoren sieht man, welche Spalten jede Zeile haben wird. Mehr unter [micro:bit V2](microbit.md).

![Mit einem micro:bit aufzeichnen](../img/guia/de/21-microbit-una-placa.webp)

Mit zwei Platinen misst eine und sendet per Funk, die andere hängt am Computer und speichert. So lassen sich auch die Tasten A und B als Daten nutzen. Jedes Paar in der Klasse braucht eine eigene Funkgruppe.

![Mit zwei micro:bit per Funk aufzeichnen](../img/guia/de/22-microbit-dos-placas.webp)

**CyberPi.** Funktioniert mit jeder Kombination aus Sensoren der Platine, mBuild-Modulen, Kamera und mBot2. Bei mehreren gleichen Modulen gibt man die Anzahl an. Mehr unter [CyberPi](cyberpi.md).

![Mit CyberPi aufzeichnen](../img/guia/de/23-cyberpi.webp)

**Arduino-UNO-R4-WiFi-Kit.** Neben jedem Sensor steht, an welchen Anschluss er gehört. Der Download enthält das Programm, die Leseseite und eine Seite mit den Anschlüssen. Mehr unter [Arduino-Kit](arduino-kit.md).

![Mit dem Arduino-Kit aufzeichnen](../img/guia/de/24-kit-arduino.webp)

**micro:bit-Kit.** Mischt die Module des Kits mit den Sensoren der Platine selbst und verteilt die Pins. Mehr unter [micro:bit-Kit](microbit-kit.md).

![Mit dem micro:bit-Kit aufzeichnen](../img/guia/de/26-kit-microbit.webp)

Die Seite **conexiones.html**, die beim Download der Kits dabei ist, sagt, wo jedes Modul angeschlossen wird und welche Schritte folgen:

![Anschlüsse des Kits](../img/guia/de/27-conexiones.webp)

Und **lector.html** empfängt die Zeilen über das USB-Kabel, zeichnet die Messwerte live und speichert die CSV-Datei. Man öffnet sie mit Chrome oder Edge. In diesem Bild ist die Platine simuliert.

![Leseseite für die Daten der Platine](../img/guia/de/25-lector-placa.webp)

### Papierkorb

Was weggeworfen wird, dient nicht mehr zum Trainieren, ist aber nicht gelöscht: Man kann es in seine Klasse zurückholen. **Endgültig löschen** und das Leeren des Papierkorbs lassen sich nicht rückgängig machen. Auch der Papierkorb belegt Speicher des Projekts.

![Papierkorb des Projekts](../img/guia/de/19-papelera.webp)

### Schritt 2. Modell erzeugen

Links die Daten, die verwendet werden. In der Mitte die Algorithmen für diese Art von Daten mit ihrer Stufe: *Zum Einstieg* oder *Fortgeschritten*. Unter dem Formular steht, wie lange es dauert und wann es beginnt. Am Ende der Seite stehen die bereits trainierten Modelle.

![Modell erzeugen](../img/guia/de/30-generar-modelo.webp)

**Wie lernt es?** klappt beim gewählten Algorithmus auf und erklärt ihn in zwei Sätzen:

![„Wie lernt es?“, aufgeklappt](../img/guia/de/31-como-aprende.webp)

**Mehr erfahren …** öffnet die vollständige Erklärung mit Tipps, wann man ihn einsetzt:

![Fenster „Mehr erfahren …“](../img/guia/de/32-saber-mas.webp)

**Erweiterte Optionen anzeigen** blendet die Parameter des Algorithmus ein. Jeder hat eine Erklärung. **Standardwerte** stellt die Empfehlung wieder her.

![Erweiterte Optionen eines Faltungsnetzes](../img/guia/de/33-opciones-avanzadas.webp)

#### Während des Trainings

Man kann die Seite schließen: Das Training läuft auf dem Server weiter. Die zwei Schaltflächen dienen zum Anhalten und Abbrechen.

![Training läuft](../img/guia/de/34-entrenando.webp)

![Angehaltenes Training](../img/guia/de/35-en-pausa.webp)

#### Modelle des Projekts

Jedes Training erzeugt ein neues Modell und löscht die früheren nicht. Die Symbole in jeder Zeile: Steckbrief ansehen, testen, herunterladen, umbenennen und löschen.

![Modelle des Projekts](../img/guia/de/36-modelos.webp)

**Letzte Trainings** führt auch die abgebrochenen und fehlgeschlagenen auf.

![Letzte Trainings](../img/guia/de/37-historial.webp)

### Der Steckbrief des Modells

Die Treffer werden mit Beispielen gemessen, die das Modell beim Lernen nicht gesehen hat. In der Konfusionsmatrix ist jede Zeile die wahre Klasse und jede Spalte die Antwort: Außerhalb der Diagonale stehen die Fehler. Am Ende gibt es ein Feld für Notizen.

![Steckbrief eines Bildmodells](../img/guia/de/40-ficha-modelo.webp)

#### Wie das Modell entscheidet

Die Zeichnungen hängen vom Algorithmus ab. Bei Zahlenmodellen erscheinen sie von selbst; bei den anderen drückt man **Modell zeichnen**. Alle lassen sich als SVG herunterladen, etwa für ein Referat.

**Baum.** Jeder Kasten ist eine Frage zu einem Messwert. Wählt man eine Zeile, wird ihr Weg markiert und jeder Schritt erklärt.

![Entscheidungsbaum mit dem Weg einer Zeile](../img/guia/de/41-ficha-arbol.webp)

**Wichtigkeit jeder Spalte.** Wie stark das Modell jeden Messwert genutzt hat. Eine Spalte mit 0 % hat ihm nichts gebracht.

![Wichtigkeit jeder Spalte](../img/guia/de/49-importancia-columnas.webp)

**Wald.** Viele kleine Bäume, die abstimmen. Ein Klick zeigt einen davon groß.

![Random Forest](../img/guia/de/42-ficha-bosque.webp)

**Neuronales Netz.** Dicke Linien wiegen mehr, gestrichelte ziehen ab. Mit **Mehr Details** sieht man die vollständige Rechnung eines Neurons, gedacht für die Oberstufe.

![Neuronales Netz mit der Rechnung eines Neurons](../img/guia/de/43-red-neuronal.webp)

**Zonenkarte.** Die Farbe sagt, was das Modell an jedem Punkt antworten würde. Nahe einer Grenze ändert eine kleine Änderung die Antwort. Man wählt die zwei Messwerte, die gekreuzt werden.

![Zonenkarte eines Baums](../img/guia/de/44-mapa-zonas.webp)

Beim Nachbarn-Modell zeigt die Karte außerdem die Zeilen, die der getesteten am ähnlichsten sind:

![Zonenkarte der nächsten Nachbarn](../img/guia/de/45-vecinos.webp)

**Wörter.** Die Wörter, die am stärksten zu jeder Klasse drängen. Taucht eines auf, das keine Rolle spielen sollte, fehlen abwechslungsreiche Beispiele.

![Wichtigste Wörter jeder Klasse](../img/guia/de/46-palabras.webp)

**Mittlerer Klang.** Der Durchschnitt der Aufnahmen jeder Klasse. Je verschiedener die Zeichnungen, desto leichter hat es das Modell.

![Mittlerer Klang jeder Klasse](../img/guia/de/47-sonido-medio.webp)

**So ist es aufgebaut.** Gibt es bei allen Modellen: was hineingeht, in welche Zahlen es verwandelt wird, wie entschieden wird und was herauskommt. Gibt es ein Netz, zeigt es dessen Schichten.

![Aufbau eines Bildmodells](../img/guia/de/48-como-esta-hecho.webp)

### Schritt 3. Testen

Getestet wird mit neuen Beispielen, die nicht im Projekt gespeichert werden.

![Tests mit Sätzen](../img/guia/de/50-pruebas-texto.webp)

![Tests mit einem Foto](../img/guia/de/51-pruebas-imagen.webp)

Mit der Kamera kann man Foto für Foto oder **live** testen:

![Tests mit der Kamera live](../img/guia/de/52-camara-en-vivo.webp)

![Tests mit Klängen](../img/guia/de/53-pruebas-sonido.webp)

Bei Zahlenprojekten liefert eine CSV-Datei mit der Spalte „clase“ die Treffer jeder Klasse und darunter die falsch erkannten Zeilen:

![Tests mit einer CSV-Datei](../img/guia/de/57-pruebas-csv.webp)

#### Zwei Modelle vergleichen

Beide bekommen dasselbe. In diesem Beispiel sind sie sich uneinig: Das eine sieht eine Sonnenblume, das andere eine Margerite. Ein guter Moment, nach dem Warum zu fragen.

![Zwei Modelle vergleichen](../img/guia/de/54-comparar-modelos.webp)

#### Warum?

Die Schaltfläche **Warum?** bei jedem Ergebnis zeigt, was in der Antwort gewogen hat: die Wörter eines Satzes, die Teile eines Fotos, die Momente eines Klangs oder der Weg einer Zeile.

![„Warum?“ bei einem Satz](../img/guia/de/55-porque-texto.webp)

![„Warum?“ bei einem Foto](../img/guia/de/56-porque-imagen.webp)

### Schritt 4. Downloads

Man wählt das Modell und bekommt eine Karte für jedes mögliche Ziel. Es erscheinen nur die Ziele, die zum Algorithmus passen.

![Downloads eines Textmodells](../img/guia/de/60-descargas.webp)

**Anleitung** erklärt, wie man jeden Download benutzt:

![Anleitung für TurboWarp](../img/guia/de/61-descargas-instrucciones.webp)

Die Downloads für die Platinen im Unterricht erscheinen, wenn das Modell mit dem Algorithmus dieser Platine trainiert wurde:

![Downloads eines Modells für das Arduino-Kit](../img/guia/de/62-descargas-placas.webp)

Ist das Modell auf der Platine, zeigt deren Seite in jedem Moment die erkannte Klasse. In diesem Bild ist die Platine simuliert.

![Seite, die zeigt, was die Platine erkennt](../img/guia/de/65-placa-reconoce.webp)

![Download für micro:bit V2](../img/guia/de/64-descarga-microbit.webp)

Die **Webseite** ist eine einzige Datei, die sich mit einem Doppelklick öffnet und ohne Internet funktioniert:

![Heruntergeladene Webseite](../img/guia/de/63-pagina-html.webp)

## 3. Lehrkraft

### Anmelden

Die Konten legt die Verwaltung oder die Schulleitung an. Gibt es eine neue Version der Plattform, steht es auf dieser Seite.

![Zugang für Lehrkräfte](../img/guia/de/70-acceso-docentes.webp)

### Übersicht

Das ist die Hauptseite. Oben steht die Warteschlange der Trainings, mit Schaltflächen zum Anhalten und Abbrechen. Darunter, wie viele Projekte offen sind, was zuletzt passiert ist, welche seit zwei Wochen nicht benutzt wurden und welche am meisten Platz belegen. Sie aktualisiert sich von selbst.

![Übersicht der Lehrkraft](../img/guia/de/78-panel-docente.webp)

### Meine Gruppen

Wählt man eine Gruppe, sieht man ihre Projekte. Neben dem **Code** gibt es zwei Schaltflächen: ihn durch einen neuen ersetzen und die Gruppe für neue Projekte schließen. Das durchgestrichene Projekt ist archiviert.

![Meine Gruppen](../img/guia/de/71-mis-grupos.webp)

![Neues Projekt mit Anleitung](../img/guia/de/72-nuevo-proyecto.webp)

Eine .zip-Datei mit einem Ordner pro Klasse oder ein exportiertes Projekt wird zu einem neuen Projekt:

![Ein Projekt aus einer .zip-Datei importieren](../img/guia/de/73-importar-proyecto.webp)

Die Symbole in jeder Zeile öffnen Fenster wie diese:

![Anleitung ansehen und bearbeiten](../img/guia/de/74-editar-instrucciones.webp)

![Ein Projekt in eine andere Gruppe verschieben](../img/guia/de/75-mover-proyecto.webp)

![Das Kontingent eines Projekts ändern](../img/guia/de/76-cuota-proyecto.webp)

### Mein Profil

Sprache und Stil, die hier gewählt werden, gelten auch in den Projekten der eigenen Gruppen.

![Mein Profil](../img/guia/de/77-perfil.webp)

### Ein Projekt, von der Lehrkraft geöffnet

Es sieht genauso aus wie für die Schülerinnen und Schüler, mit dem Link **Meine Gruppen** zum Zurückkehren.

![Ein Projekt aus Sicht der Lehrkraft](../img/guia/de/79-proyecto-docente.webp)

## 4. Schulleitung

Das Konto der Schulleitung verwaltet eine Schule. Es hat alles, was eine Lehrkraft hat, aber mit den Gruppen und Projekten der ganzen Schule, und dazu **Meine Schule**.

### Übersicht der Schule

![Übersicht der Schulleitung](../img/guia/de/80-direccion-panel.webp)

### Meine Schule: Konten und Projekte

Hier werden Konten für Lehrkräfte angelegt, Passwörter geändert und Konten deaktiviert.

![Konten und Projekte der Schule](../img/guia/de/81-centro-cuentas.webp)

### Meine Schule: Module und Exporter

Was deaktiviert ist, verschwindet aus den Projekten der Schule. Module installieren oder entfernen kann nur die Verwaltung.

![Module und Exporter der Schule](../img/guia/de/82-centro-modulos.webp)

### Meine Schule: Ablauf und Speicher

![Ablauf und Speicher der Schule](../img/guia/de/83-centro-caducidad.webp)

### Meine Schule: Sicherungen

![Sicherungen der Schule](../img/guia/de/84-centro-copias.webp)

### Meine Schule: Protokoll

Wer wann was getan hat, nur in der eigenen Schule.

![Protokoll der Schule](../img/guia/de/85-centro-auditoria.webp)

## 5. Verwaltung

### Erster Start

Erscheint nur einmal, wenn man die frisch installierte Plattform öffnet.

![Das Verwaltungskonto anlegen](../img/guia/de/90-instalacion.webp)

### Übersicht der ganzen Installation

Zusätzlich stehen hier fehlgeschlagene Anmeldungen und die Festplatte des Servers. Bei mehr als einer Schule zeigt die Auswahl oben alle oder eine.

![Übersicht der Verwaltung](../img/guia/de/91-admin-panel.webp)

### Konten und Projekte

![Konten und Projekte der ganzen Installation](../img/guia/de/92-admin-cuentas.webp)

### Schulen

Von hier gelangt man in die Ansicht jeder Schule, dieselbe, die ihre Schulleitung sieht. Bei nur einer Schule zeigt die Plattform keine Auswahl.

![Schulen](../img/guia/de/93-admin-centros.webp)

![Kontingente einer Schule](../img/guia/de/94-admin-cuotas.webp)

### Module

Algorithmen und Exporter installiert man durch Hochladen einer .zip-Datei. Ein Algorithmus wird geprüft, bevor er aktiviert wird.

![Module installieren und Liste der Algorithmen](../img/guia/de/95-admin-modulos.webp)

Fehlen Python-Pakete, steht es in Orange da und eine Schaltfläche bietet an, sie zu installieren:

![Exporter](../img/guia/de/96-admin-exportadores.webp)

### Server

Auslastung von Prozessor, Speicher und Festplatte, laufende Trainingsprozesse und Ressourcenprofil. Die Zahl der Trainingsprozesse gilt nach dem Neustart des Dienstes.

![Zustand des Servers und Ressourcenprofil](../img/guia/de/97-admin-servidor.webp)

### Ablauf

Zu Beginn ausgeschaltet. **Betroffene Projekte anzeigen** zeigt die Liste vor dem Speichern.

![Ablauf der Projekte](../img/guia/de/98-admin-caducidad.webp)

### Sicherungen

Wiederhergestellt wird in der Konsole des Servers, mit dem Befehl am Ende der Seite.

![Sicherungen](../img/guia/de/99-admin-copias.webp)

### Datenbank

![Auf MySQL oder MariaDB umziehen](../img/guia/de/100-admin-bd.webp)

### Protokoll

Mit Filtern nach Profil, Benutzer, Schule, Gruppe, Modul, Aktivität und Datum.

![Protokoll der ganzen Installation](../img/guia/de/101-admin-auditoria.webp)

---

Bilder aus Version 2.1.2 mit Beispieldaten. Die Blumenfotos stammen aus „flower_photos“ (TensorFlow), Lizenz [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); die der Tests sind von [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) und [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). Die Urheber der übrigen stehen in der Datei `CREDITOS.txt` des Beispielsatzes. Die Klänge stammen aus „Speech Commands“ (Google, CC BY 4.0).
