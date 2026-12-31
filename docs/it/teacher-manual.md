# Manuale del docente

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../manual-docente.md).

EntrenaModelosML permette ai tuoi studenti di insegnare a un computer a riconoscere testi, immagini, suoni o numeri di sensori. Lo fanno in quattro passi:

1. Raccogliere esempi di ogni **classe**: «gatto» e «cane», «saluto» e «congedo», «sì» e «no»...
2. **Addestrare** un modello con questi esempi.
3. **Provarlo** con esempi nuovi.
4. **Portarlo** in TurboWarp, App Inventor, una scheda ESP32 o Arduino, Python o una pagina web.

Tutto avviene sul server della scuola: le foto e le voci degli studenti non escono da lì.

Questo manuale spiega che cosa può fare il docente. Per vedere tutto a colpo d'occhio c'è la [guida visiva](visual-guide.md), con schermate di tutte le pagine. Per gli studenti c'è una [guida breve](student-guide.md) da distribuire, e in [attività](activities/README.md) trovi ventidue attività didattiche già pronte.

## Indice

1. [Entrare](#1-entrare)
2. [Gruppi e progetti](#2-gruppi-e-progetti)
3. [Che cosa fanno gli studenti](#3-che-cosa-fanno-gli-studenti)
4. [Seguire il lavoro della classe](#4-seguire-il-lavoro-della-classe)
5. [Consigli per la classe](#5-consigli-per-la-classe)
6. [Domande frequenti](#6-domande-frequenti)

---

## 1. Entrare

Apri nel browser l'indirizzo che ti dà chi amministra la piattaforma, per esempio `https://aula-ml.local`. Nella pagina iniziale gli studenti entrano nel loro progetto. Tu premi **Accesso per docenti** in basso ed entra con il tuo utente e la tua password: l'account lo crea chi amministra la piattaforma.

![Pagina iniziale](../img/guia/it/01-portada.webp)

![Accesso per docenti](../img/guia/it/70-acceso-docentes.webp)

- La prima volta, cambia la password con **Cambia la mia password**.
- Dopo 5 tentativi falliti in 10 minuti, l'account si blocca per un po'.
- La lingua (spagnolo, catalano, basco, galiziano, inglese, tedesco, francese, italiano o portoghese), il tema (chiaro, scuro o come il sistema) e i colori (monocromatico o a colori) si cambiano in basso a destra. Ciò che scegli lì si salva solo in quel browser.
- Con **Il mio profilo** scegli la lingua e lo stile predefiniti per le tue sessioni e per gli studenti dei tuoi gruppi (se qualcuno ne sceglie altri nel piè di pagina, valgono i suoi).
- Nel piè di pagina ci sono anche «Informazioni su EntrenaModelosML» e i «Termini d'uso e privacy», che conviene leggere con la classe.

![Stile «A colori»: ogni passo del progetto ha il suo colore](../img/guia/it/06-estilo-color.webp)

## 2. Gruppi e progetti

### Gruppi

Un gruppo è una classe: «2ª B», «Robotica 4ª»... Crealo scrivendo il nome in **Gruppi** e premendo **+**. Scegliendo un gruppo vedrai i suoi progetti e il suo **codice**.

![Gruppi e progetti](../img/guia/it/71-mis-grupos.webp)

- **Il codice del gruppo** (per esempio, `WNGBBKQL`) permette agli studenti di creare i propri progetti dalla pagina iniziale (*Crea un nuovo progetto*). Se si diffonde fuori dalla classe, generane un altro con il pulsante delle frecce: il precedente smette di valere.
- **Chiudere il gruppo**: il pulsante accanto fa sì che il codice non crei più progetti, per esempio quando ci sono già tutti. I progetti esistenti continuano a funzionare e il gruppo si può riaprire.
- Se preferisci creare tu tutti i progetti, non dare il codice. Chi amministra la piattaforma può anche togliere quel modulo dalla pagina iniziale.

### Progetti

Ogni progetto ha un **nome**, un **tipo** (testi, immagini, suoni o numeri) e una **password** di almeno 8 caratteri. Gli studenti entrano con il nome e la password, senza account personale né email.

- **Un progetto a persona** se ogni studente fa il suo.
- **Un progetto per squadra** se lavorano in gruppo: entrano tutti con la stessa password nello stesso momento e vedono le modifiche degli altri.

Per creare un progetto, compila **Nuovo progetto** e premi il pulsante per crearlo. Le **istruzioni** sono facoltative. Si scrivono in Markdown (titoli con `##`, elenchi con `1.` o `-`, **grassetto** con `**`) e la scheda **Anteprima** mostra come verranno. Gli studenti le vedono in una finestra quando entrano e poi con il pulsante **Istruzioni**.

![Nuovo progetto con istruzioni](../img/guia/it/72-nuevo-proyecto.webp)

Il nome di ogni progetto è un link: premendolo lo apri e vedi ciò che vedono gli studenti. Le icone di ogni riga sono queste. Lasciando il mouse su un'icona compare il suo nome:

| Icona | Che cosa fa |
| --- | --- |
| Documento | Vedere o scrivere le istruzioni |
| Matita | Cambiare il nome |
| Chiave | Cambiare la password. Chiude le sessioni aperte: utile se la conosce qualcuno di esterno |
| Disco | Cambiare la quota di spazio di quel progetto (per impostazione predefinita, quella generale della scuola) |
| Cartella con freccia | Spostare il progetto in un altro gruppo (compare se ce n'è più di uno nella scuola). Conserva i dati, i modelli e la password |
| Scatola | Archiviare: il progetto resta in sola lettura e nessuno può entrare. Si può ripristinare |
| Cestino | Eliminare del tutto (compare solo nei progetti archiviati) |

Nell'elenco c'è una ricerca e si può scegliere quanti progetti vedere per pagina.

**Importa un progetto da un .zip** (in basso, nel gruppo) crea un progetto con gli esempi di un .zip: ogni cartella del .zip è una classe. Serve per distribuire un insieme di dati già pronto o per recuperare un progetto esportato in un altro anno scolastico. Gli studenti e il docente possono **esportare** un progetto in .zip dalla sua pagina dei dati.

![Importare un progetto da un .zip](../img/guia/it/73-importar-proyecto.webp)

## 3. Che cosa fanno gli studenti

Aprendo un progetto vedi ciò che vedono i tuoi studenti. I quattro passi sono in alto.

### Passo 1: Dati

![Classi ed esempi di immagini](../img/guia/it/11-datos-imagen.webp)

- **Classi:** si creano a sinistra, si rinominano con la matita e si ordinano con le frecce. Ne servono almeno due, con due o più esempi ciascuna.
- **Esempi di immagini:** si caricano file, si trascinano nella pagina o si scattano foto con la **Fotocamera**. Con **Raffica** si fanno 4 foto al secondo finché si tiene premuto.

  ![Fotocamera](../img/guia/it/13-camara.webp)

- **Esempi di suoni:** file o il **Microfono**. Ogni secondo registrato è un esempio. Con **Registra parole**, o spuntando **Salva ogni parola della registrazione come esempio** prima di caricare un file, ogni esempio è una parola intera: bisogna lasciare un secondo di silenzio tra una e l'altra. Conviene avere una classe «sfondo» con silenzio e rumore della classe.

  ![Classi ed esempi di suoni](../img/guia/it/14-datos-sonido.webp)

- **Esempi di testi:** si scrivono o si incollano frasi, una per riga, o si caricano file `.txt`.

  ![Classi ed esempi di testi](../img/guia/it/16-datos-texto.webp)

- **Esempi di numeri** (progetti di tipo *Numeri (sensori)*): ogni esempio è una riga di misure, per esempio di un accelerometro. Si scrivono o si incollano, una per riga (separate da virgole, punto e virgola o spazi; con il punto e virgola, la virgola è decimale), o si caricano file `.csv`. La prima riga stabilisce quanti numeri ha ogni riga; se il `.csv` ha un'intestazione, dà il nome alle colonne. I nomi si cambiano con la matita accanto a **Colonne**.

  ![Classi e righe di numeri](../img/guia/it/17-datos-numeros.webp)

  Se il `.csv` ha una colonna `clase`, **Importa** mette ogni riga nella sua classe. Con le schede micro:bit V2, il pulsante **Registra con micro:bit** (sperimentale) prepara il programma che misura e crea quel file: vedi [Registrare dati con micro:bit V2](microbit.md). **Registra con CyberPi** (sperimentale) fa lo stesso con la scheda di Makeblock e i suoi moduli: vedi [Registrare dati con CyberPi](cyberpi.md). **Registra con il kit Arduino** (sperimentale) è per l'Arduino UNO R4 WiFi con i moduli del kit scolastico: vedi [Kit Arduino](arduino-kit.md). **Registra con il kit micro:bit** (sperimentale) combina i moduli del suo kit con i sensori della scheda: vedi [Kit micro:bit](microbit-kit.md).

- **Spostare ed eliminare:** si selezionano esempi e si spostano in un'altra classe o si mandano nel **Cestino**. Dal cestino si possono ripristinare o eliminare del tutto.

  ![Cestino del progetto](../img/guia/it/19-papelera.webp)

- **Duplicati:** la piattaforma scarta gli esempi ripetuti.
- **Privacy:** le foto si salvano senza dati sulla posizione né sulla fotocamera.
- In alto si vede lo **spazio usato** dal progetto e la sua quota.

### Passo 2: Genera modello

![Generare il modello](../img/guia/it/30-generar-modelo.webp)

- Gli studenti scelgono un **algoritmo**. Quelli *Per iniziare* funzionano bene con pochi esempi; quelli *Avanzati* servono per sperimentare o per le schede. Ognuno spiega come impara in **Come impara?** e nella finestra **Per saperne di più…**

  ![Come impara?, aperto](../img/guia/it/31-como-aprende.webp)

- **Mostra opzioni avanzate** fa vedere altri parametri: epoche, aumento dei dati, esempi riservati per la validazione... **Valori predefiniti** li riporta a quelli consigliati.

  ![Opzioni avanzate di una rete convoluzionale](../img/guia/it/33-opciones-avanzadas.webp)

- Prima di addestrare si vede quanto durerà e quando comincerà, secondo la coda del server.
- Durante l'addestramento si vedono i progressi. Si può **mettere in pausa**, **riprendere** o **annullare**. Se il server si riavvia, l'addestramento prosegue poi da solo.

  ![Addestramento in corso](../img/guia/it/34-entrenando.webp)

- Ogni addestramento crea un modello in **Modelli del progetto**. Le icone di ogni riga permettono di vederne la scheda, provarlo, scaricarlo, rinominarlo o eliminarlo.

  ![Modelli del progetto](../img/guia/it/36-modelos.webp)

- La **scheda** dice quanto indovina, misurato con esempi che il modello non ha visto mentre imparava. Mostra anche le risposte giuste per classe e la **matrice di confusione**, che dice quali classi confonde. È un buon punto di partenza per parlare in classe del perché sbaglia.

  ![Scheda del modello](../img/guia/it/40-ficha-modelo.webp)

- Nei progetti di numeri, la scheda dell'**albero di decisione** disegna l'albero: le domande che fa a ogni riga fino ad arrivare a una classe. Gli alberi e le foreste mostrano anche l'**importanza di ogni colonna**, quanto il modello l'ha usata per decidere. È il modo più diretto di vedere dall'interno come decide un modello (vedi l'[attività 4](activities/04-movement-sensors.md)).

  ![Albero di decisione nella scheda](../img/guia/it/41-ficha-arbol.webp)

#### Come decide il modello

La scheda disegna il modello dall'interno. In quelli di numeri compare da sola; negli altri, premi **Disegna il modello**.

| Disegno | Modelli | Che cosa guardare |
| --- | --- | --- |
| **Albero** | Albero di decisione | Quale domanda fa per prima e dove si mescolano le classi |
| **Foresta** | Foresta casuale | In quali alberi non c'è accordo. Premine uno per vederlo in grande |
| **Rete neurale** | Rete piccola | Quali misure pesano di più. La linea tratteggiata sottrae |
| **Mappa delle zone** | Tutti quelli di numeri | Quali righe sono vicine a un confine |
| **Parole** | Bayes e regressione | Se ci sono parole che non dovrebbero contare |
| **Suono medio** | Tutti quelli di suoni | Se le classi si distinguono a occhio |
| **Com'è fatto** | Tutti | Che cosa entra, in che cosa si trasforma, come decide e che cosa risponde. Se c'è una rete, i suoi strati |

- **Com'è fatto** mostra i numeri del modello (pesi, strati, esempi salvati). I disegni delle sue schede sono inventati. Se il modello non si può leggere, per esempio perché il suo algoritmo è stato tolto, compare il modello teorico, senza numeri.
- **Segui il percorso di una riga** evidenzia dove passa e spiega ogni passo.
- **Più dettagli** aggiunge percentuali, pesi e il calcolo di un neurone, per le superiori.
- **Scarica il disegno** dà un file SVG per una relazione o una presentazione. Non perde qualità ingrandendolo.
- I punti sono righe del progetto che c'erano già durante l'addestramento. Se poi le elimini, non compaiono più.

![Rete neurale con il calcolo di un neurone](../img/guia/it/43-red-neuronal.webp)

![Mappa delle zone di un albero](../img/guia/it/44-mapa-zonas.webp)

![Com'è fatto un modello di immagini](../img/guia/it/48-como-esta-hecho.webp)

Gli altri disegni sono nella [guida visiva](visual-guide.md#come-decide-il-modello).

In **Prove**, il pulsante **Perché?** di ogni risultato segue il percorso di quella riga. Con testo, suono o foto, mostra quale parola, momento o parte decide. Serve a scoprire trucchi, come un modello che guarda lo sfondo della foto. Nulla di tutto ciò si salva sul server.

![Perché?, con una foto](../img/guia/it/56-porque-imagen.webp)

### Passo 3: Prove

Qui si verifica il modello con esempi nuovi: file, la fotocamera (foto per foto o dal vivo), il microfono (un secondo o in continuo) o frasi scritte, che si possono provare anche mentre si scrive. Ciò che si prova non si salva nel progetto.

![Prove con un'immagine](../img/guia/it/51-pruebas-imagen.webp)

![Prove con testo](../img/guia/it/50-pruebas-texto.webp)

Nei progetti di numeri si scrivono righe nuove (se sono più di una, si prova ciascuna) o si carica un `.csv`. Se il `.csv` ha una colonna «clase», come quello salvato da una micro:bit, si contano le risposte giuste di ogni classe e si mostrano le righe sbagliate.

![Prove con righe di numeri](../img/guia/it/57-pruebas-csv.webp)

Con **Confronta con un altro modello** si provano due modelli con gli stessi dati, per esempio due algoritmi, o lo stesso prima e dopo aver aggiunto esempi.

![Confrontare due modelli](../img/guia/it/54-comparar-modelos.webp)

Guarda la percentuale, non solo la classe vincente. Se il modello indovina ma con poca sicurezza (per esempio, il 44 %), chiedi alla classe perché: tra gli esempi ci sono foto simili a questa, con la stessa luce e la stessa inquadratura?

### Passo 4: Download

Il modello funziona fuori dalla piattaforma e senza connessione.

![Download](../img/guia/it/60-descargas.webp)

| Destinazione | A che cosa serve |
| --- | --- |
| TurboWarp | Estensione con blocchi («classe riconosciuta», «sicurezza»...) e un progetto di esempio |
| App Inventor | Estensione `.aix` e un'app di esempio `.aia` per il telefono |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Progetto Arduino da caricare sulla scheda (solo i modelli che ci stanno; per esempio, MobileNet 96 per le immagini) |
| MicroPython | Modulo Python per ESP32 o Raspberry Pi Pico con MicroPython, che si carica con Thonny (numeri, e testo con *conteggio delle parole* o *parole importanti*) |
| micro:bit V2, CyberPi e kit scolastici | Sperimentali. Programma per la scheda con il modello dentro. Compaiono se l'amministrazione ha installato il loro modulo: vedi [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [kit Arduino](arduino-kit.md) e [kit micro:bit](microbit-kit.md) |
| Libreria Python 3 | Per un programma sul computer o su una Raspberry Pi |
| Pagina web (HTML) | Una pagina che si apre con un doppio clic e prova il modello con la fotocamera, il microfono o la tastiera |

Ogni destinazione ha un pulsante **Istruzioni** con i passi per usarla. I download contengono un `LEEME.md` con un riassunto tecnico del modello.

![Istruzioni di TurboWarp](../img/guia/it/61-descargas-instrucciones.webp)

## 4. Seguire il lavoro della classe

**Pannello** (in alto) riassume i tuoi gruppi. Si aggiorna da solo:

- la coda degli addestramenti dei tuoi progetti, con pausa, ripresa e annullamento;
- i progetti con studenti collegati ora e l'attività recente;
- i progetti senza attività da 14 giorni e quelli che occupano di più.

![Pannello di monitoraggio](../img/guia/it/78-panel-docente.webp)

Da **I miei gruppi** puoi aprire qualsiasi progetto per aiutare o controllare. Vedi i modelli con le loro schede e chi li ha addestrati (*docente* o *studenti*).

![Un progetto aperto dal docente](../img/guia/it/79-proyecto-docente.webp)

### Se dirigi la scuola

Quando il server serve più scuole, ogni scuola ha un account della dirigenza. Con quello vedi anche **La mia scuola** nel menu:

- **Account e progetti**: crei gli account dei docenti della scuola, reimposti la loro password o disattivi il loro account, e vedi tutti i progetti della scuola.
- **Moduli ed esportatori**: puoi disabilitare nella tua scuola algoritmi o download che non volete usare (per esempio, quelli sperimentali). Installarli o toglierli spetta a chi amministra il server.
- **Scadenza e quote**: quanti giorni senza uso aspettano i progetti prima di essere archiviati ed eliminati, e quanto spazio usa la scuola.
- **Copie della scuola**: una copia con i dati della scuola da scaricare e conservare.
- **Registro attività**: chi ha fatto che cosa e quando nella tua scuola.

Il **Pannello** e **I miei gruppi** ti mostrano tutta la scuola. Nessuno di un'altra scuola vede nulla della tua, né tu della loro. Gli studenti entrano come sempre; due scuole possono avere progetti con lo stesso nome.

![La mia scuola, vista della dirigenza](../img/guia/it/81-centro-cuentas.webp)

## 5. Consigli per la classe

- **Comincia dai testi.** Si addestra in pochi secondi e si capisce subito che cos'è un esempio. Poi le immagini; i suoni sono i più difficili.
- **Poche classi e ben distinte** all'inizio: 2 o 3. Poi, aggiungere una classe simile a un'altra è un buon esperimento.
- **Varietà prima della quantità.** Venti foto con sfondi, luci e angolazioni diverse valgono più di cento uguali. Lo stesso per voci e frasi.
- **Una classe «niente» o «sfondo».** Per la fotocamera (il tavolo vuoto) e il microfono (silenzio e rumore della classe), così il modello sa quando non c'è nulla da riconoscere.
- **Provare con ciò che non ha visto.** In *Prove*, usa sempre esempi nuovi o di un'altra persona. La scheda misura già con esempi riservati, ma vedere l'errore in diretta insegna di più.
- **Parlate dei bias.** Se tutte le foto di «gatto» sono di un gatto nero, che cosa succede con un gatto bianco? Se solo una persona registra i comandi vocali, funziona con un'altra?
- **La coda è condivisa.** Con 30 progetti che si addestrano insieme, ognuno aspetta il suo turno. La stima del tempo ne tiene già conto. Per molte immagini, «k vicini» è quasi istantaneo se prima si è addestrato con MobileNet.
- **Privacy.** Evita foto dei volti degli studenti se non sono necessarie. Archivia o elimina i progetti a fine anno; la piattaforma può farlo da sola se chi la amministra attiva la scadenza.

## 6. Domande frequenti

**Gli studenti non ricordano la password del progetto.** Cambiala con l'icona della chiave e dai loro quella nuova.

**La fotocamera o il microfono non funzionano.** L'indirizzo deve cominciare con `https://`. Il browser chiede il permesso la prima volta: se è stato negato, si cambia nel lucchetto della barra degli indirizzi.

**Un addestramento è «in coda» da molto.** Guarda la coda nel **Pannello**: ci sono altri progetti davanti. Se non avanza nulla, avvisa chi amministra il server.

**«Per addestrare servono almeno due classi con 2 esempi».** Una classe vuota o con un solo esempio non conta.

**Il modello indovina molto nella scheda ma sbaglia in Prove.** Di solito manca varietà: gli esempi di prova sono diversi da quelli di addestramento (altra luce, altro sfondo, altra voce). Aggiungi esempi così e addestra di nuovo.

**Non compare il download per la scheda.** Quell'algoritmo non ci sta, oppure il modulo di quella scheda non è installato. Per le schede ESP32, addestra le immagini con *MobileNet 96 px* o con la *rete convoluzionale piccola*, e i suoni con il *riconoscitore di suoni (spettrogramma)* o l'*impronta del suono*. L'Arduino UNO R4 ammette i modelli di numeri e quelli di testo con *conteggio delle parole* o *parole importanti*. Le schede della classe (micro:bit V2 e i kit) hanno il loro algoritmo.

**«Non c'è più spazio nel progetto».** Svuota il cestino del progetto o elimina i modelli che non usi. Puoi anche aumentarne la quota con l'icona del disco.

**Si può usare a casa?** Solo se il server è aperto a internet. Lo decide la scuola (vedi [l'installazione](installation.md#aprire-la-piattaforma-fuori-dalla-scuola-nat-e-https)).
