# Guida rapida per gli studenti

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../guia-alumnado.md).

Insegnerai a un computer a riconoscere cose: frasi, foto, suoni o misure di sensori. Non si programma: gli si danno **esempi** e lui impara da quelli. Ciò che impara si chiama **modello**.

Nella [guida visiva](visual-guide.md#2-il-progetto) puoi vedere tutte le schermate.

## Entrare

1. Apri nel browser l'indirizzo che ti dà il tuo docente.
2. In **Entra nel mio progetto**, scrivi il nome del progetto e la sua password. Le maiuscole e gli accenti del nome non contano.
3. Se il tuo docente ti ha dato un **codice del gruppo**, puoi creare il tuo progetto in **Crea un nuovo progetto**. Annota bene il nome e la password: senza, non potrai rientrare.

![Entrare nel progetto](../img/guia/it/01-portada.webp)

Quando entri vedrai le istruzioni del tuo docente. Puoi rileggerle con il pulsante **Istruzioni**.

## I quattro passi

In alto hai sempre i quattro passi. Puoi andare avanti e indietro quando vuoi.

### 1. Dati: raccogli esempi

![Classi ed esempi](../img/guia/it/11-datos-imagen.webp)

- Crea una **classe** per ogni cosa che vuoi riconoscere: «sasso», «carta», «forbici». Ne servono almeno due.
- Aggiungi **esempi** a ogni classe:
  - per le immagini, foto con la **Fotocamera** o file;
  - per i suoni, registrazioni con il **Microfono** (ogni secondo è un esempio; con **Registra parole**, ogni parola);
  - per i testi, frasi, una per riga;
  - per i numeri, righe di misure (per esempio, di un sensore), una per riga, o un file `.csv`. Tutte le righe devono avere gli stessi numeri, nello stesso ordine.
- Ciò che non serve, selezionalo e mandalo nel **Cestino**. Da lì si può recuperare.

> **Il trucco:** cerca la varietà. Foto con sfondi, luci e posizioni diverse; voci diverse; frasi corte e lunghe. Se vuoi che riconosca quando non c'è nulla, crea una classe «niente» o «sfondo».

### 2. Genera modello: addestra

![Generare il modello](../img/guia/it/30-generar-modelo.webp)

1. Scegli un algoritmo. Comincia da uno di quelli **Per iniziare**. In **Come impara?** ti spiega che cosa fa.
2. Premi **Addestra**. Vedrai quanto manca; se ci sono altri progetti che si addestrano, aspetterai il tuo turno.
3. Alla fine compare il tuo modello in **Modelli del progetto**. Apri la sua **scheda** (l'icona delle barre) per vedere quanto indovina, quali classi confonde e come decide.

### 3. Prove: ha imparato?

![Prove](../img/guia/it/51-pruebas-imagen.webp)

Prova con esempi **nuovi**, che il modello non ha visto: una foto diversa, un'altra voce, una frase inventata, una riga misurata di nuovo. Guarda la classe che sceglie e quanto è sicuro (la percentuale).

- Se sbaglia, torna a **1. Dati**, aggiungi esempi simili a quelli che sbaglia e addestra di nuovo.
- Premi **Perché?** per vedere quale parola, momento, parte della foto o misura ha deciso. Controlla se guarda ciò che deve.
- Con **Confronta con un altro modello** puoi vedere se il modello nuovo è migliore del precedente.

Ciò che provi qui non si salva nel progetto.

### 4. Download: portalo via

Scegli il modello e scaricalo per ciò che userai: **TurboWarp**, **App Inventor**, una **scheda** (ESP32, Arduino, micro:bit o CyberPi), **MicroPython**, **Python** o una **pagina web**. Il pulsante **Istruzioni** ti dice come usarlo. Funziona senza internet.

![Download](../img/guia/it/60-descargas.webp)

## Se qualcosa non va

| Che cosa succede | Che cosa fare |
| --- | --- |
| «Nome o password errati» | Controlla il nome del progetto. Se non ricordi la password, chiedi al tuo docente di cambiarla |
| La fotocamera o il microfono non si accendono | Premi il lucchetto della barra degli indirizzi e consenti la fotocamera o il microfono |
| Non mi lascia addestrare | Servono due classi con 2 o più esempi ciascuna |
| Ci mette molto | Ci sono altri addestramenti davanti. Intanto puoi continuare ad aggiungere esempi |
| Indovina poco | Più varietà negli esempi, classi più diverse tra loro, o prova un altro algoritmo |
