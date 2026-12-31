# Kit Arduino UNO R4 WiFi (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../kit-arduino.md).

L'Arduino UNO R4 WiFi, con la scheda di espansione e i moduli del kit scolastico, può misurare e creare le righe di un progetto di **Numeri (sensori)**. Non serve programmare. Le righe si salvano sulla scheda, quindi si può misurare lontano dal computer.

![Finestra «Registra con il kit Arduino»](../img/guia/it/24-kit-arduino.webp)

Ti servono un computer con l'[IDE di Arduino](https://www.arduino.cc/en/software), Chrome o Edge e un cavo USB dati.

Ci sono [quattro attività pronte](activities/kit-arduino/README.md) per la scuola secondaria.

## Registrare i dati

1. Crea le classi del progetto. Il programma le contiene: se poi le cambi, scaricalo di nuovo.
2. Premi l'icona della scheda con «+kit», **Registra con il kit Arduino**, spunta i sensori che hai e scarica il `.zip`. Decomprimilo.
3. Apri `conexiones.html` e collega ogni modulo alla sua porta, con la scheda senza corrente. Si può stampare.
4. Installa le librerie dell'elenco, apri `datos_kit_arduino.ino` e caricalo sulla scheda. Chiudi il Monitor seriale.
5. Apri `lector.html` con un doppio clic e premi **Connetti**. Tocca o copri ogni sensore e guarda se cambia nel grafico.
6. Scegli la classe e registra. Ogni registrazione è di 10 righe, una al secondo. Si può fare dalla pagina o sulla scheda:

   | Modulo | Che cosa fa |
   | --- | --- |
   | **Potenziometro** (A1) | Sceglie la classe |
   | **Pulsante** (D2) | Registra 10 righe. Se lo premi di nuovo, si ferma |
   | **Schermo OLED** (I2C) | Mostra la classe, le righe salvate e le misure |
   | **Led** (D3) e **cicalino** (D5) | Avvisano all'inizio e alla fine |

7. Premi **Salva CSV**. Nel progetto, premi **Importa** e scegli quel file. Ogni riga va nella sua classe.

I moduli della tabella sono facoltativi. Se non hai il potenziometro o il pulsante, **togli la spunta** quando scarichi: un pulsante non collegato può dare pressioni false. La matrice della scheda mostra il numero della classe, e una croce se manca un sensore.

![Lettore di dati della scheda](../img/guia/it/25-lector-placa.webp)

## Misurare lontano dal computer

Alimenta la scheda con una batteria USB e registra con il potenziometro e il pulsante. Al ritorno, collega il cavo e apri `lector.html`: le righe compaiono da sole. Dopo aver salvato il CSV, premi **Cancella la scheda** per fare spazio.

- Le righe restano sulla scheda anche se si spegne o si toglie il cavo.
- Con l'accelerometro ce ne stanno 272. Con i cinque sensori, 177. La finestra di download dice quante ce ne stanno con quelli che scegli.
- Se carichi un programma con altri sensori o altre classi, le righe precedenti si cancellano quando inizi a registrare. Salvale prima.

## Che cosa misura ogni sensore

Ogni riga riassume un secondo, con 50 letture.

| Sensore | Porta | Colonne |
| --- | --- | --- |
| Accelerometro | I2C | Per ogni asse: media, variazione, minimo e massimo (`eje_x_media`, `eje_x_var`...), in m/s². E la forza totale: `eje_total_media` e `eje_total_var` |
| Suono | A2 | `ruido_media`, `ruido_var` e `ruido_max`, da 0 a 1023: quanto sale e scende il segnale ogni 20 millesimi di secondo |
| Suono per altezza | A2 | Dieci colonne `bandas_`, spiegate [più sotto](#riconoscere-suoni) |
| Luce | A0 | `brillo_media` e `brillo_var`, da 0 a 1023 |
| Temperatura e umidità | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Pressione | I2C | `presion_aire` (hPa) |

- **Il suono (rumore) è solo il livello.** Dice se c'è silenzio o chiasso. Per sapere che cosa suona, usa il suono per altezza.
- **Se l'accelerometro, la pressione o la temperatura non rispondono,** la scheda lo dice e non registra. Con la luce e il suono non può saperlo: controllali nel grafico.
- **Le righe ripetute si scartano durante l'importazione.** La temperatura, l'umidità e la pressione cambiano lentamente: usale insieme ad altri sensori.

## Riconoscere suoni

**Suono per altezza (grave o acuto)** usa lo stesso modulo del suono, in A2. Ogni secondo misura quale parte di ciò che suona è grave e quale è acuta. Non registra né salva il suono: sulla scheda e nel CSV restano solo questi numeri.

| Colonne | Che cosa dicono |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Percentuale del suono in ogni zona. Sommano 100. I tagli sono vicino a 400, 750, 1400, 2300 e 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Forza media, massima e variazione, in decibel della scheda (non sono quelli di un fonometro) |
| `bandas_sonando` | Percentuale del secondo che suona quasi forte come il massimo: poca in un battito di mani, molta in un fischio lungo |

Perché funzioni bene:

- **Scegli suoni diversi tra loro**, come battito di mani, fischietto, voce e silenzio. Due parole non si distinguono.
- **Ripeti il suono per tutta la registrazione.** Sono 10 righe, una al secondo: batti le mani una o più volte in ogni secondo.
- **Registra 30 righe o più per classe**, da vicino e da lontano, e con più di una persona.
- **Aggiungi una classe «rumore di classe»** con ciò che si sente normalmente: sedie, passi e gente che parla. Senza, la scheda confonde il rumore con uno dei suoni.
- **La risposta arriva tra uno e due secondi dopo.** Un suono molto breve può restare diviso tra due misure.

Con questo sensore il programma del modello non suona quando cambia classe, perché sentirebbe se stesso. Usa il led.

## Portare il modello sulla scheda

La scheda misura e risponde da sola, senza computer né internet. Servono due moduli sperimentali, che l'amministrazione installa in *Amministrazione > Moduli*: **Albero per il kit Arduino** (`numeros_kit_arduino`) e **Kit Arduino UNO R4 WiFi** (`kit_arduino`).

1. In **2. Genera modello**, addestra con **Albero per il kit Arduino**. La scheda del modello dice quanto occupa e avvisa dei problemi dei dati. Vanno bene anche gli altri algoritmi di numeri.
2. In **4. Download**, scarica **Kit Arduino UNO R4 WiFi** e decomprimilo.
3. Con gli stessi moduli collegati, carica sulla scheda il programma `kit_….ino`. Usa le stesse librerie della registrazione.

Ogni secondo, la matrice mostra il numero della classe, o un punto interrogativo se la sicurezza è inferiore al 60 %. Lo schermo mostra il nome e le percentuali. Quando la classe cambia, il led si accende e il cicalino suona.

### Cambiare ciò che fa

All'inizio del programma c'è **la tua parte**:

| Che cosa | A che cosa serve |
| --- | --- |
| `SEGURIDAD` | Percentuale sotto la quale la risposta è «non lo so» |
| `alEmpezar(clase)` | Si esegue una volta quando cambia la classe. Ogni classe ha il suo posto: `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | Si esegue ogni secondo. `valorDe("brillo_media")` dà ciò che ha misurato un sensore |

### Verificare che risponda come la piattaforma

![Pagina che mostra ciò che riconosce la scheda](../img/guia/it/65-placa-reconoce.webp)

1. Apri il `lector.html` di quel download e collega la scheda. Vedrai la classe, le percentuali e le misure.
2. Muovi la scheda o cambia ciò che misura per un minuto e salva il CSV. Contiene la classe scelta dalla scheda.
3. Caricalo in **3. Prove**: il totale deve essere del 100 %. Quella percentuale dice che i due calcoli sono uguali, non che il modello indovina.

## Se qualcosa non va

| Che cosa succede | Che cosa fare |
| --- | --- |
| La scheda non risponde | Controlla di aver caricato il programma del progetto e di aver scelto la sua porta |
| Non si riesce ad aprire la porta | Chiudi il Monitor seriale e le altre schede del browser con il lettore |
| Manca una libreria quando carichi il programma | Installala da *Strumenti > Gestione librerie*, con le sue dipendenze |
| La matrice mostra una croce | Un sensore non risponde. Lo schermo e il lettore dicono quale |
| La scheda risponde sempre la stessa cosa | Controlla nel grafico che le misure cambino e che ogni modulo sia nella sua porta |
| Mancano righe | Premi **Leggi di nuovo** |

## Che cosa è stato provato

La registrazione dei dati e il programma con il modello sono validati su una Arduino reale. Su una scheda simulata, il modello dà le stesse risposte della piattaforma con i cinque algoritmi. Sulla scheda rispondono la luce, il suono, il potenziometro, il pulsante, l'accelerometro e lo schermo, e la memoria si conserva. La temperatura e umidità e la pressione sono da provare.

Il suono per altezza è validato su una Arduino reale, e su quella simulata riconosce le stesse cose della piattaforma. Sul computer, con registrazioni di internet che il modello non aveva sentito e il microfono imitato, ha indovinato in media circa 9 volte su 10 tra quattro suoni (colpi o battiti di mani, allarme o sirena, risate e silenzio).
