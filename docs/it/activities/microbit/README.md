# Attività con micro:bit V2 (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/microbit/README.md).

Cinque attività adattate dai [progetti con CreateAI](https://microbit.org/projects/make-it-code-it/) della Fondazione Micro:bit. La scheda raccoglie i dati, la piattaforma addestra il modello e la scheda lo usa da sola, senza computer né internet.

| Attività | Sensori | Classi | Livello | Lezioni |
| --- | --- | --- | --- | --- |
| [1. Timer di esercizio](1-exercise-timer.md) | Accelerometro | Esercizio, Senza esercizio | 12-14 anni | 2 |
| [2. Timer di attività](2-activity-timer.md) | Accelerometro | Camminare, Saltare, Fermo | 12-15 anni | 2 |
| [3. L'amico cantastorie](3-storytelling-friend.md) | Accelerometro | Saltare, Rotolare, Dormire | 12-14 anni | 2-3 |
| [4. Interruttore della luce](4-light-switch.md) | Accelerometro e microfono | Battito, Saluto, Fermo | 13-16 anni | 2-3 |
| [5. Diario sportivo](5-sports-logger.md) | Accelerometro | Fermo, Camminare, Correre | 14-18 anni | 3 |

Comincia dalla 1: ha solo due classi e si verifica con un cronometro. La 4 è la più difficile, perché i gesti sono brevi.

**Serve:** per gruppo, una micro:bit V2 con cavo USB, portabatterie e un cinturino o un elastico, e un computer con internet per aprire MakeCode. L'amministratore deve aver installato i moduli «Albero per micro:bit V2» e «micro:bit V2 (MakeCode)» (vedi la [guida di micro:bit](../../microbit.md)).

## Passi comuni

1. **Crea il progetto** di tipo **Numeri (sensori)** e le classi, con i nomi esatti della scheda di attività. Il programma li usa.
2. **Scaricare il programma di registrazione** con **Registra con micro:bit**: una scheda e solo i sensori indicati nell'attività. Importarlo in MakeCode e caricarlo sulla scheda.
3. **Registra.** Metti la scheda, scegli la classe con **B** e premi **A**: registra 10 righe, una al secondo. Fai almeno **3 serie per classe**. Comincia il movimento prima di premere A, o chiedi a un'altra persona di premere.
4. **Trasferire le righe.** Collega la scheda, scarica il CSV da **MY_DATA.HTM** e importalo nel progetto. Conserva il file.
5. **Registrare le righe di prova.** Cancella ciò che è salvato (**A+B** due volte) e registra **1 serie in più per classe**, meglio con un'altra persona. Scarica questo secondo CSV, ma **non importarlo**.
6. **Addestrare** con **Albero per micro:bit V2**, una volta con un albero e una con la piccola foresta. Leggi i **Controlli** nella scheda del modello.
7. **Misurare le risposte giuste.** In **3. Prove**, scegli il modello, spunta **Confronta con un altro modello** e carica il secondo CSV con **Prova un file .csv**. Compare una tabella con le risposte giuste di ogni classe e, sotto, le righe sbagliate.
8. **Portarlo sulla scheda.** In **4. Download**, scarica **micro:bit V2 (MakeCode)** e importalo in MakeCode.
9. **Inserire il programma.** In MakeCode, premi **JavaScript**, cancella tutto ciò che c'è in `main.ts`, incolla il programma dell'attività e torna a **Blocchi**. Premi **Scarica** per caricarlo sulla scheda.

Se MakeCode segna in rosso un nome come `ClaseML.Saltare`, la classe del progetto si chiama in un altro modo. Scrivi `ClaseML.` e scegli il nome giusto dall'elenco. Gli accenti e gli spazi spariscono: «Senza esercizio» è `ClaseML.SenzaEsercizio`.

**Se il modello sbaglia,** guarda quali classi confonde, cancella le righe registrate male e registrane altre di quelle classi. Poi addestra, scarica e incolla di nuovo il programma.

## Confronto con CreateAI

[micro:bit CreateAI](https://createai.microbit.org) fa la stessa cosa con una rete neurale e solo con l'accelerometro. Confrontare i due strumenti è una buona attività finale, e aiuta a migliorare questa piattaforma.

CreateAI ha bisogno di Chrome o Edge, e di [una scheda con Bluetooth o di due schede senza](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Usa in entrambi le stesse classi, la stessa persona, la stessa posizione della scheda e lo stesso numero di secondi registrati.
2. Addestra in entrambi e carica ogni modello sulla scheda, uno dopo l'altro.
3. Scrivi un elenco disordinato con 10 ripetizioni di ogni classe. Una persona lo legge, un'altra fa il movimento per 3 secondi e un'altra annota ciò che risponde la scheda.
4. Ripeti lo stesso elenco con l'altro modello.

| Classe | Risposte giuste con EntrenaModelosML | «Non lo so» | Risposte giuste con CreateAI | Senza risposta |
| --- | --- | --- | --- | --- |
| | su 10 | | su 10 | |
| | su 10 | | su 10 | |
| | su 10 | | su 10 | |

Con 10 ripetizioni, una differenza di una o due risposte può essere un caso.

Per la discussione: quale risponde prima? Quale spiega perché decide? Dove restano i dati in ciascuno?

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Dati | 30 righe o più per classe, varie e con la scheda sempre messa allo stesso modo | Poche righe o tutte uguali |
| Prova | Misura con righe che il modello non ha visto e spiega gli errori | Guarda solo la percentuale della scheda |
| Programma | Funziona sulla scheda e ha una modifica propria | Usa il programma senza modifiche |
| Riflessione | Spiega che cosa non può riconoscere il modello e perché | Dice che sbaglia, senza spiegare perché |
