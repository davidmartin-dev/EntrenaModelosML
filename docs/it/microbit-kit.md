# Kit micro:bit V2 (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../kit-microbit.md).

La micro:bit V2, con la sua scheda di espansione e i moduli del kit scolastico, può misurare e creare le righe di un progetto di **Numeri (sensori)**. Non serve programmare. Si possono combinare i moduli del kit con i sensori già presenti sulla scheda.

![Finestra «Registra con il kit micro:bit»](../img/guia/it/26-kit-microbit.webp)

Ti servono un computer con Chrome o Edge, un cavo USB dati e le pile della scheda di espansione. Se usi solo i sensori della scheda stessa, va bene anche [Registra con micro:bit](microbit.md).

Ci sono [cinque attività pronte](activities/kit-microbit/README.md) per la scuola secondaria.

## Registrare i dati

1. Crea le classi del progetto. Il programma le contiene: se poi le cambi, scaricalo di nuovo.
2. Premi l'icona della scheda con «+kit», **Registra con il kit micro:bit**, spunta i moduli e i sensori, e scarica il `.zip`. Decomprimilo.
3. Apri `conexiones.html` e collega ogni modulo come dice la tabella, con la scheda di espansione spenta e senza il cavo USB. Si può stampare.
4. Accendi la scheda di espansione con le sue pile.
5. In [makecode.microbit.org](https://makecode.microbit.org), premi **Importa > Importa file**, scegli il `.mkcd` e scaricalo sulla scheda. Poi **chiudi quella pagina**: se resta aperta, si tiene i dati del cavo.
6. Apri `lector.html` con un doppio clic e premi **Connetti**. Usa ogni sensore e guarda se cambia nel grafico.
7. Scegli la classe e registra. Ogni registrazione è di 10 righe, una al secondo. Si può fare dalla pagina o con i pulsanti:

   | Pulsante | Che cosa fa |
   | --- | --- |
   | **B** | Cambia classe. Lo schermo ne mostra il numero |
   | **A** | Registra 10 righe. Se lo premi di nuovo, si ferma |
   | **A+B**, due volte di seguito | Cancella ciò che è salvato sulla scheda |

8. Premi **Salva CSV**. Nel progetto, premi **Importa** e scegli quel file. Ogni riga va nella sua classe.

## Misurare lontano dal computer

Bastano le pile. Le righe si salvano sulla scheda e restano anche se si spegne. Al ritorno, collega il cavo e apri `lector.html`: compaiono da sole. Sono anche nel file `MY_DATA.HTM` dell'unità MICROBIT.

- La finestra di download dice quante righe ci stanno, più o meno: circa 1900 con nove colonne.
- **Caricare un altro programma sulla scheda cancella le righe.** Salvale prima.

## Dove va ogni modulo

Con lo schermo acceso, la micro:bit lascia liberi tre pin analogici (P0, P1 e P2) e cinque digitali (P16, P15, P14, P13 e P8). Il programma li assegna in ordine. Se non ci stanno tutti, la finestra lo dice.

- Il segnale va al pin della tabella, **VCC a 3V3** e **GND a GND**. Non usare 5 V: può danneggiare la micro:bit.
- **Metti le pile** anche quando la scheda è collegata via USB. Nelle prove, i moduli misuravano bene solo con quelle.
- Usa la stessa alimentazione per registrare e per riconoscere.

## Che cosa misura ogni modulo

Ogni riga riassume un secondo, con 50 letture (10 per gli ultrasuoni).

| Modulo | Pin | Colonne |
| --- | --- | --- |
| Joystick (senza il suo pulsante) | 2 analogici | Per ogni asse: media, variazione, minimo e massimo (`joystick_x_media`...) |
| Umidità della terra, luce LDR, temperatura NTC, luce ambiente, ultravioletti, livello dell'acqua, vapore, potenziometro | 1 analogico | `_media` e `_var`, da 0 a 1023 (`tierra_media`, `ldr_var`...) |
| Vibrazione e forza | 1 analogico | `_media`, `_var` e `_max`, da 0 a 1023 (`vibracion_max`, `apriete_media`...) |
| Ultrasuoni | 2 digitali | `eco_media`, `eco_min` e `eco_max`, in centimetri, e `eco_cambio`: negativo se qualcosa si avvicina. Senza eco, 400 |
| Reed, barriera, tattile, Hall, segui-linea, ostacolo, presenza, finecorsa | 1 digitale | `_si`: percentuale del secondo con segnale. `_cambios`: quante volte è cambiato |

I sensori della scheda danno le stesse colonne di [Registra con micro:bit](microbit.md).

- **La scheda non sa se un modulo è collegato.** Un pin libero dà numeri che ballano. Controllali nel grafico prima di registrare.
- **In alcuni moduli sì/no il segnale è al contrario** (100 quando non succede nulla). Per il modello è indifferente.
- **Un modulo sì/no, da solo, non ha bisogno di un modello:** basta un «se... allora». Usalo insieme ad altri sensori.
- **Mancano di proposito** la temperatura LM35 e il gas MQ-2, che richiedono più di 3,3 V, la fiamma, per sicurezza, e il microfono del kit, perché quello della scheda è migliore.

## Riconoscere suoni

**Microfono, per altezza (grave o acuto)** è tra i sensori della scheda stessa e non occupa pin. Ogni secondo misura quale parte di ciò che suona è grave e quale è acuta. Non registra né salva il suono: sulla scheda e nel CSV restano solo questi numeri, da 0 a 100.

| Colonne | Che cosa dicono |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Percentuale del suono in ogni zona. I tagli sono vicino a 400, 750, 1400, 2200 e 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Forza media, massima e variazione, in decibel della scheda (non sono quelli di un fonometro) |
| `tonos_sonando` | Percentuale del secondo che suona quasi forte come il massimo: poca in un battito di mani, molta in un fischio lungo |

Perché funzioni bene:

- **Scegli suoni diversi tra loro**, come battito di mani, fischietto, voce e silenzio. Per le parole ci sono [le vostre parole](microbit.md#le-vostre-parole), che sono un altro tipo di progetto.
- **Ripeti il suono per tutta la registrazione.** Sono 10 righe, una al secondo: batti le mani una o più volte in ogni secondo.
- **Registra 30 righe o più per classe**, da vicino e da lontano, e con più di una persona.
- **Aggiungi una classe «rumore di classe»** con ciò che si sente normalmente: sedie, passi e gente che parla. Senza, la scheda confonde il rumore con uno dei suoni.
- **La risposta arriva tra uno e due secondi dopo.** Un suono molto breve può restare diviso tra due misure.
- **Il simulatore di MakeCode dà 0 in queste colonne.** Provalo sulla scheda.

## Portare il modello sulla scheda

La scheda misura, decide e muove le uscite del kit da sola, senza computer né internet. Servono due moduli sperimentali, che l'amministrazione installa in *Amministrazione > Moduli*: **Albero per il kit micro:bit** (`numeros_kit_microbit`) e **Kit micro:bit V2** (`kit_microbit`).

1. In **2. Genera modello**, addestra con **Albero per il kit micro:bit**. La scheda del modello dice quanto occupa e avvisa dei problemi dei dati. Gli altri algoritmi usano i decimali e non vanno bene per questo download.
2. In **4. Download**, scarica **Kit scolastico micro:bit** e decomprimilo.
3. Apri `conexiones.html`. Lascia i sensori sugli stessi pin e aggiungi le uscite che vuoi.
4. Importa il `.mkcd` in MakeCode, scaricalo sulla scheda e accendi le pile.
5. Premi il pulsante **A**: la scheda prova le uscite una per una.

Lo schermo mostra il numero della classe, o «?» se la sicurezza è inferiore al 60 %. Le prime tre classi accendono anche il rosso, il giallo e il verde del semaforo.

### Le uscite

Usano i pin lasciati liberi dai sensori, quindi cambiano da un progetto all'altro. La tabella di `conexiones.html` dice quali sono.

| Uscita | Pin | Corrente (cavo rosso) | Blocco |
| --- | --- | --- | --- |
| Servo | Connettori da S1 a S8 della scheda di espansione | VIN | **muovi servo** a un certo numero di gradi |
| Semaforo | 3 | Non serve | **semaforo**: una luce |
| Striscia da 30 led | 1 | VIN | **striscia**: accendere led di un colore |
| Cicalino passivo | 1 | 3V3 | **suona**, e i blocchi di musica di MakeCode |

- Prima si riserva il posto per il semaforo, poi per il cicalino e infine per la striscia. Se una non ci sta, il suo blocco non compare: usa meno sensori.
- **suona** si sente anche dall'altoparlante della scheda, pure senza cicalino.
- Se il modello usa il microfono, la scheda sente i propri suoni e il rumore del servo.

### I blocchi del modello

In **Il mio modello** ci sono **quando inizia** e **quando finisce** una classe, **viene rilevato**, **classe riconosciuta**, **voti**, **misura di** una colonna, **sicurezza minima** e **cambia classe dopo 2 misure uguali**. Per esempio, per aprire una porta: **quando inizia** «vicino», **muovi servo** S8 a 90 gradi.

### Verificare che risponda come la piattaforma

![Pagina che mostra ciò che riconosce la scheda](../img/guia/it/65-placa-reconoce.webp)

1. Chiudi la pagina di MakeCode, apri il `lector.html` di quel download e collega la scheda. Vedrai la classe, le percentuali e le misure.
2. Cambia ciò che misurano i sensori per un minuto e salva il CSV. Contiene la classe scelta dalla scheda.
3. Caricalo in **3. Prove**: il totale deve essere del 100 %. Quella percentuale dice che i due calcoli sono uguali, non che il modello indovina.

## Se qualcosa non va

| Che cosa succede | Che cosa fare |
| --- | --- |
| La scheda non risponde | Controlla di aver caricato il programma del progetto e di aver scelto la sua porta |
| Non si riesce ad aprire la porta, o mancano molte righe | Chiudi la pagina di MakeCode e le altre schede del browser con il lettore |
| Un modulo non cambia nel grafico | Guarda le pile della scheda di espansione e i tre cavi del modulo |
| Lo schermo mostra un teschio | La memoria è piena: salva il CSV e cancella la scheda |
| Mancano righe | Premi **Leggi di nuovo** |
| Il servo o la striscia non fanno nulla con il pulsante A | Il loro cavo rosso va a VIN, e le pile devono essere accese |
| La scheda risponde sempre la stessa cosa | Controlla nel grafico che le misure cambino e che ogni sensore sia sul suo pin |

## Che cosa è stato provato

La registrazione dei dati, il programma con il modello e le uscite sono validati su una micro:bit reale. Lì hanno misurato bene l'umidità della terra, la LDR, la vibrazione, la forza, gli ultrasuoni e il joystick. Con il programma di prova precedente, il Reed non ha dato segnale e la NTC è cambiata appena: non è confermato che ora funzionino. Gli altri moduli non sono stati provati uno per uno.

Anche il microfono per altezza è validato su una micro:bit reale. Sul computer, con registrazioni di internet che il modello non aveva sentito, ha indovinato in media circa 9 volte su 10 tra quattro suoni (colpi o battiti di mani, allarme o sirena, risate e silenzio).
