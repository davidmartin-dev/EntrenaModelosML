# Installation classique (Apache + systemd)

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../instalacion-clasica.md) fait foi.

Pour un serveur Debian ou Ubuntu. S'il a déjà d'autres sites dans Apache, un MySQL administré par quelqu'un d'autre ou des ports occupés, suis aussi [Installer sur un serveur déjà utilisé](installation-existing-server.md). Avant de commencer, regarde la [configuration requise](installation.md#configuration-requise).

## Installer

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git
cd EntrenaModelosML
sudo ./instalacion/instalar.sh
```

L'installateur demande le nécessaire ; chaque question propose une valeur conseillée entre crochets. Pour ne répondre à rien :

```bash
sudo ./instalacion/instalar.sh --si --bd sqlite --dominio aula-ml.local --admin admin
```

À la fin, il affiche l'adresse du site et le mot de passe de l'administrateur (s'il l'a généré). **Change-le en te connectant.**

Ce qu'il fait, étape par étape :

1. Il vérifie le système : distribution, Python 3.11 ou plus récent, mémoire, disque, cœurs et GPU NVIDIA.
2. Il installe les paquets du système : Python, Apache, ffmpeg, MariaDB (si tu choisis MySQL et qu'il n'y en a pas) et certbot (si tu choisis Let's Encrypt).
3. Il crée l'utilisateur système `entrenamodelosml` et ces dossiers :
   - `/opt/entrenamodelosml` : le programme et son environnement Python (`venv`).
   - `/etc/entrenamodelosml` : `config.toml` et le certificat HTTPS.
   - `/var/lib/entrenamodelosml` : les données (projets, modèles, sauvegardes et journaux).
4. Il installe le programme dans l'environnement Python. Si tu demandes les réseaux, il installe aussi TensorFlow pour CPU, ou pour GPU s'il y en a un.
5. Il écrit `config.toml` avec le **profil de ressources** conseillé pour le serveur. Par exemple, 16 Go et 4 cœurs donnent le profil « moyen » : 2 processus d'entraînement, 200 époques au maximum et 500 Mo par projet.
6. Il crée la base de données et l'administrateur, et télécharge les réseaux préentraînés (MobileNet et YAMNet).
7. Il crée les services systemd et le site Apache avec HTTPS. Apache sert le site et transmet `/api/` au serveur Python, sur `127.0.0.1:8000` (ou le port libre suivant). Les sites Apache déjà présents ne sont pas touchés.

Options (aussi comme variables d'environnement `EMML_*`) :

| Option | Ce qu'elle fait |
|---|---|
| `--si` | Ne rien demander : utilise ce qui est indiqué et, s'il manque quelque chose, la valeur conseillée |
| `--bd sqlite\|mysql` | Base de données. Par défaut, MySQL s'il y a déjà un serveur MySQL ou MariaDB ; sinon, SQLite |
| `--dominio NOMBRE` | Nom avec lequel on entre depuis la classe. Par défaut, le nom de la machine |
| `--https autofirmado\|letsencrypt\|no` | `autofirmado` (par défaut) convient au réseau de l'établissement : le navigateur demande de l'accepter la première fois. `letsencrypt` a besoin d'un domaine public et des ports 80 et 443 ouverts (avec `--correo`) |
| `--certificado`, `--clave-certificado` | Utilise un certificat déjà présent sur le serveur (chemin complet des deux fichiers) |
| `--puerto-web N` | Port du site. Par défaut, 443 (80 sans HTTPS) |
| `--puerto-interno N` | Port interne entre Apache et la plateforme. Par défaut, 8000 ou le port libre suivant |
| `--redes si\|no` | Installe TensorFlow pour les réseaux de neurones. Conseillé avec 8 Go de RAM ou plus |
| `--gpu auto\|si\|no` | Utilise le GPU NVIDIA s'il y en a un |
| `--admin USUARIO` | Premier administrateur. Le mot de passe est lu dans `EMML_CLAVE_ADMIN` ; s'il n'y est pas, il est demandé (ou généré avec `--si`) |
| `--sin-pesos` | Ne télécharge pas les réseaux préentraînés (ils sont téléchargés à la première utilisation) |
| `--mysql-base`, `--mysql-usuario`, `--mysql-clave`, `--mysql-servidor` | Données de MySQL. Si le serveur est `localhost`, l'installateur crée la base et l'utilisateur |
| `--mysql-existente` | Utilise une base de données et un utilisateur déjà créés, sans avoir besoin du root de MySQL |
| `--mysql-prefijo TEXTO` | Place ce texte devant le nom de chaque table, pour partager la base de données (par exemple, `ml_`) |

L'installateur peut être relancé : il conserve `config.toml`, les données et la base de données. Son journal reste dans `/var/log/entrenamodelosml-instalacion.log` ; seul root peut le lire, car il peut contenir le mot de passe généré.

**Certificat autosigné :** il vaut pour `NOMBRE`, `localhost` et les IP du serveur, et dure 10 ans. Pour éviter l'avertissement, installe `/etc/entrenamodelosml/tls/certificado.pem` comme certificat de confiance sur les ordinateurs de la classe. Tu peux aussi placer le certificat de l'établissement à cet endroit, avec sa clé dans `clave.pem`.

## Utilisation quotidienne

```bash
sudo systemctl status entrenamodelosml-web entrenamodelosml-trabajador
sudo journalctl -u entrenamodelosml-trabajador -f      # voir les entraînements
sudo systemctl restart entrenamodelosml-trabajador     # après avoir changé les processus d'entraînement dans le tableau de bord
```

## Sauvegardes

```bash
sudo /opt/entrenamodelosml/instalacion/copia.sh                       # créer (la plateforme en marche)
sudo /opt/entrenamodelosml/instalacion/copia.sh listar
sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb   # créer et la copier sur un disque
sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-20261222-084831.zip
```

- Les sauvegardes sont dans `/var/lib/entrenamodelosml/copias`. Elles contiennent la base de données et tous les fichiers, et valent pour SQLite et MySQL.
- **Restaurer efface ce qu'il y a actuellement :** la commande demande confirmation, arrête les services et les redémarre.
- La sauvegarde quotidienne automatique s'active dans le tableau de bord (Administration → Sauvegardes).

## Mettre à jour

```bash
cd EntrenaModelosML && git pull
sudo ./instalacion/actualizar.sh
```

Si `git pull` répond « You are not currently on a branch », le code est sur une version précise. Choisis la nouvelle par son étiquette, par exemple `git fetch --tags && git checkout v2.1.2`, puis exécute `actualizar.sh`.

Voici ce qu'il fait, dans l'ordre :

1. une sauvegarde (`--sin-copia` pour la sauter) ;
2. arrête les services et copie le nouveau programme ;
3. met à jour les dépendances Python (garde TensorFlow s'il y était) et le schéma de la base de données ;
4. redémarre.

Il ne touche ni à `config.toml`, ni aux données, ni au site Apache. Si quelque chose échoue, il redémarre les services.

## Désinstaller

```bash
sudo ./instalacion/desinstalar.sh             # enlève le programme, les services et le site ; garde les données et la configuration
sudo ./instalacion/desinstalar.sh --purgar    # en plus, EFFACE les données, les sauvegardes, la configuration, les tables de la base de données et l'utilisateur
```

Sans `--purgar`, relancer `instalar.sh` récupère la plateforme avec toutes ses données.

## Passer de SQLite à MySQL plus tard

Dans Administration → Base de données, tout est copié dans MySQL. On met ensuite dans `config.toml` la ligne affichée par le tableau de bord et on redémarre les services. Voir [administracion.md](administration.md).

## Ouvrir la plateforme hors de l'établissement

Lis d'abord [Ouvrir la plateforme hors de l'établissement](installation.md#ouvrir-la-plateforme-hors-de-létablissement-nat-et-https). Ensuite, avec le domaine public qui pointe vers le routeur et les ports 80 et 443 redirigés vers le serveur :

```bash
sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
```

L'installateur demande le certificat avec certbot et configure Apache avec une redirection vers HTTPS. Le certificat se renouvelle tout seul avec la minuterie `certbot.timer` ; tu peux le vérifier avec `sudo certbot renew --dry-run`.

Si la plateforme était déjà installée avec le certificat autosigné, tu peux relancer l'installateur avec ces options : il conserve les données et la configuration.

### N'autoriser que certaines adresses IP

Si la plateforme n'est utilisée que depuis l'établissement, ou depuis l'établissement et un autre lieu connu, on peut la fermer au reste d'Internet. Dans `/etc/apache2/sites-available/entrenamodelosml.conf`, dans le `<VirtualHost>` qui contient `DocumentRoot`, ajoute avant `</VirtualHost>` :

```apache
<Location "/">
    Require local
    Require ip 192.168.0.0/16 10.0.0.0/8
    Require ip 203.0.113.25
</Location>
```

Remplace les adresses par le réseau de l'établissement et par les IP publiques à laisser entrer, puis applique le changement :

```bash
sudo apache2ctl configtest && sudo systemctl reload apache2
```

Depuis toute autre adresse, Apache répond « Forbidden » (403). `actualizar.sh` ne touche pas à ce fichier, mais `instalar.sh` le réécrit : si tu le relances, refais le changement.

## Problèmes fréquents

| Ce qui se passe | Que faire |
| --- | --- |
| Le navigateur n'autorise ni la caméra ni le micro | Entre par `https://`, pas par `http://`. Avec le certificat autosigné, accepte l'avertissement la première fois ou installe `/etc/entrenamodelosml/tls/certificado.pem` comme certificat de confiance sur les ordinateurs |
| « La plateforme ne répond pas encore » à la fin de l'installation | `sudo journalctl -u entrenamodelosml-web -n 50`. S'il dit que le port 8000 est occupé, un autre programme l'utilise : relance `instalar.sh` et il en choisira un autre (voir [ports occupés](installation-existing-server.md#cas-3--ports-occupés)) |
| Apache affiche « 503 Service Unavailable » | Le service web est arrêté : `sudo systemctl restart entrenamodelosml-web` et regarde son journal |
| Un entraînement reste « en attente » | `sudo systemctl status entrenamodelosml-trabajador`. Le tableau d'administration (onglet *Serveur*) montre si les processus d'entraînement donnent signe de vie |
| J'ai changé les processus d'entraînement dans le tableau de bord et rien ne change | `sudo systemctl restart entrenamodelosml-trabajador` |
| Erreur 413 en important un gros .zip | La limite d'Apache est de 1 Go (`LimitRequestBody` dans le site). La plateforme applique en plus le quota du projet |
| pip échoue avec `CERTIFICATE_VERIFY_FAILED` | Le réseau de l'établissement inspecte HTTPS. Copie son certificat dans `/usr/local/share/ca-certificates/`, exécute `sudo update-ca-certificates` et recommence avec `sudo PIP_CERT=/etc/ssl/certs/ca-certificates.crt ./instalacion/instalar.sh` |
| `certbot` n'obtient pas le certificat | Le domaine doit pointer vers l'IP publique de l'établissement et le routeur doit transmettre le port 80 au serveur. Vérifie de l'extérieur (par exemple, avec les données mobiles) que `http://ml.micentro.es` arrive |
| Il n'y a plus de place sur le disque | Les données sont dans `/var/lib/entrenamodelosml`. Regarde les anciennes sauvegardes (`copias/`) et l'expiration des projets dans le tableau de bord |
| J'ai oublié le mot de passe de l'administrateur | `sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml crear-admin otro_admin` crée un autre administrateur ; avec lui, tu peux changer le mot de passe du premier |

Journaux :

- La plateforme écrit dans le journal de systemd (`journalctl -u entrenamodelosml-web` et `-u entrenamodelosml-trabajador`) et dans `/var/lib/entrenamodelosml/registros/entrenamodelosml.log`. L'activité des utilisateurs est à part, dans `registros/auditoria-AAAA-MM.log` (voir [Audit](administration.md#audit)).
- L'installation est consignée dans `/var/log/entrenamodelosml-instalacion.log`.
- Apache écrit dans `/var/log/apache2/entrenamodelosml-*.log`.
