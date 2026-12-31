# Installation d'EntrenaModelosML

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../instalacion.md) fait foi.

Il y a deux façons d'installer la plateforme sur le serveur de l'établissement. Toutes deux mettent en marche la même chose : le site en HTTPS, les processus qui entraînent les modèles et les sauvegardes.

- **[Installation classique](installation-classic.md)** : Apache et systemd sur Debian ou Ubuntu.
- **[Installation avec Docker](installation-docker.md)** : conteneurs avec Caddy.

Si le serveur a déjà Apache avec d'autres sites, MySQL sans accès root ou des ports occupés, lis aussi **[Installer sur un serveur déjà utilisé](installation-existing-server.md)**.

Pour découvrir la plateforme sur un PC Windows, sans serveur, il y a l'[essai rapide sous Windows](windows-trial.md). C'est seulement pour essayer : cela ne convient pas à la classe.

| | Paquet classique | Paquet Docker |
|---|---|---|
| Pour qui | Un serveur Debian/Ubuntu, dédié ou avec d'autres sites | Un serveur qui utilise déjà Docker, ou pour essayer |
| Serveur web | Apache avec HTTPS | Caddy avec HTTPS |
| Base de données | SQLite ou MySQL/MariaDB locale ou externe | SQLite ou MariaDB en conteneur (ou MySQL externe) |
| Services | systemd : `entrenamodelosml-web` et `entrenamodelosml-trabajador` | conteneurs `api`, `trabajadores`, `caddy` et `mysql` |
| Temps (testé) | 2 min (SQLite, sans réseaux) · 4 min (MySQL, avec réseaux) | 4,5 min pour l'image + moins d'1 min pour le démarrage |

Les temps ont été mesurés sur Ubuntu 26.04 fraîchement installé, avec 4 cœurs et une bonne connexion. Avec une connexion lente, c'est surtout le téléchargement de TensorFlow (environ 600 Mo) qui compte.

## Configuration requise

- Ubuntu 24.04 ou plus récent, ou Debian 12 ou plus récent. Testé sur Ubuntu 26.04 (Python 3.14).
- 4 Go de RAM au minimum ; 8 Go conseillés pour les réseaux de neurones et 16 Go pour 30 projets en attente.
- 2 cœurs au minimum (4 ou plus conseillés) et 10 Go libres sur le disque, plus les données.
- Connexion à internet pendant l'installation. Ensuite, la plateforme marche sans internet.
- En option : un GPU NVIDIA avec son pilote (`nvidia-smi` doit fonctionner).

**Pourquoi il faut HTTPS :** le navigateur n'autorise la caméra et le micro que sur des pages HTTPS (ou sur `localhost`). Sans HTTPS, les élèves ne peuvent ni enregistrer du son ni prendre des photos depuis le navigateur.

## Ouvrir la plateforme hors de l'établissement (NAT et HTTPS)

En général, on n'utilise la plateforme que dans le réseau de l'établissement, et c'est ainsi qu'elle est installée. Si les élèves doivent y entrer depuis chez eux, le serveur doit être accessible depuis internet. Il est presque toujours derrière le routeur de l'établissement (NAT), il faut donc trois choses.

### 1. Un nom public

Le serveur a besoin d'un domaine qui pointe vers l'IP publique de l'établissement, par exemple `ml.micentro.es`.

- Si l'établissement a son propre domaine, demande au responsable de créer un enregistrement `A` avec l'IP publique.
- Si l'IP publique change, utilise un service de DNS dynamique que le routeur sache mettre à jour.
- Tu peux voir l'IP publique en ouvrant depuis le serveur n'importe quelle page « quelle est mon IP ».

### 2. Rediriger les ports sur le routeur

Sur le routeur (ou le pare-feu de l'établissement), redirige les ports **TCP 80 et 443** de l'IP publique vers l'IP locale du serveur, par exemple `192.168.1.50`. Le 80 sert à obtenir et à renouveler le certificat de Let's Encrypt, et à amener vers HTTPS ceux qui entrent par `http://`.

- Donne au serveur une IP locale fixe (ou une réservation dans le DHCP), pour que la redirection ne casse pas.
- **CGNAT :** si le fournisseur partage l'IP publique entre plusieurs clients, on ne peut pas ouvrir de ports. Il faut lui demander une IP publique ou utiliser un tunnel (par exemple, Cloudflare Tunnel ou Tailscale Funnel), qui publie le serveur sans ouvrir de ports.
- **Dans l'établissement :** certains routeurs ne laissent pas accéder à leur propre IP publique depuis l'intérieur (*NAT loopback* ou *hairpin*). Si `https://ml.micentro.es` marche depuis la maison mais pas depuis la classe, crée dans le DNS de l'établissement une entrée qui envoie ce nom vers l'IP locale du serveur. Pour essayer, une ligne dans `/etc/hosts` d'un ordinateur convient aussi.

### 3. Un vrai certificat

Une fois le nom et les ports prêts, demande un certificat à Let's Encrypt. Il est gratuit et se renouvelle tout seul :

- Paquet classique : `--https letsencrypt` (voir [instalacion-clasica.md](installation-classic.md#ouvrir-la-plateforme-hors-de-létablissement)).
- Docker : `EMML_TLS=ton-email` (voir [instalacion-docker.md](installation-docker.md#ouvrir-la-plateforme-hors-de-létablissement)).

Avec un certificat autosigné, chaque navigateur extérieur devrait accepter un avertissement, et certains téléphones n'autorisent pas la caméra.

### Avant de l'ouvrir : la sécurité

- Utilise des mots de passe longs pour les comptes d'enseignant et d'administration. La limite d'essais (`[seguridad]` dans `config.toml`) freine ceux qui testent des mots de passe.
- Désactive la création de projets par les élèves avec le code du groupe si vous ne l'utilisez pas : `alta_alumnado = false` dans `[general]`.
- N'ouvre que les ports 80 et 443. Dans l'installation classique, avec `ufw` : `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. N'ouvre jamais le 8000, ni le 3306 de MySQL.
- Garde le système et la plateforme à jour (`sudo apt upgrade` et `actualizar.sh`, ou `docker compose up -d --build`).
- Active la sauvegarde quotidienne dans le tableau de bord et garde des copies hors du serveur (`copia.sh exportar`).
- Regarde de temps en temps les accès ratés affichés dans le tableau de bord de l'administrateur.
- Pense au RGPD : les photos et les voix des élèves sont des données personnelles. Configure l'expiration des projets dans le tableau de bord.

## Problèmes fréquents

Chaque manuel a son tableau de problèmes : [classique](installation-classic.md#problèmes-fréquents) et [Docker](installation-docker.md#problèmes-fréquents). Les plus courants dans les deux cas :

- **Le navigateur n'autorise pas la caméra ou le micro :** entre par `https://`, pas par `http://`.
- **« La plateforme ne répond pas encore » :** regarde `journalctl -u entrenamodelosml-web` (classique) ou `docker compose logs api` (Docker).
- **Un entraînement reste « en attente » :** vérifie que le service des processus d'entraînement tourne.
- **Erreur 413 en important un gros .zip :** la limite d'Apache et de Caddy est de 1 Go ; la plateforme applique en plus le quota du projet.
- **pip échoue avec `CERTIFICATE_VERIFY_FAILED` :** le réseau inspecte HTTPS. Installe le certificat de l'établissement dans le système (`/usr/local/share/ca-certificates/` et `update-ca-certificates`) et exporte `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` avant d'installer.

## Tests de la phase 8

Tous les tests ont été faits sur Ubuntu 26.04 fraîchement installé, dans des conteneurs. Pour le paquet classique, on a utilisé un remplaçant de `systemctl`, car la machine de test ne peut pas démarrer systemd dans un conteneur.

| Test | Résultat |
|---|---|
| Classique, SQLite, sans réseaux, 16 Go | Installé en 2 min. Testés : `copia.sh` (créer, lister, exporter et restaurer), `actualizar.sh`, `desinstalar.sh`, réinstallation avec les données et `--purgar` |
| Classique, MySQL (MariaDB 11.8 installée par le script), avec réseaux, 16 Go | Installé en 4 min. Parcours complet dans le navigateur |
| Docker, SQLite, limite de 8 Go | Image en 4,5 min et démarrage en 13 s. Le profil détecte 8 Go. Parcours complet, sauvegarde et persistance après `down`/`up` |
| Docker, MariaDB, 16 Go | Démarrage en 21 s. Parcours complet et sauvegarde |

Le parcours complet est `tests/e2e/recorrido_fase8.mjs` et passe toujours par HTTPS :

1. L'administrateur créé par l'installateur se connecte.
2. Il crée un projet d'images et importe 180 photos de fleurs.
3. Les élèves entrent dans le projet.
4. Un modèle est entraîné avec MobileNet, en 35 à 45 s.
5. On le teste avec une photo de tournesol : il répond « girasol 100 % ».

La console du navigateur n'affiche pas d'erreurs.

La variante GPU n'a pas été testée : la machine de test n'a pas de GPU.
