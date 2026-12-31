# Quick test on Windows

[Castellano](../prueba-windows.md) · [Català](../ca/windows-trial.md) · [Euskara](../eu/windows-trial.md) · [Galego](../gl/windows-trial.md) · **English** · [Deutsch](../de/windows-trial.md) · [Français](../fr/windows-trial.md) · [Italiano](../it/windows-trial.md) · [Português](../pt/windows-trial.md)

*This page was translated with AI from the Spanish original. If something is unclear, the Spanish version is the reference.*

> **This is a way to try the platform, not an installation.** It lets one person get to know the platform on a Windows PC and test it on that same computer. To use it with a class, install it on a Linux server: [classic installation](installation-classic.md) or [with Docker](installation-docker.md) (in Spanish).

## What this test does not have

- **It is not a service.** The platform runs while the PowerShell window stays open. It does not start by itself when the computer is turned on.
- **It only works on the PC itself** (`http://localhost:8000`). It has no HTTPS. If it were opened to the network, browsers on other computers would not allow the camera or microphone.
- **No GPU.** TensorFlow only uses the GPU on Linux. Neural network training runs on the processor.
- **The administration panel shows less information.** CPU, memory and uptime are empty, and the recommended resource profile may not suit the computer.
- **The scripts in `instalacion/` do not work** (install, update, backup and uninstall). They need bash, systemd and Apache.
- **SQLite only.** The database is a file inside the `datos` folder.
- **It is not tested regularly on Windows.** If something fails, report it in the [GitHub issues](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## What you need

- 64-bit Windows 10 or 11, 8 GB of RAM and about 6 GB of free disk space.
- An Internet connection during installation, to download Python, the libraries and the pretrained networks.
- Administrator permission on the computer, only for step 1.

## 1. Install the tools

Open **PowerShell as administrator**: Start menu, type "PowerShell", right-click and "Run as administrator". Copy these commands:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

This installs:

- **Python 3.12**, which runs the platform.
- **Git**, to download the code.
- **ffmpeg**, which converts sounds.
- **The Visual C++ libraries**, which TensorFlow needs.

The last command turns on Windows long paths. Without them, the TensorFlow installation can fail.

If your Windows has no `winget`, download the programs by hand:

- [Python 3.12](https://www.python.org/downloads/windows/). In the installer, tick "Add python.exe to PATH".
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Unzip it and add its `bin` folder to the PATH.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Close PowerShell** when it finishes, so the PATH changes take effect.

## 2. Download the platform

Open a **normal** PowerShell window, without administrator rights, and type:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Without Git it also works: on GitHub, "Code" → "Download ZIP". Unzip it and go into the folder with `cd`.

## 3. Prepare Python and install the libraries

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- The first command creates a separate Python environment in the `venv` folder, without touching the rest of the computer.
- `.[redes]` installs TensorFlow, which MobileNet, YAMNet and the neural networks need. It takes about 2 GB and several minutes.
- For a lighter test, use `pip install -e .`. Then only the scikit-learn algorithms work: Naive Bayes and logistic regression for text, and MFCC for audio. No image algorithm is left, and `descargar-pesos` is not needed.
- `descargar-pesos` downloads the pretrained networks.

The commands call `venv\Scripts\…` directly, so there is no need to "activate" the environment. This avoids the script blocking that Windows has by default.

## 4. Start

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- The first line allows signing in without HTTPS.
- Open **http://localhost:8000** in the browser. The first time, the wizard to create the administration account appears.
- To stop the platform, press **Ctrl+C** in PowerShell.
- To start it again another day, open PowerShell, go into the folder with `cd $HOME\EntrenaModelosML` and repeat this step.

If Windows asks about the firewall, you can cancel. The platform only listens on the computer itself.

## Update and remove

- **Update:** stop the platform, run `git pull` and repeat `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Remove everything:** delete the `EntrenaModelosML` folder. Projects, models and the database are inside it, in `datos`. The tools from step 1 are uninstalled from "Apps" in Settings.

## Common problems

- **`py` is not recognised.** Python is not in the PATH. Close and reopen PowerShell. If it still fails, reinstall Python ticking "Add python.exe to PATH".
- **The TensorFlow installation fails.** Check that you are using Python 3.12 (`py -3.12 --version`) and that you turned on long paths in step 1. If it still fails, install without `[redes]`.
- **When uploading sounds, it says the server does not have ffmpeg.** ffmpeg is not in the PATH. Check `ffmpeg -version` in a new PowerShell window.
- **Port 8000 is in use.** Use another one: `venv\Scripts\entrenamodelosml servir --puerto 8080` and open `http://localhost:8080`.
- **The page is blank.** Reload with Ctrl+F5. If it is still blank, report it on GitHub with what the browser console (F12) shows.
