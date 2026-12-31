# Proba azkarra Windows-en

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../prueba-windows.md) bat ez badator, jatorrizkoa da baliozkoa.

[Castellano](../prueba-windows.md) · [Català](../ca/windows-trial.md) · **Euskara** · [Galego](../gl/windows-trial.md) · [English](../en/windows-trial.md) · [Deutsch](../de/windows-trial.md) · [Français](../fr/windows-trial.md) · [Italiano](../it/windows-trial.md) · [Português](../pt/windows-trial.md)

> **Hau probatzeko bide bat da, ez instalazio bat.** Plataforma Windows duen PC batean ezagutzeko eta pertsona bakar batek ordenagailu horretan bertan probatzeko balio du. Ikasgela batekin erabiltzeko, Linux zerbitzari batean instalatu behar da: [instalazio klasikoa](installation-classic.md) edo [Docker-ekin](installation-docker.md) (gaztelaniaz).

## Proba honek ez duena

- **Ez da zerbitzu bat.** Plataformak PowerShell leihoa irekita dagoen bitartean funtzionatzen du. Ez da bere kabuz abiarazten ordenagailua pizten denean.
- **PC berean bakarrik funtzionatzen du** (`http://localhost:8000`). Ez du HTTPSrik. Sarera irekiko balitz, beste ordenagailuetako nabigatzaileek ez lukete kamera ez mikrofonoa erabiltzen utziko.
- **GPUrik gabe.** TensorFlow-k Linux-en bakarrik erabiltzen du GPUa. Sare neuronalen entrenamenduak prozesadorearekin egiten dira.
- **Administrazio-panelak informazio gutxiago ematen du.** PUZa, memoria eta piztuta dagoen denbora hutsik agertzen dira, eta gomendatutako baliabide-profila agian ez da ordenagailura egokituko.
- **`instalacion/` karpetako scriptek ez dute balio** (instalatu, eguneratu, babeskopia eta desinstalatu). bash, systemd eta Apache behar dituzte.
- **SQLite bakarrik.** Datu-basea `datos` karpetaren barruko fitxategi bat da.
- **Ez da Windows-en ohiko moduan probatzen.** Zerbaitek huts egiten badu, jakinarazi [GitHub-eko arazoetan](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## Zer behar den

- 64 biteko Windows 10 edo 11, 8 GB RAM eta 6 GB inguru libre diskoan.
- Interneteko konexioa instalazioan zehar, Python, liburutegiak eta aurrez entrenatutako sareak deskargatzeko.
- Ordenagailuko administratzaile-baimena, 1. urratserako bakarrik.

## 1. Tresnak instalatu

Ireki **PowerShell administratzaile gisa**: Hasiera menua, idatzi «PowerShell», egin klik eskuineko botoiarekin eta aukeratu «Exekutatu administratzaile gisa». Kopiatu agindu hauek:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Honek hau instalatzen du:

- **Python 3.12**, plataforma exekutatzen duena.
- **Git**, kodea deskargatzeko.
- **ffmpeg**, soinuak bihurtzen dituena.
- **Visual C++ liburutegiak**, TensorFlow-k behar dituenak.

Azken aginduak Windows-en bide luzeak aktibatzen ditu. Horiek gabe, TensorFlow-ren instalazioak huts egin dezake.

Zure Windows-ek `winget` ez badu, deskargatu programak eskuz:

- [Python 3.12](https://www.python.org/downloads/windows/). Instalatzailean, markatu «Add python.exe to PATH».
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Deskonprimitu eta gehitu bere `bin` karpeta PATHera.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Itxi PowerShell** amaitzen duenean, PATHeko aldaketak aplika daitezen.

## 2. Plataforma deskargatu

Ireki PowerShell leiho **arrunt** bat, administratzailerik gabe, eta idatzi:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Git gabe ere balio du: GitHub-en, «Code» → «Download ZIP». Deskonprimitu eta sartu karpetan `cd` erabiliz.

## 3. Python prestatu eta liburutegiak instalatu

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- Lehen aginduak Python ingurune propio bat sortzen du `venv` karpetan, ordenagailuaren gainerakoa ukitu gabe.
- `.[redes]` aukerak TensorFlow instalatzen du, MobileNet-ek, YAMNet-ek eta sare neuronalek behar dutena. 2 GB inguru hartzen ditu eta hainbat minutu behar ditu.
- Proba arinagoa nahi baduzu, erabili `pip install -e .`. Orduan scikit-learn-en algoritmoek bakarrik funtzionatzen dute: Naive Bayes eta erregresio logistikoa testurako, eta MFCC audiorako. Ez da irudirako bat ere geratzen, eta ez da `descargar-pesos` behar.
- `descargar-pesos` aginduak aurrez entrenatutako sareak deskargatzen ditu.

Aginduek `venv\Scripts\…` zuzenean deitzen dute; beraz, ez da ingurunea «aktibatu» behar. Horrela, Windows-ek berez dakarren scripten blokeoa saihesten da.

## 4. Abiarazi

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- Lehen lerroak HTTPSrik gabe saioa hastea ahalbidetzen du.
- Ireki **http://localhost:8000** nabigatzailean. Lehen aldian, administrazio-kontua sortzeko laguntzailea agertzen da.
- Plataforma gelditzeko, sakatu **Ctrl+C** PowerShell-en.
- Beste egun batean berriz abiarazteko, ireki PowerShell, sartu karpetan `cd $HOME\EntrenaModelosML` aginduarekin eta errepikatu urrats hau.

Windows-ek suebakiari buruz galdetzen badu, utzi dezakezu. Plataformak ordenagailu berean bakarrik entzuten du.

## Eguneratu eta ezabatu

- **Eguneratu:** gelditu plataforma, exekutatu `git pull` eta errepikatu `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Dena ezabatu:** ezabatu `EntrenaModelosML` karpeta. Proiektuak, ereduak eta datu-basea barruan daude, `datos` karpetan. 1. urratseko tresnak Ezarpenetako «Aplikazioak» ataletik desinstalatzen dira.

## Ohiko arazoak

- **`py` ez da ezagutzen.** Python ez dago PATHean. Itxi eta ireki PowerShell. Berdin jarraitzen badu, instalatu berriro Python «Add python.exe to PATH» markatuta.
- **TensorFlow-ren instalazioak huts egiten du.** Egiaztatu Python 3.12 erabiltzen ari zarela (`py -3.12 --version`) eta 1. urratsean bide luzeak aktibatu zenituela. Huts egiten jarraitzen badu, instalatu `[redes]` gabe.
- **Soinuak igotzean, zerbitzariak ffmpeg ez duela dio.** ffmpeg ez dago PATHean. Egiaztatu `ffmpeg -version` PowerShell leiho berri batean.
- **8000 ataka okupatuta dago.** Erabili beste bat: `venv\Scripts\entrenamodelosml servir --puerto 8080` eta ireki `http://localhost:8080`.
- **Orria zuri agertzen da.** Kargatu berriro Ctrl+F5 sakatuta. Berdin jarraitzen badu, jakinarazi GitHub-en nabigatzailearen kontsolak (F12) erakusten duenarekin.
