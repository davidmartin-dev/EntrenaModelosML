# Attività 1. Un assistente che capisce

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../actividades/01-asistente-texto.md).

**Livello:** 12-14 anni · **Durata:** 2 lezioni da 50 minuti · **Gruppi:** coppie · **Tipo di progetto:** testi

Gli studenti addestrano un modello che riconosce l'intenzione di una frase (salutare, congedarsi, chiedere aiuto o ringraziare). Poi programmano in TurboWarp un personaggio che risponde secondo ciò che gli si scrive.

## Obiettivi

- Capire che un modello impara da esempi e che sbaglia con ciò che non ha visto.
- Distinguere addestrare, provare e usare un modello.
- Usare la confidenza di un modello per decidere in un programma.

## Preparazione

- Un progetto di testi per coppia. Creali tu o distribuisci il codice del gruppo.
- Computer con browser e accesso a [TurboWarp](https://turbowarp.org) (funziona anche la versione desktop, senza connessione).
- Facoltativo: l'insieme `ejemplos/texto_asistente` (30 frasi in spagnolo per classe), per confrontare alla fine con un insieme «esterno».

Istruzioni per il progetto (copiare e incollare):

```markdown
## Sfida: un assistente che capisce

Crea quattro classi: **salutare**, **congedarsi**, **chiedere_aiuto** e **ringraziare**.

1. Scrivi almeno **15 frasi diverse** in ogni classe. Inventa: formali, informali, corte, lunghe, con errori...
2. Addestra con *Conteggio delle parole* e prova con frasi nuove in **3. Prove**.
3. Annota tre frasi in cui sbaglia.
4. Scaricalo per **TurboWarp** e fai rispondere il tuo personaggio.
```

## Lezione 1: dati, addestramento e prove

1. **(10 min) Avvio.** Chiedi alla classe come farebbe un computer a sapere che «ehi, come va!» è un saluto. Raccogli idee: un elenco di parole? E se scrivo «salve»? Presenta l'idea di imparare da esempi.
2. **(20 min) Dati.** Ogni coppia entra nel suo progetto, crea le quattro classi e scrive le frasi. Insisti sulla varietà.
3. **(10 min) Addestrare.** In **2. Genera modello**, con *Conta le parole (Naive Bayes)*. Ci mette qualche secondo. Aprite la scheda: che percentuale di risposte giuste esce? Quali classi confonde?
4. **(10 min) Provare.** In **3. Prove**, attivando «prova mentre scrivi». Ogni coppia cerca frasi che ingannino il modello e le annota.

## Lezione 2: migliorare e usare

1. **(10 min) Migliorare.** Aggiungete esempi simili alle frasi sbagliate e addestrate di nuovo. Confrontate il modello nuovo con il precedente in **Prove** (*Confronta con un altro modello*).
2. **(25 min) TurboWarp.** In **4. Download → TurboWarp**, scaricate il .zip e seguite le **Istruzioni**: aprire il progetto di esempio (`File → Carica dal tuo computer`, accettando l'estensione **senza sandbox**) o caricare l'estensione in un progetto proprio (pulsante delle estensioni → **Estensione personalizzata** → scheda **File**). Sfide:
   - Il personaggio chiede con «chiedi e attendi», riconosce la `risposta` con `riconosci il testo [risposta]` e dice una cosa diversa secondo la `classe riconosciuta`.
   - Se la `confidenza di [classe riconosciuta]` è minore di 60, dice «Non ti ho capito».
3. **(15 min) Discussione.** Domande:
   - Quali frasi ingannavano il modello? Perché secondo voi sbagliava?
   - Se tutte le frasi di «salutare» le scrive la stessa persona, capirà un'altra persona?
   - Che differenza c'è tra questo assistente e uno che cerca solo la parola «ciao»?

## Per andare oltre

- Aggiungere una classe **altro** con frasi che non sono di nessuna delle quattro, così l'assistente sa dire che non ha capito.
- Provare *Parole importanti (regressione logistica)* e confrontare con il conteggio delle parole.
- Scambiare i modelli tra coppie: il modello di un'altra coppia funziona allo stesso modo con le vostre frasi?

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Dati | 4 classi con 15 o più frasi varie | Poche frasi o molto simili |
| Prove | Trova e spiega errori del modello | Prova solo frasi che c'erano già |
| Miglioramento | Aggiunge esempi mirati e confronta i modelli | Addestra di nuovo senza cambiare nulla |
| Programma | Il personaggio risponde e usa la confidenza | Il personaggio risponde sempre la stessa cosa |
| Riflessione | Collega gli errori agli esempi | Non spiega gli errori |
