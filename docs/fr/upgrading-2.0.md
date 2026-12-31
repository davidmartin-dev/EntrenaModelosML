# Mettre à jour vers la 2.0 et la 2.1

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../actualizar-2.0.md) fait foi.

Si tu as déjà la 2.1.1, va directement à [De la 2.1.1 à la 2.1.2](#de-la-211-à-la-212). Si tu as la 2.1.0, à [De la 2.1.0 à la 2.1.2](#de-la-210-à-la-212). Si tu as la 2.0, à [De la 2.0 à la 2.1](#de-la-20-à-la-21). Le reste du guide est pour ceux qui viennent de la 1.0, qui peuvent passer à la 2.1 en une fois.

La 2.0 s'installe par-dessus la 1.0 sans rien perdre : comptes, mots de passe, groupes, projets, exemples, modèles et téléchargements restent identiques. La base de données se met à jour toute seule. Ce guide dit ce qui change, comment mettre à jour et comment revenir en arrière si besoin.

## Ce qu'apporte la 2.0

- **Projets de nombres** (capteurs), avec quatre nouveaux algorithmes : arbre de décision, forêt aléatoire, plus proches voisins et petit réseau de neurones. Ils sont déjà activés.
- **Nouveaux téléchargements :** MicroPython (ESP32 et Raspberry Pi Pico) et code C sur mesure pour les cartes, plus petit et plus rapide.
- **Plusieurs établissements** sur le même serveur, avec le rôle **direction**. Avec un seul établissement, tout reste comme dans la 1.0 (voir [multicentro.md](multi-school.md)).
- **Neuf langues** dans l'interface et les téléchargements : l'allemand, le français, l'italien et le portugais arrivent. Les manuels sont en espagnol et en anglais.
- **Audit :** un journal de l'activité des utilisateurs, avec des filtres, pour l'administration et la direction (voir [administracion.md](administration.md#audit)).
- **Serveurs déjà utilisés :** l'installateur respecte les autres sites d'Apache et accepte un préfixe dans les tables (voir [instalacion-servidor-existente.md](installation-existing-server.md)).
- **Modules expérimentaux** facultatifs (« Comprend les phrases », « Détecteur de sons pour cartes », ESP-NN et ESP-DL). Ils ne s'installent pas tout seuls : voir [administracion.md](administration.md#modules).

La liste complète est dans le [CHANGELOG](../../CHANGELOG.md).

La configuration requise ne change pas : le même système, la même mémoire et les mêmes dépendances Python.

## Avant de mettre à jour

1. Préviens les enseignants : la plateforme s'arrête une ou deux minutes. De préférence hors des cours et sans entraînement en cours (*Tableau de bord → File*).
2. Fais une sauvegarde et garde-la hors du serveur. `actualizar.sh` en fait une autre de son côté, mais mieux vaut en avoir une sous la main :

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # installation classique
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Mettre à jour

**Installation classique** (depuis le dossier où tu as téléchargé le code) :

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker :**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

Au démarrage, la base de données passe par deux migrations :

- la 0007 ajoute les colonnes des projets de nombres ;
- la 0008 crée la table des établissements et place tous les comptes, groupes et projets dans un établissement appelé **« Centro por defecto »**.

Connecte-toi en administrateur et vérifie la version dans *Administration → Serveur* (2.1.2).

## De la 2.1.1 à la 2.1.2

Depuis le dossier du code :

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installation classique
docker compose up -d --build              # Docker, depuis le dossier docker/
```

Il n'y a pas de migration de la base de données, `config.toml` reste valable et les modèles déjà entraînés aussi. Ensuite :

1. Recharge la page dans chaque navigateur avec Ctrl + F5. Sinon, il peut manquer des icônes ou s'afficher un texte comme « recursos.numeros_n » tant que le navigateur n'a pas renouvelé les fichiers.
2. **Seulement si tu utilises ESP-DL**, envoie `espdl-0.2.1.zip` dans *Administration → Modules* avec *Remplacer s'il est déjà installé* coché, et appuie sur le bouton qui installe ses paquets si tu n'as pas pu le faire avec la 0.2.0. Les autres modules ne changent pas.

Pour revenir à la 2.1.1 : `git checkout v2.1.1` et la même commande de mise à jour. La base de données est la même.

## De la 2.1.0 à la 2.1.2

**Avant, vérifie l'expiration de chaque établissement** dans *Mon établissement → Expiration et quotas* (visible par la direction). Jusqu'à la 2.1.0, elle ne s'appliquait pas si celle de l'installation était désactivée, comme au départ. Depuis la 2.1.1, si, et dans la première minute après la mise à jour, les projets inutilisés sont archivés et **ceux qui étaient archivés depuis plus de jours que prévu sont effacés pour de bon**. Pour voir la liste avant, sans rien changer :

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # installation classique
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, depuis le dossier docker/
```

Si tu ne veux rien effacer, mets 0 dans les jours d'effacement de l'établissement.

Ensuite, depuis le dossier du code :

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installation classique
docker compose up -d --build              # Docker, depuis le dossier docker/
```

Il n'y a pas de migration de la base de données, `config.toml` reste valable et il n'y a qu'un module à réinstaller, ESP-DL, si tu l'utilises (voir la partie précédente). `actualizar.sh` peut installer une version plus récente de FastAPI, le serveur a donc besoin d'internet. Recharge la page dans chaque navigateur avec Ctrl + F5.

Pour revenir à la 2.1.0 : `git checkout v2.1.0` et la même commande de mise à jour. La base de données est la même, mais les projets effacés par l'expiration ne reviennent qu'avec la sauvegarde précédente.

## De la 2.0 à la 2.1

Vérifie d'abord l'expiration des établissements, comme expliqué dans la partie précédente.

La commande est la même, depuis le dossier du code :

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installation classique
docker compose up -d --build              # Docker, depuis le dossier docker/
```

Il n'y a ni migration de la base de données ni changement dans `config.toml`, et les modèles déjà entraînés restent valables. Ensuite :

1. Recharge la page dans chaque navigateur avec Ctrl + F5 si tu ne vois pas les nouveaux boutons.
2. Pour mettre des modèles sur les cartes, installe dans *Administration → Modules* les .zip de la version, sans les décompresser (voir [les modules expérimentaux](../../modulos-experimentales/README.md)). Pour enregistrer des données avec les cartes, il n'en faut aucun. N'installe que ceux que tu vas utiliser :

| Carte | Modules |
| --- | --- |
| micro:bit V2, sans kit | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, vos propres mots | `audio_palabras` (a besoin de TensorFlow) et `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Kit Arduino UNO R4 WiFi | `numeros_kit_arduino` y `kit_arduino` |
| Kit micro:bit V2 | `numeros_kit_microbit` y `kit_microbit` |

Si tu en as essayé un avant la version finale, installe par-dessus le .zip de la 2.1.2.

Pour revenir à la 2.0 : `git checkout v2.0.1` et `sudo ./instalacion/actualizar.sh`. La base de données est la même. Supprime d'abord les modules du tableau que tu as installés, car ils ont besoin de la 2.1.

## Depuis une version d'essai

Pour passer de la 2.0.0rc1, de la rc2 ou de la rc3 à la 2.1.2, depuis le dossier du code :

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # installation classique
docker compose up -d --build              # Docker, depuis le dossier docker/
```

`git pull` ne marche pas si le code est sur une étiquette (« You are not currently on a branch »). Les données et `config.toml` sont conservés. Il n'y a pas de nouvelle migration.

`actualizar.sh` ne touche pas à Apache. Si un autre site du serveur a cessé de s'afficher à l'installation de la rc1, suis le tableau de problèmes d'[instalacion-servidor-existente.md](installation-existing-server.md#problèmes-fréquents).

## Après la mise à jour

1. **Donne un nom à l'établissement :** *Administration → Établissements*, crayon sur « Centro por defecto ». Seules l'administration et la direction voient ce nom.
2. Si le serveur doit servir **d'autres établissements**, crée-les et donne-leur un compte de direction (voir [multicentro.md](multi-school.md)). Sinon, il n'y a rien d'autre à faire : un seul établissement marche comme dans la 1.0.
3. Vérifie dans *Administration → Modules* que les algorithmes de nombres sont activés (ils le sont d'office) et, si tu veux, installe des modules expérimentaux.
4. La 2.0 **enregistre l'activité des utilisateurs** avec leur adresse IP (voir [Audit](administration.md#audit)). Elle est conservée un an ; pour une autre durée, ajoute à `config.toml` `[auditoria]` et `conservar_meses`. Si tu avais modifié la page *Conditions et confidentialité* (`locales/paginas/terminos.*.md`), ajoute la partie « Registro de actividad ».
5. En option : dans *Mon profil*, chaque enseignant peut choisir l'une des nouvelles langues.

Les modèles entraînés avec la 1.0 se testent et se téléchargent toujours, aussi dans les nouvelles langues. Pas besoin de les entraîner à nouveau.

## Sauvegardes de la 1.0

Une sauvegarde faite avec la 1.0 peut être restaurée dans une 2.0 vide (`copia.sh restaurar`, ou `entrenamodelosml copia restaurar` dans Docker). Tout son contenu va dans le « Centro por defecto ». L'inverse est impossible : une sauvegarde de la 2.0 ne se restaure pas dans la 1.0.

## Revenir à la 1.0

Si quelque chose allait mal, on revient à la 1.0 avec la sauvegarde d'avant la mise à jour. `actualizar.sh` la garde dans `/var/lib/entrenamodelosml/copias` avec la date et l'heure de la mise à jour. La base de données de la 2.0 ne convient pas à la 1.0, il faut donc repartir d'une base de données vide :

1. Reviens au code de la 1.0 : `git checkout v1.0.0`.
2. Mets de côté la base de données de la 2.0 :
   - SQLite : arrête les services et renomme `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` (et les fichiers `-wal` et `-shm`, s'il y en a) ;
   - MySQL ou MariaDB : crée une nouvelle base de données vide et change-la dans `config.toml`.
3. Installe la 1.0 par-dessus (`sudo ./instalacion/actualizar.sh --sin-copia`) et restaure la sauvegarde précédente : `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Ce qui a été fait avec la 2.0 après la mise à jour (projets de nombres, autres établissements) est perdu au retour.

## Comment cela a été testé

Avec une installation de la 1.0.0 contenant des données (administration, une enseignante, un groupe, un projet de textes avec un modèle entraîné), mise à jour vers la 2.0 avec SQLite :

- l'administration, l'enseignante et les élèves entrent avec leurs mots de passe de la 1.0 ;
- tout reste dans le « Centro por defecto » et les nouveaux algorithmes apparaissent activés ;
- le modèle de la 1.0 se teste et se télécharge pour TurboWarp, HTML, Python et MicroPython (en allemand) ;
- on crée des projets de nombres et on entraîne à nouveau ;
- une sauvegarde de la 1.0 se restaure dans une 2.0 vide, et le retour à la 1.0 avec la sauvegarde précédente fonctionne.

Avec MySQL 8.0 et MariaDB 10.11, on a testé le passage de la base de données de la 1.0.0 à la 2.0.0 avec les mêmes données : mots de passe, « Centro por defecto », modèle de la 1.0, entraînements et projets de nombres.

De la 2.0.1 à la 2.1.0, avec SQLite et les mêmes étapes qu'`actualizar.sh` : les modèles de textes et de nombres de la 2.0 donnent les mêmes réponses et se téléchargent de la même façon, les .zip des modules s'installent et, au retour à la 2.0.1, tout marche encore.

De la 2.1.0 à la 2.1.1 et retour, avec `actualizar.sh` et MariaDB sur Ubuntu 26.04 et avec Docker et SQLite, sans TensorFlow dans les deux cas : un modèle de textes donne les mêmes réponses, il est réentraîné dans chaque version et l'expiration d'un établissement archive et efface exactement ce que disait `caducidad --revisar`.

De la 2.1.1 à la 2.1.2 et retour, avec MariaDB : avec `actualizar.sh` sur Ubuntu 26.04 et avec les images Docker, sans TensorFlow dans les deux cas. Le modèle de textes donne les mêmes réponses et il est réentraîné dans chaque version.

Non testé : la mise à jour avec GPU, et avec Docker et MySQL.
