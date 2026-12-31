# Proba rápida en Windows

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../prueba-windows.md), vale o orixinal.

[Castellano](../prueba-windows.md) · [Català](../ca/windows-trial.md) · [Euskara](../eu/windows-trial.md) · **Galego** · [English](../en/windows-trial.md) · [Deutsch](../de/windows-trial.md) · [Français](../fr/windows-trial.md) · [Italiano](../it/windows-trial.md) · [Português](../pt/windows-trial.md)

> **Isto é un mecanismo de proba, non unha instalación.** Serve para coñecer a plataforma nun PC con Windows e que a probe unha persoa soa, nese mesmo equipo. Para usala cunha clase hai que instalala nun servidor Linux: [instalación clásica](installation-classic.md) ou [con Docker](installation-docker.md) (en castelán).

## O que non ten esta proba

- **Non é un servizo.** A plataforma funciona mentres a xanela de PowerShell estea aberta. Non arrinca soa ao acender o equipo.
- **Só funciona no propio PC** (`http://localhost:8000`). Non ten HTTPS. Se se abrise á rede, os navegadores dos outros equipos non deixarían usar a cámara nin o micrófono.
- **Sen GPU.** TensorFlow só usa a GPU en Linux. Os adestramentos con redes neuronais van co procesador.
- **O panel de administración dá menos información.** A CPU, a memoria e o tempo acendido saen baleiros, e o perfil de recursos recomendado pode non axustarse ao equipo.
- **Os scripts de `instalacion/` non serven** (instalar, actualizar, copia e desinstalar). Necesitan bash, systemd e Apache.
- **Só SQLite.** A base de datos é un ficheiro dentro do cartafol `datos`.
- **Non se proba de forma habitual en Windows.** Se algo falla, avisa nas [incidencias de GitHub](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## O que fai falta

- Windows 10 ou 11 de 64 bits, 8 GB de RAM e uns 6 GB libres no disco.
- Conexión a Internet durante a instalación, para descargar Python, as bibliotecas e as redes preadestradas.
- Permiso de administrador no equipo, só para o paso 1.

## 1. Instalar as ferramentas

Abre **PowerShell como administrador**: menú Inicio, escribe «PowerShell», clic dereito e «Executar como administrador». Copia estas ordes:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Isto instala:

- **Python 3.12**, que executa a plataforma.
- **Git**, para descargar o código.
- **ffmpeg**, que converte os sons.
- **As bibliotecas de Visual C++**, que necesita TensorFlow.

A última orde activa as rutas longas de Windows. Sen elas, a instalación de TensorFlow pode fallar.

Se o teu Windows non ten `winget`, descarga os programas á man:

- [Python 3.12](https://www.python.org/downloads/windows/). No instalador, marca «Add python.exe to PATH».
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Descomprímeo e engade o seu cartafol `bin` ao PATH.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Pecha PowerShell** cando remate, para que se apliquen os cambios do PATH.

## 2. Descargar a plataforma

Abre unha xanela **normal** de PowerShell, sen administrador, e escribe:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Sen Git tamén vale: en GitHub, «Code» → «Download ZIP». Descomprímeo e entra no cartafol con `cd`.

## 3. Preparar Python e instalar as bibliotecas

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- A primeira orde crea un contorno de Python propio no cartafol `venv`, sen tocar o resto do equipo.
- `.[redes]` instala TensorFlow, que necesitan MobileNet, YAMNet e as redes neuronais. Ocupa uns 2 GB e tarda varios minutos.
- Se queres unha proba máis lixeira, usa `pip install -e .`. Entón só funcionan os algoritmos de scikit-learn: Naive Bayes e regresión loxística para texto, e MFCC para audio. Non queda ningún de imaxe, e non fai falta `descargar-pesos`.
- `descargar-pesos` baixa as redes preadestradas.

As ordes chaman a `venv\Scripts\…` directamente, así que non fai falta «activar» o contorno. Así evítase o bloqueo de scripts que trae Windows.

## 4. Arrincar

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- A primeira liña permite iniciar sesión sen HTTPS.
- Abre **http://localhost:8000** no navegador. A primeira vez sae o asistente para crear a conta de administración.
- Para parar a plataforma, preme **Ctrl+C** en PowerShell.
- Para arrincala outro día, abre PowerShell, entra no cartafol con `cd $HOME\EntrenaModelosML` e repite este paso.

Se Windows pregunta polo devasa, podes cancelar. A plataforma só escoita no propio equipo.

## Actualizar e borrar

- **Actualizar:** para a plataforma, executa `git pull` e repite `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Borralo todo:** borra o cartafol `EntrenaModelosML`. Os proxectos, os modelos e a base de datos están dentro, en `datos`. As ferramentas do paso 1 desinstálanse desde «Aplicacións» en Configuración.

## Problemas frecuentes

- **Non se recoñece `py`.** Python non está no PATH. Pecha e abre PowerShell. Se segue igual, reinstala Python marcando «Add python.exe to PATH».
- **Falla a instalación de TensorFlow.** Comproba que usas Python 3.12 (`py -3.12 --version`) e que activaches as rutas longas no paso 1. Se segue fallando, instala sen `[redes]`.
- **Ao subir sons di que o servidor non ten ffmpeg.** ffmpeg non está no PATH. Comproba `ffmpeg -version` nunha xanela nova de PowerShell.
- **O porto 8000 está ocupado.** Usa outro: `venv\Scripts\entrenamodelosml servir --puerto 8080` e abre `http://localhost:8080`.
- **A páxina sae en branco.** Recarga con Ctrl+F5. Se segue igual, avisa en GitHub co que amose a consola do navegador (F12).
