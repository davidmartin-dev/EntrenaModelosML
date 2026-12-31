# CyberPi (sperimentale)

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../cyberpi.md).

Una CyberPi di Makeblock può misurare con i suoi sensori e creare le righe di un progetto di **Numeri (sensori)**. Va bene con la sola scheda o con qualsiasi combinazione di moduli: scegli quelli che hai. La piattaforma prepara il programma e tu lo carichi con [mBlock](https://ide.mblock.cc). Non serve programmare. Poi [porti il modello addestrato sulla scheda](#portare-il-modello-sulla-scheda).

![Finestra «Registra con CyberPi»](../img/guia/it/23-cyberpi.webp)

Ti servono Chrome o Edge su un computer e il cavo USB, che deve restare collegato mentre registri.

Ci sono [quattro attività pronte](activities/cyberpi/README.md): una con la sola scheda, due con i sensori dei kit e una con la Smart Camera.

## Registrare i dati

1. Crea le classi del progetto. Il programma le contiene: se poi le cambi, scaricalo di nuovo.
2. Premi l'icona della scheda, **Registra con CyberPi**, spunta i tuoi sensori e scrivi quanti ne hai di ciascuno.
3. Scarica il **programma** (`.mblock`) e il **lettore** (`lector.html`). Il lettore va bene per tutti i progetti.
4. In ide.mblock.cc, apri il `.mblock` dal computer e caricalo sulla scheda in modalità **Carica**.
5. In mBlock, disconnetti la scheda o chiudi la scheda del browser, senza togliere il cavo.
6. **Prima di registrare**, apri `lector.html` con un doppio clic, premi **Connetti** e scegli la porta. La scheda può riavviarsi quando si collega, e allora perde le righe che aveva.
7. Sulla scheda:

   | Comando | Che cosa fa |
   | --- | --- |
   | **A** | Cambia pagina nella schermata dei sensori e va a quella di registrazione. Da lì, torna ai sensori |
   | **Joystick**, su o giù | Cambia classe |
   | **B** | Registra 10 righe, una al secondo. Tienilo premuto per fermare |
   | **Joystick**, a destra | Invia di nuovo tutte le righe, se il lettore avvisa che ne manca qualcuna |

8. Nel lettore, premi **Salva CSV**. Nel progetto, premi **Importa** e scegli quel file. Ogni riga va nella sua classe.

**Controlla i sensori prima di registrare.** Un sensore non collegato segna 0, come uno che misura 0, e la scheda non può distinguerli. Toccali o coprili e guarda se il valore cambia. Se appare `FALLA`, quella scheda non può leggere il sensore: scarica il programma senza.

**Le righe ripetute si scartano durante l'importazione.** Con sensori che cambiano pochissimo (temperatura, umidità) possono restarne poche. Varia un po' la situazione mentre registri.

## Che cosa misura ogni sensore

Ogni riga riassume un secondo. I sensori veloci si leggono 50 volte, gli altri si dividono il tempo che resta.

| Sensore | Colonne |
| --- | --- |
| Accelerometro | Per ogni asse: media, variazione, minimo e massimo (`acel_x_media`, `acel_x_var`...), in m/s². E la forza totale: `acel_fuerza_media` e `acel_fuerza_var` |
| Giroscopio | Per ogni asse: `giro_x_media` e `giro_x_var`... |
| Inclinazione | `cabeceo` e `balanceo`, in gradi |
| Luce e volume della scheda | `luz_placa`, `volumen_media` e `volumen_max` (da 0 a 100) |
| Distanza, ultrasuoni, luce, temperatura, umidità del suolo, fiamma, cursore | Una colonna con la media |
| Humiture | `aire_temp` y `aire_humedad` |
| Gas (MQ2), magnete, presenza, pulsante, tattile | 1 se è successo qualcosa durante quel secondo |
| Suono | `sonido_media` y `sonido_max` |
| Joystick, angolo, colore, linea, movimento e sensore di scienze | Una colonna per dato |
| Smart Camera | Se vede il colore imparato (`cam_visto`), dove (`cam_x`, `cam_y`) e la sua dimensione (`cam_ancho`, `cam_alto`). Non salva foto |
| mBot2 | Velocità di ogni ruota |

Con due moduli uguali, le colonne del secondo finiscono in `_2`. Il massimo è di 60 colonne.

Con la Smart Camera, nella schermata dei sensori metti davanti un oggetto di un colore vivace e premi **B** perché lo impari.

## Portare il modello sulla scheda

La scheda misura con i suoi sensori e risponde da sola, senza computer né internet. Serve il modulo sperimentale **CyberPi (mBlock)** (`cyberpi_mblock`), che l'amministrazione installa in *Amministrazione > Moduli*.

1. Addestra con qualsiasi algoritmo di numeri. **Albero di decisione** e **Foresta casuale** sono quelli che occupano meno.
2. In **4. Download**, cerca **CyberPi (mBlock)**, scegli **Python** e scarica il `.mblock`. Per programmare con i blocchi, vai a [Con i blocchi](#con-i-blocchi).
3. Aprilo in ide.mblock.cc e caricalo sulla scheda in modalità **Carica**. I sensori devono essere gli stessi della registrazione.
4. Ogni secondo, lo schermo mostra la classe e le percentuali, e le luci cambiano colore con la classe. Se la percentuale non arriva al 60 %, appare `NO LO SE`.

Tieni premuto **A** per vedere i sensori in diretta, e premi di nuovo **A** per continuare. Con la Smart Camera, mostrale lì il colore con **B**.

### Cambiare ciò che fa

All'inizio del programma c'è la parte che gli studenti possono cambiare:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] è ciò che si è appena misurato
```

`al_empezar` si esegue quando cambia la classe, e `en_cada_medida`, ogni secondo. `"?"` è «non lo so». Se c'è un errore in quella parte, lo schermo lo mostra e il programma ricomincia dopo cinque secondi.

### Con i blocchi

Scegli **Blocchi** quando scarichi. Il `.zip` contiene l'estensione (`emml_modelo.mext`), il modello come testo (`modello.txt`), un programma di esempio e un LEEME con i nomi delle classi e delle colonne.

1. **Una volta per account Makeblock:** in [ext.mblock.cc](https://ext.mblock.cc), premi **Import data**, scegli `emml_modelo.mext` e premi **Preview**. L'estensione è la stessa per tutti i modelli.
2. Scegli la CyberPi e la modalità **Carica**. All'inizio, metti **usa il modello** e incolla dentro tutto il testo di `modello.txt`. Il blocco diventa molto largo: è normale.
3. In un **per sempre**, metti **misura e decidi** e **mostra la risposta sullo schermo**. Caricalo.

| Blocco | A che cosa serve |
| --- | --- |
| **usa il modello** | Legge il modello e aspetta che rispondano i suoi sensori |
| **misura e decidi** | Misura un secondo e sceglie la classe |
| **classe riconosciuta**, **la classe è…?** | La risposta. `?` è «non lo so» |
| **è appena iniziata…?** | Vero solo nella misura in cui cambia la classe |
| **sicurezza**, **percentuale di…** | Da 0 a 100 |
| **valore misurato di…** | Ciò che ha misurato quella colonna |
| **sicurezza minima** | Con meno, la risposta è «non lo so». Parte da 60 |
| **mostra la risposta**, **invia la misura via cavo** | Sullo schermo, o verso `lector.html` |

Se addestri di nuovo, incolla il testo nuovo: il resto del programma va bene così. Finché l'estensione non è pubblicata, bisogna caricarla in ogni progetto e non funziona senza l'account in cui è stata installata. `esempio.mblock` si apre bene nella finestra di **Preview**. Il testo può occupare al massimo 24 KB. Un albero occupa meno di 1 KB.

### Verificare che risponda come la piattaforma

Apri `lector.html`, collega la scheda e lasciala misurare. Il CSV contiene la classe scelta dalla scheda, senza tener conto della sicurezza minima. Con i blocchi serve **invia la misura via cavo**. Caricalo in **3. Prove**: il modello deve indovinare il 100 % delle righe, perché la «clase» è la risposta della scheda.

### Limiti

- L'intero programma occupa al massimo 60 KB. Se non ci sta, il download lo dice. Una foresta di 50 alberi con 450 righe molto mescolate occupa circa 50 KB. **Vicini più prossimi** salva tutte le righe ed è quello che si riempie prima.
- Se cambi i nomi o l'ordine delle colonne, non si può scaricare.
- Risponde tra uno e due secondi dopo ciò che succede.

## Che cosa è stato provato su una scheda reale

Con il firmware 44.01.016: il cavo, e i moduli di distanza, luce, temperatura, Humiture, umidità del suolo, fiamma, magnete, joystick, cursore e MQ2. Gli altri si leggono come indica la documentazione di Makeblock, ma sono ancora da provare. Anche il programma Python con il modello è stato provato sulla scheda. I blocchi pure, in mBlock sul web.
