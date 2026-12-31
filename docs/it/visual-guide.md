# Guida visiva

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../guia-visual.md).

Tutte le schermate di EntrenaModelosML, nell'ordine in cui si usano e raggruppate per chi può vederle. Ogni schermata ha un breve commento; i dettagli sono nel [manuale del docente](teacher-manual.md), nella [guida per gli studenti](student-guide.md) e nel [pannello di amministrazione](administration.md).

## Chi vede ogni parte

| Parte | Studenti | Docente | Dirigenza | Amministrazione |
| --- | :-: | :-: | :-: | :-: |
| [1. Schermate senza accesso](#1-schermate-senza-accesso) | ✓ | ✓ | ✓ | ✓ |
| [2. Il progetto: dati, modello, prove e download](#2-il-progetto) | ✓ (il proprio) | ✓ (quelli dei propri gruppi) | ✓ (quelli della propria scuola) | ✓ (tutti) |
| [3. Docente: pannello, gruppi e progetti](#3-docente) | | ✓ | ✓ | ✓ |
| [4. Dirigenza: La mia scuola](#4-dirigenza) | | | ✓ | ✓ (da *Scuole*) |
| [5. Amministrazione](#5-amministrazione) | | | | ✓ |

Gli studenti entrano con il nome e la password del loro progetto, senza account né email. Gli altri entrano con utente e password da **Accesso per docenti**.

Le scuole, le persone e i progetti delle schermate sono inventati. I nomi delle classi («margarita», «andando»...) li scrive ogni progetto, quindi non cambiano con la lingua.

## 1. Schermate senza accesso

### Pagina iniziale

A sinistra si entra in un progetto che esiste già. A destra se ne crea uno nuovo con il codice dato dal docente; chi amministra può togliere questo modulo. Il link **Accesso per docenti** è sotto.

![Pagina iniziale](../img/guia/it/01-portada.webp)

### Creare un progetto con il codice del gruppo

Il codice collega il progetto al gruppo del docente. Bisogna scegliere che cosa riconoscere (testi, immagini, suoni o numeri), e poi non si può più cambiare. Conviene annotare il nome e la password: senza, non si può rientrare.

![Creare un nuovo progetto](../img/guia/it/05-crear-proyecto.webp)

### Piè di pagina: lingua, tema e colori

È in tutte le schermate. Ciò che si sceglie qui si salva solo in quel browser e prevale sul profilo del docente.

![Piè di pagina](../img/guia/it/02-pie.webp)

Ecco lo stile **A colori**, in cui ogni passo ha il suo colore, con il tema chiaro e con quello scuro:

![Stile a colori con il tema chiaro](../img/guia/it/06-estilo-color.webp)

![Stile a colori con il tema scuro](../img/guia/it/07-estilo-oscuro.webp)

### Informazioni e Termini d'uso

![Informazioni su EntrenaModelosML](../img/guia/it/03-acerca.webp)

I termini dicono che cosa si salva, dove e per quanto tempo. È una buona lettura da fare in classe prima di cominciare.

![Termini d'uso e privacy](../img/guia/it/04-terminos.webp)

## 2. Il progetto

Quello che segue è ciò che gli studenti vedono nel loro progetto. Il docente, la dirigenza e l'amministrazione vedono lo stesso quando lo aprono. In alto ci sono sempre i quattro passi e si può andare avanti e indietro.

### Istruzioni del docente

Compaiono da sole la prima volta che si entra. Poi si aprono con il pulsante **Istruzioni**.

![Istruzioni del progetto](../img/guia/it/10-instrucciones.webp)

### Passo 1. Dati

#### Immagini

Le classi sono a sinistra, con il numero di esempi. A destra, gli esempi della classe scelta. In alto, lo spazio usato e i pulsanti per importare un .zip, esportare il progetto e aprire il cestino. La fascia gialla dà consigli in base ai dati presenti.

![Classi ed esempi di immagini](../img/guia/it/11-datos-imagen.webp)

Selezionando degli esempi si attivano i pulsanti per spostarli in un'altra classe o mandarli nel cestino. Si possono anche trascinare in un'altra classe.

![Esempi selezionati da spostare o buttare](../img/guia/it/12-seleccionar-mover.webp)

**Fotocamera** apre questa finestra. **Scatta foto** ne fa una; con **Raffica** se ne fanno quattro al secondo finché si tiene premuto.

![Scattare foto con la fotocamera](../img/guia/it/13-camara.webp)

#### Suoni

Ogni esempio dura un secondo e si ascolta con il suo pulsante ▶. Una registrazione lunga si divide in pezzi di un secondo o, se si spunta la casella, in uno per parola.

![Classi ed esempi di suoni](../img/guia/it/14-datos-sonido.webp)

![Registrare con il microfono](../img/guia/it/15-microfono.webp)

#### Testi

Si scrive o si incolla una frase per riga, oppure si carica un file .txt o .csv. Le frasi ripetute si scartano.

![Classi ed esempi di testi](../img/guia/it/16-datos-texto.webp)

#### Numeri (sensori)

Ogni esempio è una riga di misure. La prima riga stabilisce quante colonne ci sono. I nomi delle colonne si cambiano con la matita.

![Classi e righe di numeri](../img/guia/it/17-datos-numeros.webp)

![Nomi delle colonne](../img/guia/it/18-columnas.webp)

### Raccogliere dati con le schede

I progetti di numeri hanno altri quattro pulsanti, uno per ogni scheda: **micro:bit V2**, **CyberPi**, **kit Arduino** e **kit micro:bit**. Sono tutti sperimentali. Il percorso è sempre lo stesso:

1. Si creano le classi nel progetto.
2. Si scelgono i sensori e si scarica il programma per la scheda.
3. La scheda misura una riga al secondo e le assegna la classe scelta.
4. Si salva un file CSV e si carica con **Importa**. Ogni riga va da sola nella sua classe.

![Pulsanti delle schede in un progetto di numeri](../img/guia/it/20-botones-placas.webp)

**micro:bit V2.** Con una sola scheda, le righe si salvano nella sua memoria. Sotto i sensori si vede quali colonne avrà ogni riga. Altro in [micro:bit V2](microbit.md).

![Registrare con una micro:bit](../img/guia/it/21-microbit-una-placa.webp)

Con due schede, una misura e trasmette via radio e l'altra, collegata al computer, salva. Così si possono usare come dati anche i pulsanti A e B. Il gruppo radio deve essere diverso per ogni coppia della classe.

![Registrare con due micro:bit via radio](../img/guia/it/22-microbit-dos-placas.webp)

**CyberPi.** Funziona con qualsiasi combinazione di sensori della scheda, moduli mBuild, fotocamera e mBot2. Se ci sono più moduli uguali, si indica quanti. Altro in [CyberPi](cyberpi.md).

![Registrare con CyberPi](../img/guia/it/23-cyberpi.webp)

**Kit Arduino UNO R4 WiFi.** Accanto a ogni sensore si legge in quale porta va. Il download contiene il programma, il lettore e una pagina con i collegamenti. Altro in [kit Arduino](arduino-kit.md).

![Registrare con il kit Arduino](../img/guia/it/24-kit-arduino.webp)

**Kit micro:bit.** Combina i moduli del kit con i sensori della scheda stessa e distribuisce i pin. Altro in [kit micro:bit](microbit-kit.md).

![Registrare con il kit micro:bit](../img/guia/it/26-kit-microbit.webp)

La pagina **conexiones.html**, inclusa nel download dei kit, dice dove si collega ogni modulo e quali passi seguire:

![Collegamenti del kit](../img/guia/it/27-conexiones.webp)

E **lector.html** riceve le righe dal cavo USB, disegna le misure in diretta e salva il CSV. Si apre con Chrome o Edge. In questa schermata, la scheda è simulata.

![Lettore di dati della scheda](../img/guia/it/25-lector-placa.webp)

### Cestino

Ciò che si butta non si usa più per addestrare, ma non si cancella: si può ripristinare nella sua classe. **Elimina definitivamente** e svuotare il cestino non si possono annullare. Anche il cestino occupa spazio del progetto.

![Cestino del progetto](../img/guia/it/19-papelera.webp)

### Passo 2. Genera modello

A sinistra, i dati che si useranno. Al centro, gli algoritmi per quel tipo di dati, con il loro livello: *Per iniziare* o *Avanzato*. Sotto il modulo si legge quanto durerà e quando comincerà. In fondo alla pagina ci sono i modelli già addestrati.

![Generare il modello](../img/guia/it/30-generar-modelo.webp)

**Come impara?** si apre nell'algoritmo scelto e lo spiega in due frasi:

![Come impara?, aperto](../img/guia/it/31-como-aprende.webp)

**Per saperne di più…** apre la spiegazione completa, con consigli su quando usarlo:

![Finestra «Per saperne di più…»](../img/guia/it/32-saber-mas.webp)

**Mostra opzioni avanzate** aggiunge i parametri dell'algoritmo. Ognuno ha la sua spiegazione. Con **Valori predefiniti** si torna a quelli consigliati.

![Opzioni avanzate di una rete convoluzionale](../img/guia/it/33-opciones-avanzadas.webp)

#### Durante l'addestramento

Si può chiudere la pagina: l'addestramento continua sul server. I due pulsanti sono pausa e annulla.

![Addestramento in corso](../img/guia/it/34-entrenando.webp)

![Addestramento in pausa](../img/guia/it/35-en-pausa.webp)

#### Modelli del progetto

Ogni addestramento crea un modello nuovo e non cancella i precedenti. Le icone di ogni riga sono: vedere la scheda, provare, scaricare, rinominare ed eliminare.

![Modelli del progetto](../img/guia/it/36-modelos.webp)

**Addestramenti recenti** conserva anche quelli annullati o falliti.

![Addestramenti recenti](../img/guia/it/37-historial.webp)

### La scheda del modello

I risultati sono misurati con esempi che il modello non ha visto mentre imparava. Nella matrice di confusione, ogni riga è la classe reale e ogni colonna è la risposta: fuori dalla diagonale ci sono gli errori. In fondo c'è un riquadro per scrivere note.

![Scheda di un modello di immagini](../img/guia/it/40-ficha-modelo.webp)

#### Come decide il modello

I disegni cambiano secondo l'algoritmo. Nei modelli di numeri compaiono da soli; negli altri bisogna premere **Disegna il modello**. Si scaricano tutti in SVG per usarli in un lavoro.

**Albero.** Ogni riquadro è una domanda su una misura. Scegliendo una riga si evidenzia il suo percorso e si spiega ogni passo.

![Albero di decisione con il percorso di una riga](../img/guia/it/41-ficha-arbol.webp)

**Importanza di ogni colonna.** Quanto il modello ha usato ogni misura. Una colonna con lo 0 % non gli è servita.

![Importanza di ogni colonna](../img/guia/it/49-importancia-columnas.webp)

**Foresta.** Tanti alberi piccoli che votano. Premendone uno si vede in grande.

![Foresta casuale](../img/guia/it/42-ficha-bosque.webp)

**Rete neurale.** Le linee spesse pesano di più e quelle tratteggiate sottraggono. Con **Più dettagli** si vede il calcolo completo di un neurone, pensato per le superiori.

![Rete neurale con il calcolo di un neurone](../img/guia/it/43-red-neuronal.webp)

**Mappa delle zone.** Il colore dice che cosa risponderebbe il modello in ogni punto. Vicino a un confine, un piccolo cambiamento cambia la risposta. Si scelgono le due misure da incrociare.

![Mappa delle zone di un albero](../img/guia/it/44-mapa-zonas.webp)

Nel modello dei vicini, la mappa mostra anche le righe più simili a quella che si prova:

![Mappa delle zone dei vicini più prossimi](../img/guia/it/45-vecinos.webp)

**Parole.** Quelle che spingono di più verso ogni classe. Se ne compare una che non dovrebbe contare, mancano esempi vari.

![Parole più importanti di ogni classe](../img/guia/it/46-palabras.webp)

**Suono medio.** La media delle registrazioni di ogni classe. Più i disegni sono diversi, più è facile per il modello.

![Suono medio di ogni classe](../img/guia/it/47-sonido-medio.webp)

**Com'è fatto.** È in tutti i modelli: che cosa entra, in quali numeri si trasforma, come decide e che cosa risponde. Se c'è una rete, ne mostra gli strati.

![Com'è fatto un modello di immagini](../img/guia/it/48-como-esta-hecho.webp)

### Passo 3. Prove

Si prova con esempi nuovi, che non si salvano nel progetto.

![Prove con frasi](../img/guia/it/50-pruebas-texto.webp)

![Prove con una foto](../img/guia/it/51-pruebas-imagen.webp)

Con la fotocamera si può provare foto per foto o **dal vivo**:

![Prove con la fotocamera dal vivo](../img/guia/it/52-camara-en-vivo.webp)

![Prove con suoni](../img/guia/it/53-pruebas-sonido.webp)

Nei progetti di numeri, un CSV con la colonna «clase» dà le risposte giuste di ogni classe e, sotto, le righe che sbaglia:

![Prove con un file CSV](../img/guia/it/57-pruebas-csv.webp)

#### Confrontare due modelli

Entrambi ricevono la stessa cosa. In questo esempio non sono d'accordo: uno vede un girasole e l'altro una margherita. È un buon momento per chiedersi perché.

![Confrontare due modelli](../img/guia/it/54-comparar-modelos.webp)

#### Perché?

Il pulsante **Perché?** di ogni risultato mostra che cosa ha pesato nella risposta: le parole di una frase, le parti di una foto, i momenti di un suono o il percorso di una riga.

![Perché?, con una frase](../img/guia/it/55-porque-texto.webp)

![Perché?, con una foto](../img/guia/it/56-porque-imagen.webp)

### Passo 4. Download

Si sceglie il modello e compare una scheda per ogni posto in cui si può portare. Compaiono solo quelli che ammettono quell'algoritmo.

![Download di un modello di testi](../img/guia/it/60-descargas.webp)

**Istruzioni** spiega come usare ogni download:

![Istruzioni per TurboWarp](../img/guia/it/61-descargas-instrucciones.webp)

I download per le schede della classe compaiono quando il modello si addestra con l'algoritmo di quella scheda:

![Download di un modello per il kit Arduino](../img/guia/it/62-descargas-placas.webp)

Con il modello sulla scheda, la sua pagina dice quale classe riconosce in ogni momento. In questa schermata, la scheda è simulata.

![Pagina che mostra ciò che riconosce la scheda](../img/guia/it/65-placa-reconoce.webp)

![Download per micro:bit V2](../img/guia/it/64-descarga-microbit.webp)

La **pagina web** è un solo file che si apre con un doppio clic e funziona senza internet:

![Pagina web scaricata](../img/guia/it/63-pagina-html.webp)

## 3. Docente

### Entrare

Gli account li crea l'amministrazione o la dirigenza. Se c'è una nuova versione della piattaforma, viene segnalata in questa pagina.

![Accesso per docenti](../img/guia/it/70-acceso-docentes.webp)

### Pannello di monitoraggio

È il pannello principale. In alto, la coda degli addestramenti, con pulsanti per mettere in pausa e annullare. Sotto, quanti progetti sono aperti, l'attività recente, quelli non usati da due settimane e quelli che occupano di più. Si aggiorna da solo.

![Pannello di monitoraggio del docente](../img/guia/it/78-panel-docente.webp)

### I miei gruppi

Scegliendo un gruppo si vedono i suoi progetti. Accanto al **codice** ci sono due pulsanti: cambiarlo con un altro e chiudere il gruppo ai nuovi progetti. Il progetto barrato è archiviato.

![I miei gruppi](../img/guia/it/71-mis-grupos.webp)

![Nuovo progetto con istruzioni](../img/guia/it/72-nuevo-proyecto.webp)

Un .zip con una cartella per classe, o uno esportato da un altro progetto, diventa un progetto nuovo:

![Importare un progetto da un .zip](../img/guia/it/73-importar-proyecto.webp)

Le icone di ogni riga aprono finestre come queste:

![Vedere e modificare le istruzioni](../img/guia/it/74-editar-instrucciones.webp)

![Spostare un progetto in un altro gruppo](../img/guia/it/75-mover-proyecto.webp)

![Cambiare la quota di un progetto](../img/guia/it/76-cuota-proyecto.webp)

### Il mio profilo

La lingua e lo stile scelti qui si usano anche nei progetti dei propri gruppi.

![Il mio profilo](../img/guia/it/77-perfil.webp)

### Un progetto aperto dal docente

È uguale a quello degli studenti, con il link **I miei gruppi** per tornare.

![Un progetto visto dal docente](../img/guia/it/79-proyecto-docente.webp)

## 4. Dirigenza

L'account della dirigenza gestisce una scuola. Ha tutto ciò che ha il docente, ma con i gruppi e i progetti di tutta la scuola, e in più **La mia scuola**.

### Pannello della scuola

![Pannello di monitoraggio della dirigenza](../img/guia/it/80-direccion-panel.webp)

### La mia scuola: account e progetti

Qui si creano gli account dei docenti, si cambia la loro password e si disattivano account.

![Account e progetti della scuola](../img/guia/it/81-centro-cuentas.webp)

### La mia scuola: moduli ed esportatori

Ciò che si disabilita scompare dai progetti della scuola. Installare o togliere moduli spetta all'amministrazione.

![Moduli ed esportatori della scuola](../img/guia/it/82-centro-modulos.webp)

### La mia scuola: scadenza e quote

![Scadenza e quote della scuola](../img/guia/it/83-centro-caducidad.webp)

### La mia scuola: copie

![Copie della scuola](../img/guia/it/84-centro-copias.webp)

### La mia scuola: registro attività

Chi ha fatto che cosa e quando, solo della propria scuola.

![Registro attività della scuola](../img/guia/it/85-centro-auditoria.webp)

## 5. Amministrazione

### Primo avvio

Si vede una volta sola, aprendo la piattaforma appena installata.

![Creare l'account di amministrazione](../img/guia/it/90-instalacion.webp)

### Pannello di tutta l'installazione

Aggiunge gli accessi falliti e il disco del server. Con più di una scuola, il selettore in alto le mostra tutte o una.

![Pannello di monitoraggio dell'amministrazione](../img/guia/it/91-admin-panel.webp)

### Account e progetti

![Account e progetti di tutta l'installazione](../img/guia/it/92-admin-cuentas.webp)

### Scuole

Da qui si entra nella vista di ogni scuola, la stessa che vede la sua dirigenza. Con una sola scuola, la piattaforma non mostra nessun selettore.

![Scuole](../img/guia/it/93-admin-centros.webp)

![Quote di una scuola](../img/guia/it/94-admin-cuotas.webp)

### Moduli

Gli algoritmi e gli esportatori si installano caricando un .zip. Un algoritmo si prova prima di essere abilitato.

![Installare moduli ed elenco degli algoritmi](../img/guia/it/95-admin-modulos.webp)

Se a uno mancano pacchetti Python, lo dice in arancione e offre un pulsante per installarli:

![Esportatori](../img/guia/it/96-admin-exportadores.webp)

### Server

Uso del processore, della memoria e del disco, worker attivi e profilo delle risorse. Il numero di worker si applica riavviando il servizio.

![Stato del server e profilo delle risorse](../img/guia/it/97-admin-servidor.webp)

### Scadenza

È disattivata all'inizio. **Vedi i progetti coinvolti** mostra l'elenco prima di salvare.

![Scadenza dei progetti](../img/guia/it/98-admin-caducidad.webp)

### Backup

Si ripristinano dalla console del server, con il comando che compare in fondo.

![Backup](../img/guia/it/99-admin-copias.webp)

### Database

![Migrare a MySQL o MariaDB](../img/guia/it/100-admin-bd.webp)

### Registro attività

Con filtri per profilo, utente, scuola, gruppo, modulo, attività e date.

![Registro attività di tutta l'installazione](../img/guia/it/101-admin-auditoria.webp)

---

Schermate fatte con la versione 2.1.2 e dati di esempio. Le foto dei fiori sono di «flower_photos» (TensorFlow), con licenza [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); quelle delle prove sono di [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) e [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). Gli autori delle altre sono nel file `CREDITOS.txt` dell'insieme di esempio. I suoni sono di «Speech Commands» (Google, CC BY 4.0).
