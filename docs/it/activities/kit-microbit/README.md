# Attività con il kit micro:bit V2 (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-microbit/README.md).

Cinque attività per il kit scolastico. La scheda misura con i moduli del kit e con i propri sensori, la piattaforma addestra il modello e la scheda muove da sola le uscite del kit, senza computer né internet.

| Attività | Sensori | Classi | Livello | Lezioni | Situazione del kit |
| --- | --- | --- | --- | --- | --- |
| [1. Il vaso che avvisa](1-plant-pot.md) | Umidità della terra e luce LDR | Bene, Serve acqua, Troppo sole | 12-15 anni | 2-3 | 6, La maceta inteligente |
| [2. La scatola che sente chi la tocca](2-box.md) | Accelerometro, vibrazione e luce LDR | A riposo, La muovono, La colpiscono, Aperta | 12-15 anni | 2-3 | 5, Alarma para una caja secreta |
| [3. Parcheggiare meglio](3-parking.md) | Ultrasuoni | Fermo, Arriva piano, Arriva veloce, Si allontana | 13-16 anni | 2 | 9, Aparcar con el oído |
| [4. Gesti con il joystick](4-joystick.md) | Joystick | Fermo, Cerchio, Zigzag, Scossa | 12-16 anni | 2 | 10, Atrapa la moneda |
| [5. Suoni dell'aula](5-sounds.md) | Microfono della scheda, per altezza | Battito, Fischietto, Voce, Silenzio, Rumore di classe | 14-18 anni | 2-3 | Nuova |

Comincia dalla 4, che ha bisogno di un solo modulo e si registra in pochi minuti. Per la 5 basta la scheda, anche se la striscia di led la rende più vistosa.

Le situazioni del kit sono quelle della pagina [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html), in spagnolo e pensate per gli 11-12 anni. Lì gli studenti scrivono le regole; qui le impara un modello, e per questo queste attività sono per i 12-18 anni. Confrontare le due soluzioni è la domanda migliore di ogni attività.

**Serve:** per gruppo, il kit con le pile della scheda di espansione, un cavo USB per dati e un computer con Chrome o Edge e internet per aprire MakeCode. L'amministrazione deve aver installato i moduli «Albero per il kit micro:bit» e «Kit micro:bit V2» (vedi la [guida del kit](../../microbit-kit.md)).

## Passi comuni

1. **Crea il progetto** di tipo **Numeri (sensori)** e le classi, con i nomi esatti della scheda di attività. Il programma li usa.
2. **Scaricare il registratore** con **Registra con il kit micro:bit**: spunta solo i sensori dell'attività.
3. **Connetti** ogni modulo come dice `conexiones.html`, con la scheda di espansione spenta e senza il cavo USB. Poi accendi le pile, importa il `.mkcd` in MakeCode, scaricalo sulla scheda e chiudi quella scheda del browser.
4. **Controllare i sensori** nel grafico di `lector.html`: se ne usi uno, deve cambiare.
5. **Registra.** Scegli la classe con **B** e premi **A**, o fallo dal lettore: registra 10 righe, una al secondo. Fai almeno **3 serie per classe** e cambia qualcosa in ognuna.
6. **Importare.** Salva il CSV nel lettore e importalo nel progetto. Le righe ripetute si scartano.
7. **Registrare le righe di prova.** Premi **Cancella la scheda** e registra **1 serie in più per classe**, meglio con un'altra persona. Salva questo secondo CSV, ma **non importarlo**.
8. **Addestrare** con **Albero per il kit micro:bit**, una volta con un albero e una con la foresta.
9. **Misurare le risposte giuste.** In **3. Prove**, scegli un modello, spunta **Confronta con un altro modello** e carica il secondo CSV. Compare una tabella con le risposte giuste di ogni classe.
10. **Guardare come decide** nella scheda del modello: su quale misura fa la prima domanda?
11. **Portarlo sulla scheda.** In **4. Download**, scarica **Kit scolastico micro:bit (V2, MakeCode)** e importa il suo `.mkcd`. Il suo foglio `conexiones.html` dice dove va ogni uscita. Premi **A** sulla scheda per provarle.
12. **Inserire il programma.** In MakeCode, premi **JavaScript**, cancella tutto ciò che c'è in `main.ts`, incolla il programma dell'attività e torna a **Blocchi**. Premi **Scarica** per caricarlo sulla scheda.

Se MakeCode segna in rosso un nome come `ClaseML.Fermo`, la classe del progetto si chiama in un altro modo. Scrivi `ClaseML.` e scegli il nome giusto dall'elenco. Gli accenti e gli spazi spariscono: «Serve acqua» è `ClaseML.ServeAcqua`.

**Se il modello sbaglia,** guarda quali classi confonde e registra altre righe di quelle. Poi addestra, scarica e incolla di nuovo il programma.

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Dati | 25 righe diverse o più per classe, con situazioni varie | Poche righe o quasi uguali |
| Prova | Misura con righe che il modello non ha visto e spiega gli errori | Guarda solo la percentuale della scheda |
| Programma | Funziona sulla scheda e ha una modifica propria | Usa il programma senza modifiche |
| Riflessione | Confronta il modello con una regola «se... allora» e dice quando conviene ciascuno | Dice che sbaglia, senza spiegare perché |
