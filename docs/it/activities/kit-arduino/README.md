# Attività con il kit Arduino UNO R4 WiFi (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../../actividades/kit-arduino/README.md).

Quattro attività per il kit scolastico. La scheda misura con i moduli del kit, la piattaforma addestra il modello e la scheda lo usa da sola, senza computer né internet.

| Attività | Sensori | Classi | Livello | Lezioni | Situazione del kit |
| --- | --- | --- | --- | --- | --- |
| [1. Il cubo che si riconosce](1-cube.md) | Accelerometro | Da Faccia 1 a Faccia 6, Agitare | 12-15 anni | 2-3 | 6, El cubo inteligente |
| [2. Com'è l'aula?](2-classroom.md) | Luce e suono per altezza | Vuota, In silenzio, In gruppi, Intervallo | 13-16 anni | 2-3 | 2, Medidor de luz del aula |
| [3. Sta bene la macchina?](3-machine.md) | Accelerometro e suono per altezza | Ferma, Normale, Sbilanciata | 15-18 anni | 3 | Nuova |
| [4. Che cosa suona?](4-sounds.md) | Suono per altezza | Battito, Fischietto, Voce, Silenzio, Rumore di classe | 14-18 anni | 2-3 | Nuova |

Comincia dalla 1: usa un solo sensore e si verifica a occhio nudo.

Le situazioni del kit sono quelle della pagina [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html), in spagnolo. Lì gli studenti scrivono le regole; qui le impara un modello. Confrontare le due soluzioni è la domanda migliore di ogni attività.

**Serve:** per gruppo, il kit, un cavo USB per dati e un computer con l'IDE di Arduino e Chrome o Edge. Per usare la scheda senza cavo, una batteria USB. L'amministrazione deve aver installato i moduli «Albero per il kit Arduino» e «Kit Arduino UNO R4 WiFi» (vedi la [guida del kit](../../arduino-kit.md)).

## Passi comuni

1. **Crea il progetto** di tipo **Numeri (sensori)** e le classi, con i nomi e nell'ordine dell'attività. Il programma li usa.
2. **Scaricare il registratore** con **Registra con il kit Arduino**: spunta solo i sensori dell'attività, e il potenziometro, il pulsante e lo schermo se li hai.
3. **Connetti** ogni modulo come dice `conexiones.html`, con la scheda senza corrente, e caricare il programma.
4. **Controllare i sensori** nel grafico di `lector.html`: se ne muovi o copri uno, deve cambiare.
5. **Registra.** Scegli la classe e registra: sono 10 righe, una al secondo. Fai almeno **3 serie per classe** e cambia qualcosa in ognuna.
6. **Importare.** Salva il CSV nel lettore e importalo nel progetto. Le righe ripetute si scartano.
7. **Registrare le righe di prova.** Premi **Cancella la scheda** e registra **1 serie in più per classe**, meglio con un'altra persona. Salva questo secondo CSV, ma **non importarlo**.
8. **Addestrare** con **Albero per il kit Arduino**, una volta con un albero e una con la foresta.
9. **Misurare le risposte giuste.** In **3. Prove**, scegli un modello, spunta **Confronta con un altro modello** e carica il secondo CSV. Compare una tabella con le risposte giuste di ogni classe.
10. **Guardare come decide** nella scheda del modello: su quale misura fa la prima domanda?
11. **Portarlo sulla scheda.** In **4. Download**, scarica **Kit scolastico Arduino (UNO R4 WiFi)**. In «la tua parte» del programma, sostituisci `alEmpezar` e `enCadaMedida` con quelle dell'attività. Non toccare il resto.

Se l'IDE dice che un nome come `CLASE_AGITARE` non esiste, la classe del progetto si chiama in un altro modo. I nomi giusti sono nella riga `enum` del programma, senza accenti né spazi.

**Se il modello sbaglia,** guarda quali classi confonde e registra altre righe di quelle. Poi addestra e riporta il modello sulla scheda.

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Dati | 25 righe diverse o più per classe, con situazioni varie | Poche righe o quasi uguali |
| Prova | Misura con righe che il modello non ha visto e spiega gli errori | Guarda solo la percentuale della scheda |
| Programma | Funziona sulla scheda e ha una modifica propria | Usa il programma senza modifiche |
| Riflessione | Confronta il modello con una regola «se... allora» e dice quando conviene ciascuno | Dice che sbaglia, senza spiegare perché |
