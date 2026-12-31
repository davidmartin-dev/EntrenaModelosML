# Prova rapida su Windows

> Traduzione fatta con l'IA. In caso di differenze, vale l'[originale in spagnolo](../prueba-windows.md).

[Castellano](../prueba-windows.md) · [Català](../ca/windows-trial.md) · [Euskara](../eu/windows-trial.md) · [Galego](../gl/windows-trial.md) · [English](../en/windows-trial.md) · [Deutsch](../de/windows-trial.md) · [Français](../fr/windows-trial.md) · **Italiano** · [Português](../pt/windows-trial.md)

> **Questo è un modo per provare, non un'installazione.** Serve per conoscere la piattaforma su un PC con Windows e perché una sola persona la provi, su quello stesso computer. Per usarla con una classe bisogna installarla su un server Linux: [installazione classica](installation-classic.md) o [con Docker](installation-docker.md).

## Che cosa non ha questa prova

- **Non è un servizio.** La piattaforma funziona finché la finestra di PowerShell è aperta. Non si avvia da sola all'accensione del computer.
- **Funziona solo sul PC stesso** (`http://localhost:8000`). Non ha HTTPS. Se si aprisse alla rete, i browser degli altri computer non permetterebbero di usare la fotocamera né il microfono.
- **Senza GPU.** TensorFlow usa la GPU solo su Linux. Gli addestramenti con reti neurali usano il processore.
- **Il pannello di amministrazione dà meno informazioni.** La CPU, la memoria e il tempo di attività restano vuoti, e il profilo delle risorse consigliato può non adattarsi al computer.
- **Gli script di `instalacion/` non funzionano** (installare, aggiornare, copia e disinstallare). Hanno bisogno di bash, systemd e Apache.
- **Solo SQLite.** Il database è un file nella cartella `datos`.
- **Non viene provato regolarmente su Windows.** Se qualcosa non va, segnalalo nelle [segnalazioni di GitHub](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## Che cosa serve

- Windows 10 o 11 a 64 bit, 8 GB di RAM e circa 6 GB liberi su disco.
- Connessione a Internet durante l'installazione, per scaricare Python, le librerie e le reti preaddestrate.
- Permesso di amministratore sul computer, solo per il passo 1.

## 1. Installare gli strumenti

Apri **PowerShell come amministratore**: menu Start, scrivi «PowerShell», clic destro ed «Esegui come amministratore». Copia questi comandi:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Questo installa:

- **Python 3.12**, che esegue la piattaforma.
- **Git**, per scaricare il codice.
- **ffmpeg**, che converte i suoni.
- **Le librerie di Visual C++**, di cui ha bisogno TensorFlow.

L'ultimo comando attiva i percorsi lunghi di Windows. Senza, l'installazione di TensorFlow può fallire.

Se il tuo Windows non ha `winget`, scarica i programmi a mano:

- [Python 3.12](https://www.python.org/downloads/windows/). Nel programma di installazione, spunta «Add python.exe to PATH».
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Decomprimilo e aggiungi la sua cartella `bin` al PATH.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Chiudi PowerShell** quando ha finito, perché le modifiche al PATH abbiano effetto.

## 2. Scaricare la piattaforma

Apri una finestra **normale** di PowerShell, senza amministratore, e scrivi:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Va bene anche senza Git: su GitHub, «Code» → «Download ZIP». Decomprimilo ed entra nella cartella con `cd`.

## 3. Preparare Python e installare le librerie

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- Il primo comando crea un ambiente Python proprio nella cartella `venv`, senza toccare il resto del computer.
- `.[redes]` installa TensorFlow, di cui hanno bisogno MobileNet, YAMNet e le reti neurali. Occupa circa 2 GB e richiede vari minuti.
- Se vuoi una prova più leggera, usa `pip install -e .`. Allora funzionano solo gli algoritmi di scikit-learn: Naive Bayes e regressione logistica per il testo, e MFCC per l'audio. Non ne resta nessuno per le immagini, e non serve `descargar-pesos`.
- `descargar-pesos` scarica le reti preaddestrate.

I comandi chiamano direttamente `venv\Scripts\…`, quindi non serve «attivare» l'ambiente. Così si evita il blocco degli script di Windows.

## 4. Avviare

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- La prima riga permette di accedere senza HTTPS.
- Apri **http://localhost:8000** nel browser. La prima volta compare la procedura guidata per creare l'account di amministrazione.
- Per fermare la piattaforma, premi **Ctrl+C** in PowerShell.
- Per riavviarla un altro giorno, apri PowerShell, entra nella cartella con `cd $HOME\EntrenaModelosML` e ripeti questo passo.

Se Windows chiede del firewall, puoi annullare. La piattaforma ascolta solo sul computer stesso.

## Aggiornare e cancellare

- **Aggiornare:** ferma la piattaforma, esegui `git pull` e ripeti `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Cancellare tutto:** cancella la cartella `EntrenaModelosML`. I progetti, i modelli e il database sono lì dentro, in `datos`. Gli strumenti del passo 1 si disinstallano da «App» nelle Impostazioni.

## Problemi frequenti

- **`py` non viene riconosciuto.** Python non è nel PATH. Chiudi e riapri PowerShell. Se non basta, reinstalla Python spuntando «Add python.exe to PATH».
- **L'installazione di TensorFlow fallisce.** Controlla di usare Python 3.12 (`py -3.12 --version`) e di aver attivato i percorsi lunghi nel passo 1. Se fallisce ancora, installa senza `[redes]`.
- **Quando carichi suoni dice che il server non ha ffmpeg.** ffmpeg non è nel PATH. Prova `ffmpeg -version` in una nuova finestra di PowerShell.
- **La porta 8000 è occupata.** Usane un'altra: `venv\Scripts\entrenamodelosml servir --puerto 8080` e apri `http://localhost:8080`.
- **La pagina resta bianca.** Ricarica con Ctrl+F5. Se non cambia, segnalalo su GitHub con ciò che mostra la console del browser (F12).
