# Prueba rápida en Windows

**Castellano** · [Català](ca/windows-trial.md) · [Euskara](eu/windows-trial.md) · [Galego](gl/windows-trial.md) · [English](en/windows-trial.md) · [Deutsch](de/windows-trial.md) · [Français](fr/windows-trial.md) · [Italiano](it/windows-trial.md) · [Português](pt/windows-trial.md)

> **Esto es un mecanismo de prueba, no una instalación.** Sirve para conocer la plataforma en un PC con Windows y probarla una persona sola, en ese mismo equipo. Para usarla con una clase hay que instalarla en un servidor Linux: [instalación clásica](instalacion-clasica.md) o [con Docker](instalacion-docker.md).

## Qué no tiene esta prueba

- **No es un servicio.** La plataforma funciona mientras la ventana de PowerShell esté abierta. No arranca sola al encender el equipo.
- **Solo funciona en el propio PC** (`http://localhost:8000`). No tiene HTTPS. Si se abriera a la red, los navegadores de los otros equipos no dejarían usar la cámara ni el micrófono.
- **Sin GPU.** TensorFlow solo usa la GPU en Linux. Los entrenamientos con redes neuronales van con el procesador.
- **El panel de administración da menos información.** La CPU, la memoria y el tiempo encendido salen vacíos, y el perfil de recursos recomendado puede no ajustarse al equipo.
- **Los scripts de `instalacion/` no sirven** (instalar, actualizar, copia y desinstalar). Necesitan bash, systemd y Apache.
- **Solo SQLite.** La base de datos es un archivo dentro de la carpeta `datos`.
- **No se prueba de forma habitual en Windows.** Si algo falla, avisa en las [incidencias de GitHub](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## Qué hace falta

- Windows 10 u 11 de 64 bits, 8 GB de RAM y unos 6 GB libres en el disco.
- Conexión a Internet durante la instalación, para descargar Python, las librerías y las redes preentrenadas.
- Permiso de administrador en el equipo, solo para el paso 1.

## 1. Instalar las herramientas

Abre **PowerShell como administrador**: menú Inicio, escribe «PowerShell», clic derecho y «Ejecutar como administrador». Copia estas órdenes:

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Esto instala:

- **Python 3.12**, que ejecuta la plataforma.
- **Git**, para descargar el código.
- **ffmpeg**, que convierte los sonidos.
- **Las librerías de Visual C++**, que necesita TensorFlow.

La última orden activa las rutas largas de Windows. Sin ellas, la instalación de TensorFlow puede fallar.

Si tu Windows no tiene `winget`, descarga los programas a mano:

- [Python 3.12](https://www.python.org/downloads/windows/). En el instalador, marca «Add python.exe to PATH».
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Descomprímelo y añade su carpeta `bin` al PATH.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Cierra PowerShell** cuando termine, para que los cambios del PATH se apliquen.

## 2. Descargar la plataforma

Abre una ventana **normal** de PowerShell, sin administrador, y escribe:

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Sin Git también vale: en GitHub, «Code» → «Download ZIP». Descomprímelo y entra en la carpeta con `cd`.

## 3. Preparar Python e instalar las librerías

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- La primera orden crea un entorno de Python propio en la carpeta `venv`, sin tocar el resto del equipo.
- `.[redes]` instala TensorFlow, que necesitan MobileNet, YAMNet y las redes neuronales. Ocupa unos 2 GB y tarda varios minutos.
- Si quieres una prueba más ligera, usa `pip install -e .`. Entonces solo funcionan los algoritmos de scikit-learn: Naive Bayes y regresión logística para texto, y MFCC para audio. No queda ninguno de imagen, y no hace falta `descargar-pesos`.
- `descargar-pesos` baja las redes preentrenadas.

Las órdenes llaman a `venv\Scripts\…` directamente, así que no hace falta «activar» el entorno. Así se evita el bloqueo de scripts que trae Windows.

## 4. Arrancar

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- La primera línea permite iniciar sesión sin HTTPS.
- Abre **http://localhost:8000** en el navegador. La primera vez sale el asistente para crear la cuenta de administración.
- Para parar la plataforma, pulsa **Ctrl+C** en PowerShell.
- Para volver a arrancarla otro día, abre PowerShell, entra en la carpeta con `cd $HOME\EntrenaModelosML` y repite este paso.

Si Windows pregunta por el cortafuegos, puedes cancelar. La plataforma solo escucha en el propio equipo.

## Actualizar y borrar

- **Actualizar:** para la plataforma, ejecuta `git pull` y repite `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Borrar todo:** borra la carpeta `EntrenaModelosML`. Los proyectos, modelos y la base de datos están dentro, en `datos`. Las herramientas del paso 1 se desinstalan desde «Aplicaciones» en Configuración.

## Problemas frecuentes

- **`py` no se reconoce.** Python no está en el PATH. Cierra y abre PowerShell. Si sigue igual, reinstala Python marcando «Add python.exe to PATH».
- **Falla la instalación de TensorFlow.** Comprueba que usas Python 3.12 (`py -3.12 --version`) y que activaste las rutas largas en el paso 1. Si sigue fallando, instala sin `[redes]`.
- **Al subir sonidos dice que el servidor no tiene ffmpeg.** ffmpeg no está en el PATH. Comprueba `ffmpeg -version` en una ventana nueva de PowerShell.
- **El puerto 8000 está ocupado.** Usa otro: `venv\Scripts\entrenamodelosml servir --puerto 8080` y abre `http://localhost:8080`.
- **La página sale en blanco.** Recarga con Ctrl+F5. Si sigue igual, avisa en GitHub con lo que muestre la consola del navegador (F12).
