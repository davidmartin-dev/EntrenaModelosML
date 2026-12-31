# Panneau d'administration

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../administracion.md) fait foi.

Seuls les comptes avec le rôle d'administrateur le voient, dans *Administration*. Il est divisé en onglets. La direction de chaque établissement a sa propre vue, *Mon établissement* (voir plus bas). Tous les écrans sont aussi dans le [guide visuel](visual-guide.md#5-administration).

Tous les tableaux se trient en appuyant sur le titre d'une colonne ; un autre appui inverse l'ordre. L'ordre, la recherche et la page sont retenus jusqu'à la déconnexion.

## Comptes et projets

Enseignants, directeurs et administrateurs avec leurs ressources (textes, images, sons, espace), création de comptes, réinitialisation des mots de passe, activation et désactivation, et la liste de tous les projets. Avec plus d'un établissement apparaissent la colonne *Établissement* et, à la création d'un compte, le sélecteur d'établissement. Le bouton *Changer le rôle ou l'établissement* nomme des directeurs ou déplace un compte vers un autre établissement (seulement s'il n'a pas de groupes).

![Comptes et projets](../img/guia/fr/92-admin-cuentas.webp)

## Établissements

Une installation peut servir plusieurs établissements scolaires (ADR 0015). Chaque établissement a ses comptes, ses groupes et ses projets et ne voit rien des autres. À l'installation, il n'y a qu'un établissement, le « Centro por defecto » (change son nom), et tout marche comme dans la 1.0 : tant qu'il n'y a qu'un établissement, aucun sélecteur n'apparaît.

![Établissements](../img/guia/fr/93-admin-centros.webp)

- **Créer, renommer, activer ou désactiver et supprimer** des établissements. Désactiver un établissement empêche ses enseignants, sa direction et ses élèves d'entrer, sans rien effacer. Seul un établissement vide peut être supprimé.
- **Quotas** (icône du disque) : espace total de l'établissement (0 = sans limite) et quota par défaut de ses projets (vide = celui du serveur). Quand l'espace de l'établissement est plein, les nouveaux exemples sont refusés avec l'avertissement « L'espace de l'établissement est plein ».
- **Gérer** (icône du bâtiment) ouvre la vue de l'établissement, la même que celle de sa direction.
- Dans le **Tableau de bord**, le sélecteur *Établissement* montre toute l'installation ou un établissement.

### Ce qui est propre à chaque établissement et ce qui est commun à l'installation

| Pour toute l'installation (administration) | Pour chaque établissement |
| --- | --- |
| Installer et enlever des modules et des exportateurs, et leurs dépendances | Les activer ou les désactiver dans l'établissement (direction) |
| Processus d'entraînement, profil de ressources, époques maximales | Quotas de l'établissement (fixés par l'administration) |
| Expiration par défaut | Expiration propre à l'établissement (direction) |
| Sauvegardes quotidiennes de tout, restauration, migration de la base de données | Sauvegardes de l'établissement, à télécharger (direction) |

## Mon établissement (direction)

Les comptes avec le rôle *Direction* voient *Mon établissement* dans le menu, avec cinq onglets :

- **Comptes et projets** : les enseignants de l'établissement (créer, réinitialiser le mot de passe, activer et désactiver) et tous les projets de l'établissement. La direction ne nomme ni administrateurs ni autres directeurs.
- **Modules et exportateurs** : ceux que l'administration a activés sur le serveur. Ceux qu'on désactive ici disparaissent de l'étape *Générer le modèle* ou de l'étape *Téléchargements* dans les projets de l'établissement. Ce que l'administration n'a pas activé ne peut pas être activé ici.
- **Expiration et quotas** : jours propres pour archiver et effacer les projets inutilisés (sinon, ceux du serveur valent), avec la liste des projets concernés ; et l'espace utilisé par rapport au quota.
- **Sauvegardes de l'établissement** : une sauvegarde avec seulement les comptes, les groupes, les projets, les exemples et les modèles de l'établissement. Les 5 dernières sont conservées. Elle se restaure avec la même commande que les autres, dans une installation vide (par exemple, pour installer l'établissement sur son propre serveur) ; on crée ensuite un administrateur avec `entrenamodelosml crear-admin`. Elle ne contient pas de mots de passe d'administrateurs.
- **Audit** : l'activité de son établissement, avec les mêmes filtres que l'administration (voir [Audit](#audit)).

Le **Tableau de bord** de la direction résume son établissement : comptes, groupes, projets, espace utilisé et file d'entraînements de ses projets. La direction voit et gère aussi les groupes et les projets de tous les enseignants de son établissement.

![Modules et exportateurs de l'établissement](../img/guia/fr/82-centro-modulos.webp)

## Modules

![Installer des modules et liste des algorithmes](../img/guia/fr/95-admin-modulos.webp)

- **Installer un module ou un exportateur** : envoie un .zip avec le dossier du module (ou ses fichiers à la racine). S'il contient `modulo.py`, c'est un algorithme ; s'il contient `exportador.py`, un exportateur. Il est vérifié avant d'être copié : rien hors de son dossier, 50 Mo et 2000 fichiers au maximum, manifeste valide et `id` différent de ceux intégrés. Pour remplacer une version installée, coche *Remplacer s'il est déjà installé*.
- Un **algorithme** reste désactivé et son test avec des données synthétiques de chaque type est mis en attente (il entraîne, prédit et, s'il a des destinations, vérifie le modèle portable). S'il réussit, il s'active tout seul (sauf `habilitar_al_instalar = false`) ; s'il échoue, il reste désactivé avec la raison.
- S'il lui manque des paquets Python, la ligne propose de les installer avec `pip` dans l'environnement du serveur (celui des processus d'entraînement), puis le teste. Seuls les noms de paquet avec version sont acceptés (`scikit-learn>=1.3`) ; parmi les options de pip, seulement l'index de PyTorch sans CUDA (`pip_indice`) et `--ignore-requires-python` (`pip_ignorar_version_python`). On peut le désactiver avec `[modulos] instalar_dependencias = false`. Le manifeste peut indiquer `paquetes_pip` quand le nom pour pip diffère de celui d'importation (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Désactiver** un algorithme l'enlève de la liste des élèves. **Supprimer** (seulement ceux installés) efface son dossier ; les modèles déjà entraînés sont conservés, mais on ne peut ni les tester ni les télécharger avant de le réinstaller.
- **Exportateurs** : on peut les désactiver (la destination passe à un autre exportateur ou disparaît de *Téléchargements*) et supprimer ceux installés. S'il manque des paquets Python à l'un d'eux, ses destinations n'apparaissent pas avant de les installer avec le bouton de sa ligne (la fenêtre dit combien de place ils prendront).
- **Modules expérimentaux** (2.0) : « Comprend les phrases », « Détecteur de sons pour cartes », ESP-NN et ESP-DL ne sont pas livrés avec la plateforme. Télécharge leur .zip dans les *releases* du dépôt (ou crée-le avec `python modulos-experimentales/empaquetar.py`) et envoie-le ici. Ils portent l'étiquette « Expérimental » dans le tableau, au choix de l'algorithme et dans les téléchargements. ESP-DL a besoin de PyTorch (version sans CUDA, environ 1,2 Go) ; « Comprend les phrases » télécharge son modèle de phrases (433 Mo) à la première utilisation. Voir `modulos-experimentales/README.md`.
- Le module d'exemple `ejemplos/modulos/texto_centroide` s'empaquette avec `python ejemplos/modulos/empaquetar.py` et permet d'essayer tout cela.

Un module est du code exécuté par le serveur : n'installe que des modules de confiance.

## Serveur

![État du serveur et profil de ressources](../img/guia/fr/97-admin-servidor.webp)

Processeur, mémoire, disque de données, file et processus d'entraînement actifs (chacun donne signe de vie toutes les 10 s ; après une minute sans signe, il n'est plus compté). Mise à jour toutes les 5 secondes.

**Profil de ressources** : petit, moyen ou grand, avec celui conseillé selon les cœurs et la mémoire.

| Profil | Époques maximales | Quota par projet | Entrées par test |
|---|---|---|---|
| Petit (moins de 8 Go ou de 4 threads) | 100 | 200 Mo | 10 |
| Moyen | 200 | 500 Mo | 20 |
| Grand (32 Go et 12 threads ou plus) | sans limite | 1000 Mo | 30 |

Le nombre conseillé de processus d'entraînement est la moitié des threads, avec 4 Go chacun et 8 au maximum. Toutes les valeurs peuvent être changées à la main (profil *Personnalisé*). Les époques maximales limitent le paramètre d'époques de chaque algorithme (`coste.parametro_epocas` du manifeste). Le nombre de processus s'applique au redémarrage du service ; le reste, tout de suite.

**Limites par entraînement** : dans la section `[cola]` de `config.toml`, `max_minutos` et `max_memoria_mb` fixent un plafond de temps et de mémoire pour chaque entraînement (0, la valeur initiale, veut dire sans limite). Celui qui le dépasse est arrêté et marqué comme échoué, avec la raison bien visible. Les pauses ne comptent pas. Un réseau a besoin d'environ 1000 Mo, ne mets donc pas moins de 2000. Elles s'appliquent au redémarrage du service des processus d'entraînement.

Les réglages du panneau sont enregistrés dans la base de données (table `ajustes`) et **l'emportent sur config.toml**. Dans config.toml restent les valeurs initiales.

**Nouvelle version :** une fois par jour, le serveur demande à GitHub quelle est la dernière version publiée. Si elle est plus récente que celle installée, la page de connexion des enseignants le dit, avec un lien pour voir les changements. Les versions d'essai ne comptent pas et aucune donnée n'est envoyée. Sans accès à internet, il n'y a pas d'avis. Pour l'enlever, mets `avisar_versiones = false` dans `[general]` de config.toml et redémarre le service.

## Expiration

![Expiration des projets](../img/guia/fr/98-admin-caducidad.webp)

Pour la protection des données (RGPD) : archiver les projets après N jours sans visite et les effacer définitivement après M jours d'archive. 0 désactive chaque étape ; au départ, elle est désactivée. *Voir les projets concernés* montre la liste avant d'enregistrer. La vérification a lieu toutes les heures tant que le serveur tourne ; *Appliquer maintenant* la fait tout de suite. Les projets avec un entraînement en cours ou en attente ne sont pas touchés. Depuis la console : `entrenamodelosml caducidad --revisar` et `entrenamodelosml caducidad`. Les jours de cet onglet sont ceux du serveur : les établissements qui fixent les leurs dans *Mon établissement* utilisent les leurs.

## Sauvegardes

![Sauvegardes](../img/guia/fr/99-admin-copias.webp)

Une sauvegarde est un .zip dans `<datos>/copias/` avec la base de données (une copie logique, table par table, valable pour SQLite et MySQL) et les fichiers des projets et des modules et exportateurs installés. Elle ne contient ni caches, ni réseaux préentraînés, ni journaux (pas même ceux d'audit), ni fichiers temporaires.

- Depuis le panneau : créer (avec barre de progression), télécharger et effacer. Sauvegarde quotidienne facultative à l'heure choisie, en gardant les N dernières.
- Depuis la console : `entrenamodelosml copia crear`, `copia listar`.
- **Restaurer** seulement depuis la console, service arrêté : `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. L'installation doit être vide (ou `--forzar`, qui efface ce qu'il y a). Une sauvegarde d'une version antérieure se restaure dans une installation neuve : le schéma est mis à jour avant de charger les lignes.

## Base de données

![Migrer vers MySQL ou MariaDB](../img/guia/fr/100-admin-bd.webp)

Avec SQLite, le panneau permet de migrer vers MySQL ou MariaDB :

1. Crée une base de données vide et un utilisateur :
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. Dans *Base de données*, écris les données et appuie sur *Tester la connexion* puis sur *Migrer*. Le schéma est créé, toutes les tables sont copiées et on vérifie qu'aucune ligne ne manque. SQLite n'est pas touché. Si la base de données est partagée avec d'autres applications, écris un préfixe pour les tables (par exemple, `ml_`) : voir [MySQL sans root](installation-existing-server.md#cas-4--mysql-sans-root-avec-une-base-de-données-déjà-créée).
3. Mets les lignes affichées par le panneau dans `[base_datos]` de config.toml et redémarre le service.

Fais-le hors des cours : ce qui change pendant la copie ne passe pas dans MySQL. Depuis la console : `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (avec `--prefijo ml_` si besoin).

## Audit

![Audit de toute l'installation](../img/guia/fr/101-admin-auditoria.webp)

Ce qu'a fait chaque utilisateur, quand et depuis quelle adresse IP. L'administration voit toute l'installation ; la direction, dans *Mon établissement → Audit*, seulement son établissement.

### Rechercher

On voit les entrées les plus récentes qui remplissent **tous** les filtres. Sans filtres, les dernières.

| Filtre | Ce qu'il cherche |
| --- | --- |
| Profil | Administration, direction, enseignant, élèves, système (tâches automatiques et console) ou inconnu (quelqu'un qui n'a pas réussi à entrer) |
| Utilisateur | Une partie du nom d'utilisateur, sans distinguer majuscules ni accents. Les élèves n'ont pas de compte : leur « utilisateur » est le nom du projet |
| Établissement | Un, ou *Aucun (tout le serveur)* pour ce qui n'appartient à aucun établissement. Seulement dans l'administration |
| Groupe | Une partie du nom du groupe |
| Module | Une partie du nom ou de l'`id` de l'algorithme ou de l'exportateur |
| Activité | Un évènement précis (*Modèle supprimé*) ou toute une catégorie (*Entraînements et modèles (tout)*) |
| Du jour, au jour | Les deux jours compris, à l'heure de ton ordinateur |
| Nombre maximal d'entrées | 10, 20, 50, 100, 200, 500 ou 1000. S'il y en a plus, c'est indiqué au-dessus du tableau |

Les titres des colonnes trient les entrées affichées. Les filtres sont retenus jusqu'à la déconnexion. Ce qu'on a tenté sans succès apparaît en rouge comme *Non effectué*, avec la raison.

### Ce qui est enregistré

| Catégorie | Évènements |
| --- | --- |
| Accès | Connexions, connexions ratées, déconnexions, changements de mot de passe et de profil, accès non autorisés |
| Comptes, établissements et groupes | Créer, modifier et effacer |
| Projets | Créer, ouvrir (enseignants, direction et administration), modifier, archiver, restaurer, effacer et exporter |
| Classes et exemples | Créer, modifier et effacer des classes ; ajouter, déplacer, mettre à la corbeille, restaurer et effacer des exemples, avec leur nombre |
| Entraînements et modèles | Demander, mettre en pause, reprendre, annuler et l'issue de chaque entraînement ; modifier, effacer, tester et télécharger des modèles |
| Modules et exportateurs | Installer, supprimer, activer, désactiver et vérifier ; installer leurs paquets |
| Serveur et sauvegardes | Réglages, expiration, sauvegardes et migration de la base de données |

- **On n'enregistre pas** les mots de passe, ni le contenu des exemples, ni ce qu'on teste. D'un changement, on note le champ modifié, pas la valeur.
- Consulter des listes et des fiches n'est pas enregistré. Les tests successifs du même modèle sont regroupés (un par minute), et les ouvertures d'un projet aussi (une toutes les 10 minutes).
- La direction voit en plus ce que l'administration fait dans son établissement. Une connexion ratée avec un nom de projet qui existe dans plusieurs établissements ne peut être attribuée à aucun : seule l'administration la voit.
- Une entrée conserve les noms du moment, même si le compte ou le groupe n'existent plus.

### Les fichiers

Les journaux sont des fichiers texte dans `<datos>/registros/`, un par mois : `auditoria-AAAA-MM.log`. Chaque ligne est un évènement en JSON, avec l'heure en UTC, on peut donc les lire avec n'importe quel outil :

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

Depuis le panneau, on ne peut ni les modifier ni les effacer. On conserve 12 mois complets en plus du mois en cours ; cela se change dans `config.toml` et s'applique au redémarrage :

```toml
[auditoria]
conservar_meses = 12   # 0 = toujours
```

Ils contiennent des noms d'utilisateur et des adresses IP, qui sont des données personnelles : ne les garde pas plus longtemps que nécessaire et explique-le dans la page *Conditions et confidentialité* (elle contient déjà une section ; si tu changes la durée, change-la aussi là). Les sauvegardes ne les contiennent pas : pour les garder à part, copie les fichiers. L'audit commence à l'installation de la 2.0 (la 2.0.0rc3, si tu as utilisé les versions d'essai) ; il n'y a pas d'entrées antérieures.
