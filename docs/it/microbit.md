# Registrare dati con micro:bit V2 (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../microbit.md).

Una micro:bit V2 può misurare con i suoi sensori e creare le righe di un progetto di **Numeri (sensori)**. La piattaforma prepara il programma della scheda e tu lo carichi con [MakeCode](https://makecode.microbit.org). Non serve programmare.

![Finestra «Registra con micro:bit»](../img/guia/it/21-microbit-una-placa.webp)

## Con una scheda

1. Crea le classi del progetto (per esempio, *Fermo*, *Camminare* e *Saltare*). Il programma le contiene: se poi le cambi, scaricalo di nuovo.
2. Premi l'icona della scheda, **Registra con micro:bit**, scegli i sensori e premi **Scarica programma**.
3. In makecode.microbit.org, premi **Importa**, **Importa file** e scegli il file `.mkcd`. Poi carica il programma sulla scheda con **Scarica**.
4. Sulla scheda:

   | Pulsante | Che cosa fa |
   | --- | --- |
   | **B** | Cambia classe. Lo schermo ne mostra il numero |
   | **A** | Registra 10 righe, una al secondo. Se sta già registrando, si ferma |
   | **A+B**, due volte di seguito | Cancella tutto ciò che è salvato. La prima volta mostra «?» |

   Il LED dell'angolo lampeggia a ogni riga. Il segno di spunta indica che ha finito, e il teschio, che la memoria è piena.
5. Scollega la scheda e ricollegala. Nell'unità **MICROBIT**, apri **MY_DATA.HTM** e scarica il CSV.
6. Nel progetto, premi **Importa** e scegli il CSV. Ogni riga va nella sua classe.

**Scarica il CSV prima di caricare un altro programma:** caricando un programma si cancellano i dati salvati.

## Con due schede

Una scheda misura e l'altra, collegata al computer, salva. Quella che misura può stare sui vestiti o su un oggetto, e i suoi pulsanti restano liberi per usarli come sensori.

1. Scegli **Due schede** e un gruppo radio diverso per ogni coppia della classe.
2. Scarica i due programmi e carica ognuno sulla sua scheda.
3. Registra con i pulsanti della scheda che salva. Una croce sul suo schermo indica che dall'altra non arriva nulla.
4. Scarica il CSV dalla scheda che salva, come nel caso precedente. Le righe escono anche via USB: in MakeCode, **Mostra dati del dispositivo** e il pulsante per salvare il testo grezzo. Anche quel file `.txt` si può importare.

![Registrare con due micro:bit via radio](../img/guia/it/22-microbit-dos-placas.webp)

## Che cosa misura ogni sensore

Ogni riga riassume un secondo con 50 letture, in numeri interi.

| Sensore | Colonne |
| --- | --- |
| Accelerometro | Per ogni asse: media, variazione, minimo e massimo (`media_x`, `var_x`, `min_x`, `max_x`...). E la forza totale: `fuerza_media` e `fuerza_var`. In millesimi di g: la scheda ferma segna circa 1000 di forza |
| Microfono | `sonido_media` e `sonido_max` (volume, da 0 a 255) e `golpes` (volte in cui il volume sale di colpo). Non riconosce parole: per quello c'è la [parola di attivazione](#la-parola-di-attivazione) |
| Luce | `luz` (da 0 a 255), misurata con lo schermo. Nota solo la luce forte: con la luce normale di una stanza può segnare 0 |
| Temperatura | `temperatura` del processore, in °C. Di solito è un po' più alta di quella dell'aria |
| Bussola | `campo_x`, `campo_y` e `campo_z` (campo magnetico, in µT). La scheda può chiederti di calibrarla: inclinala fino a riempire lo schermo |
| Pulsanti | `boton_a` e `boton_b`: 1 se sono stati premuti durante quel secondo |
| Logo | `logo`: 1 se è stato toccato durante quel secondo |

## Addestrare un modello per la scheda

L'algoritmo **Albero per micro:bit V2** è un modulo sperimentale a parte: l'amministratore lo installa con il suo `.zip` in *Amministrazione > Moduli*. Poi compare in **2. Genera modello** dei progetti di numeri.

- **Un albero** si disegna nella scheda e si può leggere. **Una piccola foresta** unisce 10 alberi che votano e di solito indovina di più con i gesti.
- Il modello usa numeri interi, come la scheda, così entrambi rispondono la stessa cosa.

Prima di imparare controlla le righe, e nella scheda del modello lascia scritto il risultato, in **Controlli**:

| Che cosa guarda | Avvisa | Non prosegue |
| --- | --- | --- |
| Dimensione | Più di 45 KB | Più di 100 KB (il programma vuoto lascia liberi circa 173 KB) |
| Righe per classe | Meno di 20, o una classe con più del triplo di un'altra | Meno di 5 |
| Colonne | Più di 18, o qualcuna che non cambia mai | Se non sono quelle di una micro:bit |
| Valori | | Con decimali o impossibili per il sensore |
| Luogo | Se il modello si basa sulla luce, sulla temperatura o sulla bussola e ci sono altri sensori | |

La dimensione è una stima, regolata con il compilatore ufficiale. Il modello si può usare in **Prove** e scaricare anche per TurboWarp, App Inventor, Python e HTML.

## Portare il modello sulla scheda

L'esportatore **micro:bit V2 (MakeCode)** è un altro modulo sperimentale: l'amministratore lo installa con il suo `.zip` in *Amministrazione > Moduli*. Compare solo nei modelli dell'algoritmo precedente.

1. In **4. Download**, scegli il modello e scarica **micro:bit V2 (MakeCode)**.
2. In makecode.microbit.org, premi **Importa**, **Importa file** e scegli il `.mkcd`. Collega la scheda e premi **Scarica**.
3. Usa la scheda come quando hai registrato le righe. Lo schermo mostra il numero della classe, o «?» se il modello non è sicuro.

![Il progetto aperto in MakeCode](../img/microbit-makecode.png)

La scheda misura un secondo, decide e misura di nuovo, senza computer né internet. I blocchi sono nel gruppo **Il mio modello**:

| Blocco | A che cosa serve |
| --- | --- |
| **quando inizia** una classe | Fare qualcosa quando la scheda comincia a riconoscerla |
| **quando finisce** una classe | Fare qualcosa quando smette di riconoscerla. Dà la **durata** in millisecondi |
| **viene rilevato** con una classe | Usarlo dentro un «se» |
| **classe riconosciuta** e **voti** | Mostrarli, inviarli via radio o salvarli |
| **sicurezza minima** | Con meno voti, la risposta è **non lo so**. Parte da 60 su 100 |
| **cambia classe dopo 2 misure uguali** | Evitare cambi per un singolo secondo. La scheda risponde più lentamente |
| **scrivi ogni misura via USB** | Vedere la classe, la sicurezza e le colonne, e confrontare la risposta con quella di **Prove** |

- «Non lo so» compare quando i voti sono divisi. Davanti a qualcosa che non ha mai visto, il modello può sbagliare con molta sicurezza: registra anche una classe con altre cose.
- Se addestri di nuovo, scarica un'altra volta il progetto. I blocchi che hai aggiunto non si copiano in quello nuovo.
- Se il modello usa il microfono, la scheda sente se stessa quando il programma emette un suono.

### La parola di attivazione

Quando scarichi **micro:bit V2 (MakeCode)** puoi scegliere la **parola di attivazione** «música», in spagnolo. Il progetto contiene allora il blocco **quando sente «música»**, nel gruppo **Parola**. Funziona insieme al tuo modello e senza internet.

- La parola è già addestrata e non si può cambiare con un'altra. Per usare le vostre, vedi [Le vostre parole](#le-vostre-parole).
- **Non sempre indovina.** Nella prova con una scheda ha sentito 18 su 20. Con registrazioni di altre voci ne ha sentite tra 80 e 85 su 100, e ha creduto di sentirla circa una volta per ogni ora di parlato. Non usarla per nulla di importante.
- Se non la sente, abbassa la sicurezza minima o avvicinati alla scheda. Se si attiva da sola, alzala a 80.
- La scheda ascolta tutto il tempo, ma non salva né invia il suono.
- Usa circa un terzo del processore e circa 50 KB. Il primo download è più lento, perché MakeCode deve compilare quella parte via internet.
- Nel simulatore il blocco non fa nulla: bisogna provarlo sulla scheda.

La rete è stata addestrata con [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/), di MLCommons (CC-BY 4.0).

### Le vostre parole

La scheda può ascoltare **da una a tre parole registrate dal gruppo**. Servono altri due moduli sperimentali, che l'amministratore installa in *Amministrazione > Moduli*: **Parole per micro:bit V2** (`audio_palabras`) e **Parole su micro:bit V2 (MakeCode)** (`microbit_palabras`). Il primo ha bisogno di TensorFlow, come gli altri algoritmi con reti.

1. Crea un progetto di **suoni** con una classe per parola e un'altra chiamata **Altre parole**.
2. Nella classe della parola, apri il **Microfono** e premi **Registra parole**. Dilla più volte, con un secondo di silenzio tra una e l'altra. Ogni volta sarà un esempio. Se hai già una registrazione lunga, spunta **Salva ogni parola della registrazione come esempio** prima di caricarla.
3. In **Altre parole**, registra con **Registra** chiacchiere, altre parole e il rumore della classe: mezzo minuto o più.
4. Addestra con **Parole per micro:bit V2** e leggi gli avvisi della scheda.
5. In **4. Download**, scarica **Parole su micro:bit V2 (MakeCode)** e importalo in MakeCode come gli altri.

Che cosa lo fa funzionare:

- **Parole di tre sillabe o più**, che non si somiglino.
- **Che registri chi userà la scheda**, almeno 3 volte. Le voci che non hanno registrato si riconoscono molto peggio.
- **24 registrazioni o più** di ogni parola, cambiando un po' la distanza e il volume.

| Blocco | A che cosa serve |
| --- | --- |
| **quando sente** una parola | Fare qualcosa quando la scheda la riconosce |
| **sicurezza minima** | Parte da 70 su 100. Alzala se scatta da sola e abbassala se non sente la parola |
| **sicurezza di** una parola **ora** | Vedere come cambia mentre parli |

Per misurare come va sulla tua scheda, fai in modo che «quando sente» aggiunga uno a una variabile e mostri il numero. Di' la parola 20 volte e guarda quante ne conta. Poi lascia la scheda 10 minuti in una conversazione senza dirla: tutto ciò che conta sono falsi allarmi.

La rete di partenza e le parole di confronto sono in spagnolo. Con parole in altre lingue possono esserci più falsi allarmi.

Ci sono [cinque attività pronte](activities/microbit/README.md), adattate da quelle di CreateAI, con il loro programma pronto da incollare.

## Consigli

- Scegli solo i sensori necessari. Con meno colonne ci stanno più righe e il modello è più facile da capire.
- Usa sempre gli stessi sensori in un progetto: tutte le righe devono avere le stesse colonne.
- La piattaforma scarta le righe ripetute. Con sensori che cambiano poco, come la sola temperatura, ne resteranno poche.
- Registra ogni classe più volte, con persone diverse e la scheda posizionata allo stesso modo.
- La micro:bit V1 non va bene: non ha il registro dei dati, il microfono né il logo tattile.

## Un tuo CSV con colonna «clase»

**Importa** accetta qualsiasi CSV con intestazione e una colonna chiamata `clase` (o `class`, `classe`, `Klasse`, `klasea`, `etiqueta` o `label`) in qualunque posizione. Le classi che non esistono vengono create.
