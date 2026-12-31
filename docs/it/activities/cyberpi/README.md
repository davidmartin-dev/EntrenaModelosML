# Attività con CyberPi (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/cyberpi/README.md).

Quattro attività per la CyberPi di Makeblock. La scheda raccoglie i dati, la piattaforma addestra il modello e la scheda lo usa da sola, senza computer né internet. Ogni attività ha il programma con i blocchi e in Python: scegline uno.

| Attività | Materiale | Classi | Livello | Lezioni |
| --- | --- | --- | --- | --- |
| [1. Timer di esercizio](1-exercise-timer.md) | Solo la scheda | Esercizio, Riposo | 12-14 anni | 2 |
| [2. La scatola sorvegliata](2-guarded-box.md) | Distanza e luce | Chiusa, Aperta, Mano dentro | 12-15 anni | 2 |
| [3. Annaffio la pianta?](3-watering.md) | Umidità del suolo e luce | Annaffiare, Aspettare, Non annaffiare | 13-16 anni | 2-3 |
| [4. Comandi con un oggetto colorato](4-colour-commands.md) | Smart Camera | Sinistra, Destra, Vicino, Niente | 14-18 anni | 3 |

Comincia dalla 1, che non ha bisogno di moduli. La 4 **non è stata provata con una Smart Camera reale**: provala tu prima di portarla in classe.

**Hai altri sensori?** Cambia quelli dell'attività. Il programma di registrazione e il modello si adattano da soli a quelli che scegli. Usane uno che cambi chiaramente tra una classe e l'altra.

**Serve:** per gruppo, una CyberPi con cavo USB, i moduli dell'attività e un computer con Chrome o Edge e internet per aprire mBlock. Per usare la scheda senza cavo, una batteria. L'amministrazione deve aver installato il modulo «CyberPi (mBlock)» (vedi la [guida di CyberPi](../../cyberpi.md)).

**Per programmare con i blocchi**, i docenti installano prima l'estensione con un account Makeblock (vedi [Con i blocchi](../../cyberpi.md#con-i-blocchi)). Finché non è pubblicata, funziona solo con l'account che l'ha installata. Con Python non serve nessun account per aprire il progetto.

## Passi comuni

1. **Crea il progetto** di tipo **Numeri (sensori)** e le classi, con i nomi esatti della scheda di attività. Il programma li usa.
2. **Scaricare il registratore** con **Registra con CyberPi**: spunta solo i sensori dell'attività. Scarica anche `lector.html`.
3. **Caricare il registratore** da ide.mblock.cc, in modalità **Carica**. Scollega la scheda in mBlock, senza togliere il cavo, e collegala in `lector.html`.
4. **Controllare i sensori** sullo schermo. Un sensore non collegato segna 0: toccalo o coprilo e guarda se cambia.
5. **Registra.** Scegli la classe con il joystick e premi **B**: registra 10 righe, una al secondo. Fai almeno **3 serie per classe**, e cambia qualcosa in ognuna. Le righe ripetute si scartano quando si importa.
6. **Importare.** Salva il CSV nel lettore e importalo nel progetto.
7. **Registrare le righe di prova.** Scollega il cavo e ricollegalo perché la scheda riparta da zero, ricarica la pagina del lettore, collega e registra **1 serie in più per classe**, meglio con un'altra persona. Salva questo secondo CSV, ma **non importarlo**.
8. **Addestrare** con **Albero di decisione** e con **Foresta casuale**.
9. **Misurare le risposte giuste.** In **3. Prove**, scegli un modello, spunta **Confronta con un altro modello** e carica il secondo CSV. Compare una tabella con le risposte giuste di ogni classe.
10. **Portarlo sulla scheda.** In **4. Download**, cerca **CyberPi (mBlock)** e scegli **Python** o **Blocchi**.
    - **Python:** apri il `.mblock` e sostituisci `al_empezar` e `en_cada_medida` con quelle dell'attività. Non toccare il resto.
    - **Blocchi:** apri mBlock con l'estensione, monta il programma dell'attività e incolla il testo di `modello.txt` in **usa il modello**.

Se la scheda mostra bene la classe ma il tuo programma non fa nulla, guarda come hai scritto il nome. In Python va senza accenti, come appare sullo schermo.

**Se il modello sbaglia,** guarda quali classi confonde e registra altre righe di quelle. Poi addestra e riporta il modello sulla scheda.

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Dati | 25 righe diverse o più per classe, con situazioni varie | Poche righe o quasi uguali |
| Prova | Misura con righe che il modello non ha visto e spiega gli errori | Guarda solo la percentuale della scheda |
| Programma | Funziona sulla scheda e ha una modifica propria | Usa il programma senza modifiche |
| Riflessione | Spiega che cosa non può riconoscere il modello e perché | Dice che sbaglia, senza spiegare perché |
