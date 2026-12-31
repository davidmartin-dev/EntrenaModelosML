# Prova ràpida a Windows

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../prueba-windows.md), val l'original.

[Castellano](../prueba-windows.md) · **Català** · [Euskara](../eu/windows-trial.md) · [Galego](../gl/windows-trial.md) · [English](../en/windows-trial.md) · [Deutsch](../de/windows-trial.md) · [Français](../fr/windows-trial.md) · [Italiano](../it/windows-trial.md) · [Português](../pt/windows-trial.md)

> **Això és un mecanisme de prova, no una instal·lació.** Serveix per conèixer la plataforma en un PC amb Windows i que la provi una sola persona, en aquest mateix equip. Per fer-la servir amb una classe cal instal·lar-la en un servidor Linux: [instal·lació clàssica](installation-classic.md) o [amb Docker](installation-docker.md) (en castellà).

## Què no té aquesta prova

- **No és un servei.** La plataforma funciona mentre la finestra de PowerShell estigui oberta. No s'engega sola en encendre l'equip.
- **Només funciona al mateix PC** (`http://localhost:8000`). No té HTTPS. Si s'obrís a la xarxa, els navegadors dels altres equips no deixarien fer servir la càmera ni el micròfon.
- **Sense GPU.** TensorFlow només fa servir la GPU a Linux. Els entrenaments amb xarxes neuronals van amb el processador.
- **El tauler d'administració dona menys informació.** La CPU, la memòria i el temps encès surten buits, i el perfil de recursos recomanat pot no ajustar-se a l'equip.
- **Els scripts d'`instalacion/` no serveixen** (instal·lar, actualitzar, còpia i desinstal·lar). Necessiten bash, systemd i Apache.
- **Només SQLite.** La base de dades és un fitxer dins la carpeta `datos`.
- **No es prova de manera habitual a Windows.** Si alguna cosa falla, avisa a les [incidències de GitHub](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## Què cal

- Windows 10 o 11 de 64 bits, 8 GB de RAM i uns 6 GB lliures al disc.
- Connexió a Internet durant la instal·lació, per baixar Python, les biblioteques i les xarxes preentrenades.
- Permís d'administrador a l'equip, només per al pas 1.

## 1. Instal·lar les eines

Obre **PowerShell com a administrador**: menú Inici, escriu «PowerShell», clic dret i «Executa com a administrador». Copia aquestes ordres:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Això instal·la:

- **Python 3.12**, que executa la plataforma.
- **Git**, per baixar el codi.
- **ffmpeg**, que converteix els sons.
- **Les biblioteques de Visual C++**, que necessita TensorFlow.

L'última ordre activa els camins llargs de Windows. Sense ells, la instal·lació de TensorFlow pot fallar.

Si el teu Windows no té `winget`, baixa els programes a mà:

- [Python 3.12](https://www.python.org/downloads/windows/). A l'instal·lador, marca «Add python.exe to PATH».
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Descomprimeix-lo i afegeix la seva carpeta `bin` al PATH.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Tanca PowerShell** quan acabi, perquè s'apliquin els canvis del PATH.

## 2. Baixar la plataforma

Obre una finestra **normal** de PowerShell, sense administrador, i escriu:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Sense Git també funciona: a GitHub, «Code» → «Download ZIP». Descomprimeix-lo i entra a la carpeta amb `cd`.

## 3. Preparar Python i instal·lar les biblioteques

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- La primera ordre crea un entorn de Python propi a la carpeta `venv`, sense tocar la resta de l'equip.
- `.[redes]` instal·la TensorFlow, que necessiten MobileNet, YAMNet i les xarxes neuronals. Ocupa uns 2 GB i triga uns quants minuts.
- Si vols una prova més lleugera, fes servir `pip install -e .`. Aleshores només funcionen els algorismes de scikit-learn: Naive Bayes i regressió logística per a text, i MFCC per a àudio. No en queda cap d'imatge, i no cal `descargar-pesos`.
- `descargar-pesos` baixa les xarxes preentrenades.

Les ordres criden `venv\Scripts\…` directament, així que no cal «activar» l'entorn. Així s'evita el bloqueig d'scripts que porta Windows.

## 4. Engegar

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- La primera línia permet iniciar sessió sense HTTPS.
- Obre **http://localhost:8000** al navegador. La primera vegada surt l'assistent per crear el compte d'administració.
- Per aturar la plataforma, prem **Ctrl+C** a PowerShell.
- Per tornar-la a engegar un altre dia, obre PowerShell, entra a la carpeta amb `cd $HOME\EntrenaModelosML` i repeteix aquest pas.

Si Windows pregunta pel tallafoc, pots cancel·lar. La plataforma només escolta al mateix equip.

## Actualitzar i esborrar

- **Actualitzar:** atura la plataforma, executa `git pull` i repeteix `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Esborrar-ho tot:** esborra la carpeta `EntrenaModelosML`. Els projectes, els models i la base de dades són a dins, a `datos`. Les eines del pas 1 es desinstal·len des d'«Aplicacions» a Configuració.

## Problemes freqüents

- **No es reconeix `py`.** Python no és al PATH. Tanca i obre PowerShell. Si continua igual, reinstal·la Python marcant «Add python.exe to PATH».
- **Falla la instal·lació de TensorFlow.** Comprova que fas servir Python 3.12 (`py -3.12 --version`) i que vas activar els camins llargs al pas 1. Si continua fallant, instal·la sense `[redes]`.
- **En pujar sons diu que el servidor no té ffmpeg.** ffmpeg no és al PATH. Comprova `ffmpeg -version` en una finestra nova de PowerShell.
- **El port 8000 està ocupat.** Fes-ne servir un altre: `venv\Scripts\entrenamodelosml servir --puerto 8080` i obre `http://localhost:8080`.
- **La pàgina surt en blanc.** Recarrega amb Ctrl+F5. Si continua igual, avisa a GitHub amb el que mostri la consola del navegador (F12).
