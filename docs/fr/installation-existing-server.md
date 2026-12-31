# Installer sur un serveur déjà utilisé

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../instalacion-servidor-existente.md) fait foi.

*English: [en/installation-existing-server.md](../en/installation-existing-server.md).*

Ce guide est destiné à une machine qui a déjà d'autres services : un site dans Apache, un MySQL administré par quelqu'un d'autre, Icecast sur le port 8000… Il complète l'[installation classique](installation-classic.md). L'installateur ne modifie ni les sites Apache existants, ni les autres bases de données, ni les programmes qui occupent des ports.

| Ton cas | Va à |
|---|---|
| Apache sert déjà un site, **sans HTTPS** | [Cas 1](#cas-1--apache-existe-déjà-sans-https) |
| Apache sert déjà un site, **avec HTTPS** | [Cas 2](#cas-2--apache-existe-déjà-avec-https) |
| Un autre programme utilise le port 8000 (Icecast…), le 80 ou le 443 | [Cas 3](#cas-3--ports-occupés) |
| MySQL sans accès root, seulement avec une base de données déjà créée | [Cas 4](#cas-4--mysql-sans-root-avec-une-base-de-données-déjà-créée) |

Les cas peuvent se combiner : les options s'ajoutent dans la même commande. Il y a un [exemple complet](#exemple--tout-à-la-fois).

## Avant de commencer : regarde ce qu'il y a

```bash
sudo ss -ltnp                 # ports ouverts et programme qui utilise chacun
sudo apache2ctl -S            # sites Apache, avec leur nom, leur port et leur fichier
sudo apache2ctl configtest    # doit dire « Syntax OK »
```

Dans la sortie de `ss`, regarde les ports `:80`, `:443`, `:8000` et `:3306` (MySQL).

Garde une copie de la configuration d'Apache avant de toucher à quoi que ce soit :

```bash
sudo cp -a /etc/apache2 /root/apache2-copia-$(date +%F)
```

## Cas 1 : Apache existe déjà, sans HTTPS

Le site existant reste sur `http://` et la plateforme s'ajoute sur `https://`, sur le port 443, qui est libre. Il faut HTTPS, car sans lui le navigateur n'autorise ni la caméra ni le micro.

1. Vérifie que personne n'utilise le 443. Cette commande ne doit afficher aucune ligne, à part l'en-tête :

   ```bash
   sudo ss -ltnp 'sport = :443'
   ```

2. Choisis le nom avec lequel on entrera. Ce peut être celui du serveur lui-même (`aula.centro.lan`) ou un nouveau (`ml.centro.lan`). Un nouveau nom doit être dans le DNS de l'établissement ou dans le fichier `hosts` de chaque ordinateur.

3. Installe :

   ```bash
   sudo ./instalacion/instalar.sh --dominio aula.centro.lan --https autofirmado
   ```

   Tu verras « Apache ya sirve otros sitios, que no se tocan », avec leur liste.

4. Vérifie les deux sites : `http://aula.centro.lan/` est celui de toujours et `https://aula.centro.lan/` est la plateforme.

Ce qui change dans Apache :

- `sites-available/entrenamodelosml.conf` est ajouté et activé.
- Les modules `proxy`, `proxy_http`, `headers`, `rewrite`, `expires` et `ssl` sont activés. Si l'autre site a des fichiers `.htaccess` avec des règles `rewrite` qui ne faisaient rien avant, elles s'appliqueront désormais.
- Apache se recharge sans couper les connexions. S'il n'accepte pas la nouvelle configuration, l'installateur la retire et s'arrête.

Avec un nouveau nom, `http://ml.centro.lan/` mène tout seul à `https://`. Avec le nom déjà utilisé par l'autre site, il n'y a pas de redirection, car `http://` lui appartient toujours : donne l'adresse complète, avec `https://`.

Si le serveur a un domaine public et que tu veux un certificat de Let's Encrypt, utilise un nom qui n'a pas d'autre site : `--dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es`.

## Cas 2 : Apache existe déjà, avec HTTPS

Le port 443 est déjà à Apache, et Apache peut y servir plusieurs sites si chacun a son nom. Il y a deux options.

### Option A : un nom à elle (conseillée)

1. Crée dans le DNS un nom pour la plateforme, par exemple `ml.micentro.es`, qui pointe vers le même serveur.
2. Choisis le certificat :

   - **Celui que tu as déjà**, s'il vaut aussi pour ce nom (par exemple, s'il est pour `*.micentro.es`). Pour voir ses fichiers et ses noms :

     ```bash
     sudo grep -rn SSLCertificate /etc/apache2/sites-enabled/
     sudo openssl x509 -noout -ext subjectAltName -in /ruta/del/certificado.pem
     ```

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es \
       --certificado /etc/ssl/micentro/fullchain.pem \
       --clave-certificado /etc/ssl/micentro/clave.pem
     ```

   - **Un nouveau de Let's Encrypt**, si le serveur est visible depuis internet :

     ```bash
     sudo ./instalacion/instalar.sh --dominio ml.micentro.es --https letsencrypt --correo tic@micentro.es
     ```

   - **Autosigné**, pour le réseau de l'établissement : `--https autofirmado`. Le navigateur avertira la première fois.

3. Entre sur `https://ml.micentro.es/` et vérifie que le site de toujours est encore à son adresse.

### Option B : le même nom, sur un autre port

Si tu ne peux pas créer de noms dans le DNS, la plateforme peut aller sur le même nom avec un autre port, et avec le même certificat :

```bash
sudo ./instalacion/instalar.sh --dominio www.micentro.es --puerto-web 8443 \
  --certificado /etc/letsencrypt/live/www.micentro.es/fullchain.pem \
  --clave-certificado /etc/letsencrypt/live/www.micentro.es/privkey.pem
```

On entre sur `https://www.micentro.es:8443/`. La caméra et le micro marchent comme sur le 443.

- S'il y a un pare-feu, ouvre le port : `sudo ufw allow 8443/tcp`. Si on entre de l'extérieur, redirige-le aussi sur le routeur.
- Le certificat est utilisé là où il est, sans le copier. Quand il est renouvelé, Apache doit se recharger ; certbot le fait déjà s'il a été utilisé avec Apache.

Si tu n'indiques pas `--puerto-web` et que le nom est déjà utilisé par un autre site, l'installateur propose le premier port libre à partir du 8443.

La plateforme ne peut pas être installée dans un sous-dossier (`https://www.micentro.es/ml/`) : elle a besoin d'un nom ou d'un port à elle.

## Cas 3 : ports occupés

### Le 8000, sur le serveur

Tu n'as rien à faire. Le 8000 est le port interne entre Apache et la plateforme, et il ne se voit pas de l'extérieur. S'il est occupé, l'installateur cherche le suivant libre et le dit :

```
! el puerto 8000 lo usa «icecast2»: la plataforma usará el 8001 por dentro (no cambia la dirección de la web)
```

Pour le choisir toi-même, ajoute `--puerto-interno 8010`.

Si l'autre programme est arrivé après et que la plateforme ne démarre plus (« El puerto 8000 ya lo usa otro programa » dans `sudo journalctl -u entrenamodelosml-web -n 20`), relance `instalar.sh` avec les mêmes options. Il change le port dans le service et dans Apache, et conserve les données et la configuration.

### Le 8000, sur une machine de test ou de développement

Au démarrage à la main, la plateforme dit quel port tu peux utiliser :

```
$ venv/bin/entrenamodelosml servir
El puerto 8000 ya lo usa otro programa. Arranca la plataforma en otro: entrenamodelosml servir --puerto 8001
```

```bash
venv/bin/entrenamodelosml servir --puerto 8001     # et ouvre http://localhost:8001
```

Pour savoir qui l'utilise : `sudo ss -ltnp 'sport = :8000'`.

### Le 80 ou le 443, avec un autre serveur web

S'ils sont utilisés par un programme autre qu'Apache (nginx, Caddy, un conteneur), l'installateur s'arrête avant de changer quoi que ce soit et dit lequel. Tu peux :

- arrêter ce programme, s'il ne sert plus : `sudo systemctl disable --now nginx` ;
- utiliser le [paquet Docker](installation-docker.md) avec d'autres ports : `EMML_PUERTO_HTTP=8080` et `EMML_PUERTO_HTTPS=8443` dans `.env`.

## Cas 4 : MySQL sans root, avec une base de données déjà créée

1. Demande à la personne qui administre MySQL ces données : serveur (et port, si ce n'est pas le 3306), nom de la base de données, utilisateur et mot de passe. L'utilisateur a besoin de ces droits **sur cette base de données** :

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
     ON colegio.* TO 'aula'@'localhost';
   ```

2. Choisis un **préfixe** si la base de données est partagée avec d'autres applications. Il se place devant le nom de toutes les tables : avec `ml_`, la table `usuarios` s'appelle `ml_usuarios`. Il faut de 1 à 20 lettres minuscules, chiffres ou `_`, en commençant par une lettre. La plateforme ne crée pas de vues, les tables suffisent donc.

3. Installe. Avec le mot de passe dans une variable, il n'apparaît pas dans la liste des processus :

   ```bash
   read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE       # écris le mot de passe et appuie sur Entrée
   sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh --bd mysql --mysql-existente \
     --mysql-servidor localhost --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
   ```

   Avec un autre serveur ou un autre port : `--mysql-servidor bd.centro.lan:3307`. Si tu exécutes `sudo ./instalacion/instalar.sh` sans options, l'installateur demande aussi ces données.

4. Avant d'enregistrer la configuration, l'installateur vérifie la connexion et les droits avec deux tables d'essai, qu'il efface ensuite. Si quelque chose échoue, il dit quoi et tu peux relancer la commande.

Voici le résultat dans `/etc/entrenamodelosml/config.toml` :

```toml
[base_datos]
url = "mysql+pymysql://aula:CONTRASEÑA@localhost/colegio?charset=utf8mb4"
prefijo = "ml_"
```

Si tu modifies l'`url` à la main, les signes spéciaux du mot de passe doivent être codés : `@` devient `%40`, `/` devient `%2F`, `:` devient `%3A`, `#` devient `%23` et `%` devient `%25`.

### Vérifier la base de données

```bash
sudo -u entrenamodelosml ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml \
  /opt/entrenamodelosml/venv/bin/entrenamodelosml probar-bd
```

| Message | Que faire |
|---|---|
| `Access denied for user` | L'utilisateur, le mot de passe ou la machine depuis laquelle on se connecte ne sont pas ceux de MySQL |
| `... command denied to user` | Il manque un droit de la liste ci-dessus |
| `Can't connect to MySQL server` | Le serveur ou le port ne sont pas les bons, MySQL est arrêté ou n'accepte pas les connexions réseau |
| `ya hay tablas de otra aplicación con los mismos nombres` | Mets un préfixe, ou un autre. Aucune table n'a été touchée |

### Avec Docker

Dans `docker/.env`, sans `--profile mysql` :

```bash
EMML_BD_URL=mysql+pymysql://aula:CONTRASEÑA@bd.centro.lan:3306/colegio?charset=utf8mb4
EMML_BD_PREFIJO=ml_
```

Dans un conteneur, `localhost` est le conteneur lui-même : écris le nom ou l'IP du serveur MySQL.

### Si la plateforme marche déjà avec SQLite

Dans Administration → Base de données, écris les données et le préfixe, teste la connexion et migre. Mets ensuite dans `config.toml` les lignes affichées par le tableau de bord et redémarre les services.

### Changer le préfixe plus tard

Si tu changes seulement `prefijo` dans `config.toml`, la plateforme démarre avec des tables neuves et vides. Les sauvegardes ne gardent pas le préfixe, elles permettent donc de transférer les données :

1. Crée une sauvegarde : `sudo /opt/entrenamodelosml/instalacion/copia.sh`.
2. Change `prefijo` dans `config.toml`.
3. Restaure-la : `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Les tables avec l'ancien préfixe restent dans la base de données. Efface-les quand tu auras vérifié que tout marche.

### À la désinstallation

`desinstalar.sh --purgar` n'efface que les tables de la plateforme. La base de données entière n'est effacée que si l'installateur l'a créée et qu'il n'y reste aucune autre table.

## Exemple : tout à la fois

Un serveur avec le site de l'établissement sur `https://www.micentro.es`, Icecast sur le 8000 et une base de données `colegio` partagée. La plateforme va sur `https://ml.micentro.es` :

```bash
read -rs EMML_MYSQL_CLAVE && export EMML_MYSQL_CLAVE
sudo --preserve-env=EMML_MYSQL_CLAVE ./instalacion/instalar.sh \
  --dominio ml.micentro.es \
  --certificado /etc/ssl/micentro/fullchain.pem --clave-certificado /etc/ssl/micentro/clave.pem \
  --bd mysql --mysql-existente --mysql-base colegio --mysql-usuario aula --mysql-prefijo ml_
```

Le port interne (8001) est choisi par l'installateur.

## Problèmes fréquents

| Ce qui se passe | Que faire |
|---|---|
| J'ai installé la 2.0.0rc1 ou une version antérieure et le site qu'il y avait ne s'affiche plus | Ces versions désactivaient le site par défaut d'Apache. Réactive-le : `sudo a2ensite 000-default && sudo systemctl reload apache2`. Exécute ensuite le nouvel `instalar.sh` |
| En entrant, c'est l'autre site qui s'affiche | Entre avec le nom de la plateforme, pas avec l'IP. Regarde dans `sudo apache2ctl -S` quel site répond à ce nom. Un site défini avec une IP (`<VirtualHost 192.168.1.5:443>`) passe avant ceux de `*:443` : remplace-le par `*:443` |
| Le nom est introuvable | Il manque dans le DNS de l'établissement. Pour essayer, ajoute `192.168.1.50 ml.centro.lan` au fichier `hosts` de ton ordinateur |
| « la configuración actual de Apache tiene errores » | Elles datent d'avant l'installation. Corrige-les jusqu'à ce que `sudo apache2ctl configtest` dise « Syntax OK » |
| « no son pareja » en indiquant un certificat | Le certificat et la clé ne vont pas ensemble, ou la clé a un mot de passe |

Pour enlever la plateforme et laisser Apache comme avant : `sudo ./instalacion/desinstalar.sh`. Les autres sites restent actifs.

## Ce qui a été testé

Dans des conteneurs avec Ubuntu 26.04, Apache 2.4.66, Icecast sur le port 8000 et MariaDB avec une base de données `latin1` partagée : les cas 1 à 4, relancer l'installation, mettre à jour et désinstaller. La base de données avec préfixe, aussi avec MySQL 8.4. Let's Encrypt à côté d'autres sites n'a pas été testé, car il faut un domaine public.
