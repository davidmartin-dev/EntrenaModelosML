# Attività 4. Che cosa sto facendo? Un rilevatore di movimenti

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../actividades/04-movimientos-sensores.md).

**Livello:** 14-18 anni · **Durata:** 3 lezioni da 50 minuti · **Gruppi:** da 3 · **Tipo di progetto:** numeri (sensori)

Ogni gruppo misura con un accelerometro come si muove una persona (ferma, che cammina, che corre o che salta), addestra un albero di decisione che lo riconosce e lo porta sulla scheda, che dice in diretta quale movimento sta vedendo. A differenza delle immagini o dei suoni, qui i dati sono **numeri che gli studenti stessi decidono di misurare**: che cosa riassumere di ogni secondo fa parte del problema.

## Obiettivi

- Capire che un modello impara da misure, e che scegliere che cosa misurare (le *colonne*) conta quanto l'algoritmo.
- Leggere un albero di decisione: quale domanda fa a ogni passo e perché.
- Collegare l'importanza di ogni colonna a ciò che succede fisicamente.
- Portare un modello su un microcontrollore e provarlo con dati reali.

## Preparazione

- Un progetto di tipo **Numeri (sensori)** per gruppo.
- Per gruppo: una scheda **ESP32** (o Raspberry Pi Pico) con **MicroPython**, un accelerometro **MPU6050**, cavetti, un cavo USB e una batteria USB o un cavo lungo. Un computer con [Thonny](https://thonny.org).
- Il programma di misura [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Scrive ogni secondo una riga con 5 numeri: la media di ogni asse (`media_x`, `media_y`, `media_z`), quanto varia l'accelerazione (`variacion`) e il suo valore più alto (`pico`).
- **Senza schede:** l'insieme [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) ha 40 righe per classe con le stesse colonne. Sono dati **simulati**: servono per fare le lezioni 1 e 2, ma non per trarre conclusioni sui movimenti reali. Si importano trascinando i quattro `.csv` nell'editor, uno in ogni classe.

Collegamenti dell'MPU6050: VCC a 3V3, GND a GND, SDA al pin 21 e SCL al 22 dell'ESP32 (sulla Pico, SDA al GP0 e SCL al GP1, cambiando la riga `I2C_BUS` di `medir.py`).

Istruzioni per il progetto (copiare e incollare):

```markdown
## Sfida: che cosa sto facendo?

Crea quattro classi: **fermo**, **camminare**, **correre** e **saltare**.

1. Fissa la scheda alla vita, sempre allo stesso modo (stessa posizione e orientamento).
2. Con `medir.py` in Thonny, misura **almeno 30 secondi di ogni movimento**. Ogni secondo è una riga.
3. Incolla le righe nella loro classe. La prima riga della console contiene i nomi delle colonne: inseriscili con *Cambia i nomi delle colonne*.
4. Addestra con *Albero di decisione* e guarda l'albero nella scheda del modello. Annota quale domanda fa per prima.
5. Scaricalo per **MicroPython** e fai in modo che la scheda dica in diretta che cosa stai facendo.
```

## Lezione 1: misurare

1. **(10 min) Avvio.** Chiedi: come fa un orologio sportivo a sapere che stai correndo? Disegna alla lavagna ciò che misurerebbe un accelerometro da fermi (la gravità, 9,8 m/s², verso il basso) e saltando (grandi salite e discese). Presenta le cinque colonne: non si salva ogni misura, ma un **riassunto di ogni secondo**.
2. **(10 min) Montaggio.** Ogni gruppo collega l'MPU6050, apre `medir.py` in Thonny e lo esegue con la scheda ferma sul tavolo. Deve uscire `media_z` vicino a 9,8 (o a -9,8, secondo com'è messo il sensore) e una `variacion` piccola.
3. **(20 min) Misurare.** Una persona del gruppo porta la scheda fissata alla vita; un'altra controlla Thonny; la terza annota che cosa si misura e quando. Per ogni movimento: eseguire, muoversi 30-40 secondi, fermarsi, copiare le righe e incollarle nella loro classe. Scartate le prime e le ultime righe, quando non ci si muoveva ancora.
4. **(10 min) Primo sguardo.** Nell'editor, confrontate le righe di *fermo* e di *saltare*. Quale colonna cambia di più? Scrivete una previsione: «il modello userà soprattutto la colonna...».

## Lezione 2: addestrare e capire

1. **(10 min) Addestrare.** In **2. Genera modello**, con *Albero di decisione*. Ci mette un secondo. Aprite la scheda.
2. **(15 min) Leggere l'albero.** La scheda disegna l'albero: ogni riquadro è una domanda del tipo «variacion ≤ 1,2?». Percorretelo con una riga di ogni classe. Domande:
   - Quale domanda fa per prima? Coincide con la vostra previsione?
   - Che cosa dice l'**importanza di ogni colonna**? Ce n'è qualcuna con lo 0 %? Perché non aiuta?
3. **(10 min) Confrontare algoritmi.** Addestrate anche *Foresta casuale* e *Vicini più prossimi*. Confrontate le risposte giuste e la matrice di confusione. Quali due movimenti si confondono di più? Ha senso fisicamente?
4. **(15 min) Provare.** In **3. Prove**, scrivete righe inventate: che cosa serve perché il modello dica *correre*? Provate anche righe misurate di nuovo con la scheda (se sono più di una, si prova ciascuna).

## Lezione 3: il rilevatore sulla scheda

1. **(15 min) Scaricare.** In **4. Download → MicroPython**, scaricate il .zip e seguite le **Istruzioni**: copiare sulla scheda con Thonny il modulo del modello e `main.py`. Copiate anche `medir.py`.
2. **(10 min) Sensori in diretta.** In `main.py`, cambiate la riga `leer_sensores = None` con:

   ```python
   from medir import leer_sensores
   ```

   Così `main.py` usa la stessa funzione che ha misurato i dati: le righe si calcolano allo stesso modo quando impara e quando riconosce. Eseguite `main.py`: ogni secondo scrive il movimento e la sua confidenza.
3. **(15 min) Metterlo alla prova.** Con la scheda alla vita (e la batteria USB, se c'è), ogni gruppo prova i quattro movimenti e altri che non ha misurato: salire le scale, sedersi, ballare. Che cosa dice? Con quale confidenza?
4. **(10 min) Discussione.**
   - Se mettete la scheda al contrario o in tasca, indovina ancora? Perché?
   - Il modello di un gruppo funziona con la persona di un altro gruppo?
   - Quale colonna aggiungereste per distinguere *salire le scale* da *camminare*?
   - Un orologio sportivo fa proprio questo. Quali dati su di te sta salvando?

## Per andare oltre

- Aggiungere una classe nuova (*scale*, *bici*) e misurarla.
- Cambiare il riassunto: misurare 2 secondi invece di 1 (`MEDIDAS = 100`), o aggiungere una colonna (per esempio, il valore più basso). Bisogna misurare di nuovo tutto, perché le colonne cambiano.
- Accendere un LED o muovere un servo secondo il movimento riconosciuto.
- Con Arduino invece di MicroPython: la destinazione **ESP32-S3** con l'ingresso «I sensori della scheda» genera `sensores.h`, con una funzione `leerSensores()` da completare con lo stesso calcolo.

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Dati | 4 classi con 30 o più righe, misurate sempre allo stesso modo | Poche righe o scheda in posizioni diverse |
| Comprensione | Spiega le domande dell'albero e l'importanza delle colonne | Legge la percentuale di risposte giuste senza interpretarla |
| Confronto | Confronta algoritmi con la matrice di confusione | Prova un solo algoritmo |
| Scheda | Il rilevatore funziona in diretta con la scheda | Prova solo sul web |
| Riflessione | Collega gli errori alla fisica e a come si è misurato | Non spiega gli errori |
