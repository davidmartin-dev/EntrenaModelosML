# Attività 3. Un robot che obbedisce alla voce

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../actividades/03-ordenes-voz.md).

**Livello:** 15-18 anni · **Durata:** 3 o 4 lezioni da 50 minuti · **Gruppi:** squadre da 3 · **Tipo di progetto:** suoni

Ogni squadra addestra un modello che riconosce quattro comandi vocali e il silenzio, e lo usa per muovere un personaggio di TurboWarp o, con più tempo, una scheda ESP32-S3 con microfono. È la più impegnativa delle prime tre: i suoni variano molto (voci, distanza, rumore) e la classe «sfondo» è indispensabile.

## Obiettivi

- Raccogliere dati audio rappresentativi: varie voci, distanze e rumore di fondo.
- Confrontare algoritmi (impronta MFCC e rete con spettrogramma) per risposte giuste, dimensione e velocità.
- Usare il modello in un sistema che agisce: soglia di confidenza e riconoscimento continuo.

## Preparazione

- Un progetto di suoni per squadra.
- Computer con microfono (o cuffie con microfono). L'indirizzo deve cominciare con `https://`.
- Per l'opzione con la scheda: una ESP32-S3 con microfono (per esempio, XIAO ESP32S3 Sense) e l'IDE di Arduino con il core ESP32 installato. Le istruzioni di **Download** dicono che cosa serve.
- Facoltativo: l'insieme `ejemplos/` *audio_ordenes* (240 registrazioni in inglese di Speech Commands) per confrontare con un insieme grande.

Istruzioni per il progetto (copiare e incollare):

```markdown
## Sfida: comandi vocali

Classi: **avanti**, **indietro**, **sinistra**, **destra** e **sfondo**.

1. Registra ogni comando **20 volte** o più con il **Microfono**: ogni secondo è un esempio, quindi di' il comando una volta al secondo.
2. Devono registrare **tutte le persone della squadra**, a distanze diverse.
3. In **sfondo**, registra 30 secondi di silenzio, di rumore della classe e di gente che parla d'altro.
4. Addestra con *Impronta del suono* e con *Riconoscitore di suoni (spettrogramma)*, e confronta.
```

## Lezione 1: registrare

1. **(10 min) Avvio.** Ascoltate la stessa parola detta da tre persone. Suona uguale? Che cosa cambia? Spiega che il modello non riceve la parola, ma un secondo di suono, che la piattaforma trasforma in una specie di immagine del suono (spettrogramma).
2. **(30 min) Registrazione.** A turno, in un angolo tranquillo e poi nell'aula normale. Ogni secondo registrato è un esempio: conviene dire il comando al centro di ogni secondo. Ascoltate alcuni esempi e mandate nel cestino quelli tagliati.
3. **(10 min) Sfondo.** Registra la classe **sfondo**. Senza, il robot si muoverà con qualsiasi rumore.

## Lezione 2: addestrare e confrontare

1. **(15 min) Due modelli.** Addestrate *Impronta del suono (MFCC + alberi)* e *Riconoscitore di suoni (spettrogramma)*. Guardate nelle schede le risposte giuste, la dimensione e il tempo di addestramento.
2. **(20 min) Prove.** In **3. Prove**, *Confronta con un altro modello* e microfono in continuo. Fate provare qualcuno di un'altra squadra: capisce la sua voce?
3. **(15 min) Migliorare.** Registrate ciò che sbaglia (altra voce, più lontano, più rumore) e addestrate di nuovo.

## Lezione 3 (e 4): un robot che obbedisce

**Opzione A, TurboWarp.** In **4. Download → TurboWarp**, caricate l'estensione e programmate:

- `ascolta di continuo [accendi]` quando si clicca sulla bandiera verde;
- `quando viene riconosciuta [sinistra]` → girare e muoversi; lo stesso con gli altri comandi;
- ignorare i comandi con `confidenza di [classe riconosciuta]` minore di 70, così il rumore non muove il personaggio.

**Opzione B, scheda ESP32-S3.** In **4. Download → ESP32-S3**, scegliete la vostra scheda e *Il microfono della scheda*. Aprite il progetto nell'IDE di Arduino seguendo il `LEEME.md` (impostazioni della scheda, PSRAM e partizioni) e caricatelo. Il monitor seriale mostra il comando riconosciuto e la sua confidenza. Sfida: accendere un LED diverso per ogni comando, o muovere due servo o un'auto robot.

**(15 min) Discussione:**

- Quale algoritmo ha funzionato meglio con voci nuove? E sulla scheda, quale ci sta e quale risponde prima?
- Che cosa succedeva prima di avere una buona classe «sfondo»?
- Che rischi ha un assistente vocale che ascolta sempre? Dove sono le registrazioni di questa piattaforma? (Sul server della scuola, non su internet.)

## Per andare oltre

- Usare *YAMNet* (più preciso, ma non sta sulla scheda) e discutere l'equilibrio tra precisione e dimensione.
- Misurare sulla scheda quanto dura ogni riconoscimento.
- Aggiungere una parola di attivazione («robot») come classe a parte, e fare in modo che il robot obbedisca solo dopo averla sentita.

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Dati audio | Varie voci e distanze, classe «sfondo» completa | Una sola voce o senza «sfondo» |
| Confronto | Confronta due algoritmi con i dati (risposte giuste, dimensione, tempo) | Sceglie senza confrontare |
| Prova con altre persone | Prova con voci altrui e migliora | Prova solo con la propria voce |
| Sistema | Usa la soglia di confidenza e risponde bene in classe | Si attiva con qualsiasi rumore |
| Riflessione | Parla di privacy e dei limiti del modello | Non fa collegamenti con usi reali |
