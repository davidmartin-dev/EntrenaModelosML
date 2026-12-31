# Attività 2. In quale bidone va?

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../../actividades/02-reciclaje-imagenes.md).

**Livello:** 13-16 anni · **Durata:** 3 lezioni da 50 minuti · **Gruppi:** squadre da 3 o 4 · **Tipo di progetto:** immagini

Ogni squadra addestra un modello che riconosce, con la fotocamera, in quale bidone va un rifiuto. Poi lo usa in una pagina web o in un'app per il telefono. L'attività serve a parlare della varietà dei dati, della classe «niente» e della matrice di confusione.

## Obiettivi

- Raccogliere un insieme di immagini vario ed equilibrato.
- Interpretare le risposte giuste per classe e la matrice di confusione.
- Riconoscere i bias di un insieme di dati (sfondo, luce, oggetti ripetuti).

## Preparazione

- Un progetto di immagini per squadra.
- Computer con webcam (o portatili). L'indirizzo della piattaforma deve cominciare con `https://` perché funzioni la fotocamera.
- Rifiuti puliti di ogni tipo: lattine, cartoni per bevande, bottiglie di plastica, carta e cartone, bucce di frutta di plastica o disegnate... Circa 5 o 6 oggetti diversi per classe.
- Facoltativo, per la lezione 3: telefoni Android con [MIT App Inventor](https://ai2.appinventor.mit.edu) e l'app MIT AI2 Companion.

Istruzioni per il progetto (copiare e incollare):

```markdown
## Sfida: in quale bidone va?

Classi: **giallo** (imballaggi), **blu** (carta e cartone), **marrone** (organico) e **niente** (il tavolo vuoto).

1. Scatta **30 foto** di ogni classe con la **Fotocamera** (usa la raffica e muovi l'oggetto).
2. Usa **oggetti diversi** e cambia lo sfondo e la luce ogni tanto.
3. Addestra con *Riconoscitore di immagini (MobileNet)*.
4. Guarda la **scheda**: quali classi confonde?
```

## Lezione 1: raccogliere immagini

1. **(10 min) Avvio.** Mostra una lattina e chiedi: come fa una persona a sapere che va nel giallo? Dal colore, dalla forma, dal materiale? Che cosa dovrebbe vedere un computer?
2. **(30 min) Foto.** Ogni squadra crea le classi e scatta le foto con la fotocamera. Assegna i ruoli: chi tiene, chi scatta e chi controlla. Insisti sulla classe **niente**: senza, il modello dirà sempre un bidone, anche se davanti non c'è nulla.
3. **(10 min) Revisione.** Eliminate le foto mosse o in cui non si vede l'oggetto (selezione e **Cestino**).

## Lezione 2: addestrare, misurare e migliorare

1. **(10 min) Addestrare** con MobileNet. Intanto guarda la coda nel tuo **Pannello**: ci sono più squadre insieme.
2. **(15 min) Leggere la scheda.**
   - Che percentuale di risposte giuste ha il modello e con quante foto è stata misurata?
   - Nella **matrice di confusione**, ogni riga è la classe reale e ogni colonna la risposta del modello. Quali classi confonde? Ha senso (un cartone per bevande e una scatola di cartone si somigliano)?
3. **(15 min) Provare con ciò che non ha visto.** In **3. Prove**, con la fotocamera dal vivo, usate oggetti che non erano nelle foto e annotate che cosa succede. Poi scambiate il tavolo con un'altra squadra: altro sfondo e altra luce.
4. **(10 min) Migliorare.** Aggiungete foto dei casi sbagliati, addestrate di nuovo e confrontate i due modelli.

## Lezione 3: usarlo fuori

Scegli una delle due opzioni:

- **Pagina web (più semplice):** in **4. Download → Pagina web (HTML)**, scaricate la pagina e apritela con un doppio clic. Funziona senza connessione, con la fotocamera del computer. Sfida: stampate i cartelli dei bidoni e controllate se la pagina indovina con rifiuti portati da casa.
- **App Inventor (più completo):** in **4. Download → App Inventor**, importate l'app di esempio `.aia`, provatela con il Companion e modificatela perché, secondo la classe, cambi il colore dello schermo e dica il bidone ad alta voce (`TextToSpeech`).

**(15 min) Discussione:**

- Quale squadra ha ottenuto il modello che funziona meglio con oggetti nuovi? Che cosa ha fatto di diverso?
- Se tutte le foto di «giallo» sono lattine rosse, che cosa ha imparato davvero il modello?
- Usereste questo modello in un vero impianto di riciclaggio? Che cosa servirebbe?

## Per andare oltre

- Addestrare con *MobileNet 96 px* e portarlo su una scheda ESP32-S3 con fotocamera (per esempio, la XIAO ESP32S3 Sense). Le istruzioni di **Download** spiegano come compilarlo sul computer.
- Provare *Somiglianza agli esempi (k vicini)*, che è quasi istantaneo dopo aver addestrato con MobileNet, e discutere perché.

## Valutazione

| Criterio | Raggiunto | In corso |
| --- | --- | --- |
| Insieme di dati | Classi equilibrate, oggetti e sfondi vari, classe «niente» | Poche foto, un solo oggetto per classe o senza «niente» |
| Interpretazione | Spiega la matrice di confusione con esempi | Guarda solo la percentuale totale |
| Miglioramento | Individua un bias e lo corregge con nuovi dati | Ripete l'addestramento senza modifiche |
| Uso | La pagina o l'app funzionano con rifiuti nuovi | Funziona solo con gli oggetti delle foto |
| Lavoro di squadra | Ruoli divisi e a rotazione | Una persona fa tutto |
