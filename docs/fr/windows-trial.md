# Essai rapide sous Windows

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../prueba-windows.md) fait foi.

[Castellano](../prueba-windows.md) · [Català](../ca/windows-trial.md) · [Euskara](../eu/windows-trial.md) · [Galego](../gl/windows-trial.md) · [English](../en/windows-trial.md) · [Deutsch](../de/windows-trial.md) · **Français** · [Italiano](../it/windows-trial.md) · [Português](../pt/windows-trial.md)

> **C'est un moyen d'essayer, pas une installation.** Il sert à découvrir la plateforme sur un PC Windows, pour une seule personne, sur ce même ordinateur. Pour l'utiliser avec une classe, il faut l'installer sur un serveur Linux : [installation classique](installation-classic.md) ou [avec Docker](installation-docker.md).

## Ce que cet essai n'a pas

- **Ce n'est pas un service.** La plateforme marche tant que la fenêtre PowerShell est ouverte. Elle ne démarre pas toute seule avec l'ordinateur.
- **Elle ne marche que sur le PC lui-même** (`http://localhost:8000`). Il n'y a pas de HTTPS. Si on l'ouvrait au réseau, les navigateurs des autres ordinateurs n'autoriseraient ni la caméra ni le micro.
- **Sans GPU.** TensorFlow n'utilise le GPU que sous Linux. Les entraînements avec des réseaux de neurones passent par le processeur.
- **Le panneau d'administration donne moins d'informations.** Le processeur, la mémoire et le temps de marche restent vides, et le profil de ressources conseillé peut ne pas convenir à l'ordinateur.
- **Les scripts d'`instalacion/` ne marchent pas** (installer, mettre à jour, sauvegarde et désinstaller). Ils ont besoin de bash, systemd et Apache.
- **Seulement SQLite.** La base de données est un fichier dans le dossier `datos`.
- **Ce n'est pas testé régulièrement sous Windows.** Si quelque chose ne va pas, signale-le dans les [tickets GitHub](https://github.com/davidmartin-dev/EntrenaModelosML/issues).

## Ce qu'il faut

- Windows 10 ou 11 en 64 bits, 8 Go de RAM et environ 6 Go libres sur le disque.
- Une connexion à Internet pendant l'installation, pour télécharger Python, les bibliothèques et les réseaux préentraînés.
- Le droit d'administrateur sur l'ordinateur, seulement pour l'étape 1.

## 1. Installer les outils

Ouvre **PowerShell en administrateur** : menu Démarrer, écris « PowerShell », clic droit et « Exécuter en tant qu'administrateur ». Copie ces commandes :

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Git.Git
winget install -e --id Gyan.FFmpeg
winget install -e --id Microsoft.VCRedist.2015+.x64
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
```

Cela installe :

- **Python 3.12**, qui exécute la plateforme.
- **Git**, pour télécharger le code.
- **ffmpeg**, qui convertit les sons.
- **Les bibliothèques Visual C++**, dont TensorFlow a besoin.

La dernière commande active les chemins longs de Windows. Sans eux, l'installation de TensorFlow peut échouer.

Si ton Windows n'a pas `winget`, télécharge les programmes à la main :

- [Python 3.12](https://www.python.org/downloads/windows/). Dans l'installateur, coche « Add python.exe to PATH ».
- [Git](https://git-scm.com/download/win).
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/). Décompresse-le et ajoute son dossier `bin` au PATH.
- [Visual C++](https://aka.ms/vs/17/release/vc_redist.x64.exe).

**Ferme PowerShell** quand c'est fini, pour que les changements du PATH s'appliquent.

## 2. Télécharger la plateforme

Ouvre une fenêtre PowerShell **normale**, sans administrateur, et écris :

```powershell
cd $HOME
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
```

Sans Git, c'est possible aussi : sur GitHub, « Code » → « Download ZIP ». Décompresse-le et entre dans le dossier avec `cd`.

## 3. Préparer Python et installer les bibliothèques

```powershell
py -3.12 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\python -m pip install -e ".[redes]"
venv\Scripts\entrenamodelosml descargar-pesos
```

- La première commande crée un environnement Python à part dans le dossier `venv`, sans toucher au reste de l'ordinateur.
- `.[redes]` installe TensorFlow, dont MobileNet, YAMNet et les réseaux de neurones ont besoin. Il occupe environ 2 Go et prend plusieurs minutes.
- Pour un essai plus léger, utilise `pip install -e .`. Dans ce cas, seuls les algorithmes de scikit-learn marchent : Naive Bayes et régression logistique pour le texte, et MFCC pour le son. Il n'en reste aucun pour les images, et `descargar-pesos` est inutile.
- `descargar-pesos` télécharge les réseaux préentraînés.

Les commandes appellent directement `venv\Scripts\…`, il ne faut donc pas « activer » l'environnement. On évite ainsi le blocage des scripts de Windows.

## 4. Démarrer

```powershell
$env:ENTRENAMODELOSML_COOKIE_SEGURA = "0"
venv\Scripts\entrenamodelosml servir
```

- La première ligne permet de se connecter sans HTTPS.
- Ouvre **http://localhost:8000** dans le navigateur. La première fois, l'assistant pour créer le compte d'administration s'affiche.
- Pour arrêter la plateforme, appuie sur **Ctrl+C** dans PowerShell.
- Pour la redémarrer un autre jour, ouvre PowerShell, entre dans le dossier avec `cd $HOME\EntrenaModelosML` et refais cette étape.

Si Windows pose une question sur le pare-feu, tu peux annuler. La plateforme n'écoute que sur l'ordinateur lui-même.

## Mettre à jour et effacer

- **Mettre à jour :** arrête la plateforme, exécute `git pull` et refais `venv\Scripts\python -m pip install -e ".[redes]"`.
- **Tout effacer :** efface le dossier `EntrenaModelosML`. Les projets, les modèles et la base de données sont dedans, dans `datos`. Les outils de l'étape 1 se désinstallent depuis « Applications » dans les Paramètres.

## Problèmes fréquents

- **`py` n'est pas reconnu.** Python n'est pas dans le PATH. Ferme et rouvre PowerShell. Si cela continue, réinstalle Python en cochant « Add python.exe to PATH ».
- **L'installation de TensorFlow échoue.** Vérifie que tu utilises Python 3.12 (`py -3.12 --version`) et que tu as activé les chemins longs à l'étape 1. Si elle échoue encore, installe sans `[redes]`.
- **À l'envoi de sons, il est dit que le serveur n'a pas ffmpeg.** ffmpeg n'est pas dans le PATH. Essaie `ffmpeg -version` dans une nouvelle fenêtre PowerShell.
- **Le port 8000 est occupé.** Utilises-en un autre : `venv\Scripts\entrenamodelosml servir --puerto 8080` et ouvre `http://localhost:8080`.
- **La page reste blanche.** Recharge avec Ctrl+F5. Si cela continue, signale-le sur GitHub avec ce que montre la console du navigateur (F12).
