# Manuel de l'enseignant

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../manual-docente.md) fait foi.

EntrenaModelosML permet à tes élèves d'apprendre à un ordinateur à reconnaître des textes, des images, des sons ou des nombres de capteurs. Cela se fait en quatre étapes :

1. Réunir des exemples de chaque **classe** : « chat » et « chien », « bonjour » et « au revoir », « oui » et « non »…
2. **Entraîner** un modèle avec eux.
3. **Le tester** avec de nouveaux exemples.
4. **L'emporter** dans TurboWarp, App Inventor, une carte ESP32 ou Arduino, Python ou une page web.

Tout se passe sur le serveur de l'établissement : les photos et les voix des élèves n'en sortent pas.

Ce manuel explique ce que peut faire l'enseignant. Pour tout voir d'un coup d'œil, il y a le [guide visuel](visual-guide.md), avec des captures de tous les écrans. Pour les élèves, il y a un [guide court](student-guide.md) à distribuer, et dans [activités](activities/README.md) tu trouveras vingt-deux activités de classe toutes prêtes.

## Sommaire

1. [Se connecter](#1-se-connecter)
2. [Groupes et projets](#2-groupes-et-projets)
3. [Ce que font les élèves](#3-ce-que-font-les-élèves)
4. [Suivre le travail de la classe](#4-suivre-le-travail-de-la-classe)
5. [Conseils pour la classe](#5-conseils-pour-la-classe)
6. [Questions fréquentes](#6-questions-fréquentes)

---

## 1. Se connecter

Ouvre dans le navigateur l'adresse donnée par l'administration de la plateforme, par exemple `https://aula-ml.local`. Sur la page d'accueil, les élèves entrent dans leur projet. Toi, appuie en bas sur **Accès enseignants** et connecte-toi avec ton identifiant et ton mot de passe : ton compte est créé par l'administration de la plateforme.

![Page d'accueil](../img/guia/fr/01-portada.webp)

![Accès enseignants](../img/guia/fr/70-acceso-docentes.webp)

- La première fois, change le mot de passe avec **Changer mon mot de passe**.
- Après 5 essais ratés en 10 minutes, le compte est bloqué un moment.
- La langue (espagnol, catalan, basque, galicien, anglais, allemand, français, italien ou portugais), le thème (clair, sombre ou comme le système) et les couleurs (monochrome ou en couleur) se changent en bas à droite. Ce que tu y choisis n'est enregistré que dans ce navigateur.
- Dans **Mon profil**, tu choisis la langue et le style par défaut de tes sessions et des élèves de tes groupes (si quelqu'un en choisit d'autres en pied de page, ce sont les siens qui valent).
- Le pied de page contient aussi « À propos d'EntrenaModelosML » et les « Conditions d'utilisation et confidentialité », à lire de préférence avec la classe.

![Style « En couleur » : chaque étape du projet a sa couleur](../img/guia/fr/06-estilo-color.webp)

## 2. Groupes et projets

### Groupes

Un groupe est une classe : « 4e B », « Robotique 2de »… Crée-le en écrivant son nom dans **Groupes** et en appuyant sur **+**. En choisissant un groupe, tu verras ses projets et son **code**.

![Groupes et projets](../img/guia/fr/71-mis-grupos.webp)

- **Le code du groupe** (par exemple, `WNGBBKQL`) permet aux élèves de créer leurs propres projets depuis la page d'accueil (*Créer un nouveau projet*). S'il circule hors de la classe, génères-en un autre avec le bouton aux flèches : le précédent ne marche plus.
- **Fermer le groupe** : avec le bouton d'à côté, le code ne crée plus de projets, par exemple quand ils y sont tous. Les projets existants continuent de fonctionner et on peut rouvrir le groupe.
- Si tu préfères créer toi-même tous les projets, ne donne pas le code. L'administration de la plateforme peut même retirer ce formulaire de la page d'accueil.

### Projets

Chaque projet a un **nom**, un **type** (textes, images, sons ou nombres) et un **mot de passe** d'au moins 8 caractères. Les élèves entrent avec le nom et le mot de passe, sans compte personnel ni adresse e-mail.

- **Un projet par personne** si chaque élève fait le sien.
- **Un projet par équipe** s'ils travaillent en groupe : ils entrent tous en même temps avec le même mot de passe et voient les changements des autres.

Pour créer un projet, remplis **Nouveau projet** et appuie sur le bouton de création. Les **instructions** sont facultatives. Elles s'écrivent en Markdown (titres avec `##`, listes avec `1.` ou `-`, **gras** avec `**`) et l'onglet **Aperçu** montre le résultat. Les élèves les voient dans une fenêtre en entrant, puis avec le bouton **Instructions**.

![Nouveau projet avec instructions](../img/guia/fr/72-nuevo-proyecto.webp)

Le nom de chaque projet est un lien : en appuyant dessus, tu l'ouvres et tu vois la même chose que les élèves. Voici les icônes de chaque ligne. En laissant la souris sur une icône, son nom apparaît :

| Icône | Ce qu'elle fait |
| --- | --- |
| Document | Voir ou écrire les instructions |
| Crayon | Changer le nom |
| Clé | Changer le mot de passe. Ferme les sessions ouvertes : utile si quelqu'un d'extérieur le connaît |
| Disque | Changer le quota d'espace de ce projet (par défaut, celui de l'établissement) |
| Dossier avec flèche | Déplacer le projet vers un autre groupe (apparaît s'il y en a plus d'un dans l'établissement). Garde les données, les modèles et le mot de passe |
| Boîte | Archiver : le projet passe en lecture seule et personne ne peut y entrer. On peut le restaurer |
| Corbeille | Supprimer pour de bon (n'apparaît que pour les projets archivés) |

La liste a une recherche et on peut choisir combien de projets voir par page.

**Importer un projet depuis un .zip** (en bas, dans le groupe) crée un projet avec les exemples d'un .zip : chaque dossier du .zip est une classe. Cela sert à distribuer un jeu de données tout prêt ou à récupérer un projet exporté une autre année. Les élèves et l'enseignant peuvent **exporter** un projet en .zip depuis sa page de données.

![Importer un projet depuis un .zip](../img/guia/fr/73-importar-proyecto.webp)

## 3. Ce que font les élèves

En ouvrant un projet, tu vois la même chose que tes élèves. Les quatre étapes sont en haut.

### Étape 1 : Données

![Classes et exemples d'images](../img/guia/fr/11-datos-imagen.webp)

- **Classes :** on les crée à gauche, on les renomme avec le crayon et on les ordonne avec les flèches. Il en faut au moins deux, avec deux exemples ou plus chacune.
- **Exemples d'images :** on envoie des fichiers, on les fait glisser sur la page ou on prend des photos avec la **Caméra**. Avec **Rafale**, on prend 4 photos par seconde tant qu'on reste appuyé.

  ![Caméra](../img/guia/fr/13-camara.webp)

- **Exemples de sons :** des fichiers ou le **Micro**. Chaque seconde enregistrée est un exemple. Avec **Enregistrer des mots**, ou en cochant **Garder chaque mot de l'enregistrement comme un exemple** avant d'envoyer un fichier, chaque exemple est un mot entier : il faut laisser une seconde de silence entre deux mots. Mieux vaut avoir une classe « fond » avec du silence et le bruit de la classe.

  ![Classes et exemples de sons](../img/guia/fr/14-datos-sonido.webp)

- **Exemples de textes :** on écrit ou on colle des phrases, une par ligne, ou on envoie des fichiers `.txt`.

  ![Classes et exemples de textes](../img/guia/fr/16-datos-texto.webp)

- **Exemples de nombres** (projets de type *Nombres (capteurs)*) : chaque exemple est une ligne de mesures, par exemple d'un accéléromètre. On les écrit ou on les colle, une par ligne (séparées par des virgules, des points-virgules ou des espaces ; avec le point-virgule, la virgule est décimale), ou on envoie des fichiers `.csv`. La première ligne fixe combien de nombres a chaque ligne ; si le `.csv` a un en-tête, il donne leur nom aux colonnes. Les noms se changent avec le crayon à côté de **Colonnes**.

  ![Classes et lignes de nombres](../img/guia/fr/17-datos-numeros.webp)

  Si le `.csv` a une colonne `clase`, **Importer** place chaque ligne dans sa classe. Avec des cartes micro:bit V2, le bouton **Enregistrer avec micro:bit** (expérimental) prépare le programme qui mesure et crée ce fichier : voir [Enregistrer des données avec micro:bit V2](microbit.md). **Enregistrer avec CyberPi** (expérimental) fait la même chose avec la carte de Makeblock et ses modules : voir [Enregistrer des données avec CyberPi](cyberpi.md). **Enregistrer avec le kit Arduino** (expérimental) concerne l'Arduino UNO R4 WiFi avec les modules du kit scolaire : voir [Kit Arduino](arduino-kit.md). **Enregistrer avec le kit micro:bit** (expérimental) mélange les modules de son kit et les capteurs de la carte : voir [Kit micro:bit](microbit-kit.md).

- **Déplacer et supprimer :** on coche des exemples et on les déplace vers une autre classe ou on les met à la **Corbeille**. Depuis la corbeille, on peut les restaurer ou les supprimer pour de bon.

  ![Corbeille du projet](../img/guia/fr/19-papelera.webp)

- **Doublons :** la plateforme écarte les exemples répétés.
- **Confidentialité :** les photos sont enregistrées sans données de position ni d'appareil.
- En haut, on voit l'**espace utilisé** par le projet et son quota.

### Étape 2 : Générer le modèle

![Générer le modèle](../img/guia/fr/30-generar-modelo.webp)

- Les élèves choisissent un **algorithme**. Ceux marqués *Pour commencer* marchent bien avec peu d'exemples ; les *Avancés* servent à expérimenter ou pour les cartes. Chacun explique comment il apprend dans **Comment apprend-il ?** et dans la fenêtre **En savoir plus…**

  ![Comment apprend-il ?, déplié](../img/guia/fr/31-como-aprende.webp)

- **Afficher les options avancées** montre d'autres paramètres : époques, augmentation des données, exemples réservés à la validation… **Valeurs par défaut** les ramène aux valeurs conseillées.

  ![Options avancées d'un réseau convolutif](../img/guia/fr/33-opciones-avanzadas.webp)

- Avant l'entraînement, on voit combien de temps il prendra et quand il commencera, selon la file du serveur.
- Pendant l'entraînement, on voit la progression. On peut le **mettre en pause**, le **reprendre** ou l'**annuler**. Si le serveur redémarre, l'entraînement continue ensuite tout seul.

  ![Entraînement en cours](../img/guia/fr/34-entrenando.webp)

- Chaque entraînement crée un modèle dans **Modèles du projet**. Les icônes de chaque ligne permettent de voir sa fiche, de le tester, de le télécharger, de le renommer ou de le supprimer.

  ![Modèles du projet](../img/guia/fr/36-modelos.webp)

- La **fiche** dit à quel point il réussit, mesuré avec des exemples que le modèle n'a pas vus en apprenant. Elle montre aussi les réussites par classe et la **matrice de confusion**, qui dit quelles classes il confond. C'est un bon point de départ pour discuter en classe des raisons de ses erreurs.

  ![Fiche du modèle](../img/guia/fr/40-ficha-modelo.webp)

- Dans les projets de nombres, la fiche de l'**arbre de décision** dessine l'arbre : les questions qu'il pose à chaque ligne jusqu'à arriver à une classe. Les arbres et les forêts montrent aussi l'**importance de chaque colonne**, à quel point le modèle l'a utilisée pour décider. C'est la façon la plus directe de voir de l'intérieur comment un modèle décide (voir l'[activité 4](activities/04-movement-sensors.md)).

  ![Arbre de décision dans la fiche](../img/guia/fr/41-ficha-arbol.webp)

#### Comment le modèle décide

La fiche dessine le modèle de l'intérieur. Pour les modèles de nombres, le dessin s'affiche tout seul ; pour les autres, appuie sur **Dessiner le modèle**.

| Dessin | Modèles | Que regarder |
| --- | --- | --- |
| **Arbre** | Arbre de décision | Quelle question il pose d'abord et où les classes se mélangent |
| **Forêt** | Forêt aléatoire | Quels arbres ne sont pas d'accord. Appuie sur l'un d'eux pour le voir en grand |
| **Réseau de neurones** | Petit réseau | Quelles mesures pèsent le plus. La ligne pointillée soustrait |
| **Carte des zones** | Tous ceux de nombres | Quelles lignes sont près d'une frontière |
| **Mots** | Bayes et régression | S'il y a des mots qui ne devraient pas compter |
| **Son moyen** | Tous ceux de sons | Si les classes se distinguent à l'œil |
| **Comment il est fait** | Tous | Ce qui entre, en quoi cela se transforme, comment il décide et ce qu'il répond. S'il y a un réseau, ses couches |

- **Comment il est fait** montre les chiffres du modèle (poids, couches, exemples gardés). Les dessins de ses cartes sont inventés. Si le modèle ne peut pas être lu, par exemple parce que son algorithme a été retiré, c'est le modèle théorique qui s'affiche, sans chiffres.
- **Suis le chemin d'une ligne** montre par où elle passe et explique chaque étape.
- **Plus de détails** ajoute les pourcentages, les poids et le calcul d'un neurone, pour le lycée.
- **Télécharger le dessin** donne un fichier SVG pour un rapport ou une présentation. Il ne perd pas en qualité quand on l'agrandit.
- Les points sont des lignes du projet déjà présentes à l'entraînement. Si tu les supprimes ensuite, elles n'apparaissent plus.

![Réseau de neurones avec le calcul d'un neurone](../img/guia/fr/43-red-neuronal.webp)

![Carte des zones d'un arbre](../img/guia/fr/44-mapa-zonas.webp)

![Comment est fait un modèle d'images](../img/guia/fr/48-como-esta-hecho.webp)

Les autres dessins sont dans le [guide visuel](visual-guide.md#comment-le-modèle-décide).

Dans **Tests**, le bouton **Pourquoi ?** de chaque résultat suit le chemin de cette ligne. Avec du texte, du son ou des photos, il montre quel mot, quel moment ou quelle partie décide. Cela aide à découvrir des tricheries, comme un modèle qui regarde le fond de la photo. Rien de tout cela n'est enregistré sur le serveur.

![Pourquoi ?, avec une photo](../img/guia/fr/56-porque-imagen.webp)

### Étape 3 : Tests

Ici, on vérifie le modèle avec de nouveaux exemples : des fichiers, la caméra (photo par photo ou en direct), le micro (une seconde ou en continu) ou des phrases écrites, qu'on peut aussi tester pendant la saisie. Ce qu'on teste n'est pas enregistré dans le projet.

![Tests avec une image](../img/guia/fr/51-pruebas-imagen.webp)

![Tests avec du texte](../img/guia/fr/50-pruebas-texto.webp)

Dans les projets de nombres, on écrit de nouvelles lignes (s'il y en a plusieurs, chacune est testée) ou on envoie un `.csv`. Si le `.csv` a une colonne « clase », comme celui qu'enregistre une micro:bit, les réussites de chaque classe sont comptées et les lignes ratées sont affichées.

![Tests avec des lignes de nombres](../img/guia/fr/57-pruebas-csv.webp)

Avec **Comparer avec un autre modèle**, on teste deux modèles avec les mêmes entrées, par exemple deux algorithmes, ou le même avant et après l'ajout d'exemples.

![Comparer deux modèles](../img/guia/fr/54-comparar-modelos.webp)

Regarde le pourcentage, pas seulement la classe gagnante. Si le modèle a raison mais avec peu de certitude (par exemple, 44 %), demande pourquoi à la classe : y a-t-il parmi les exemples des photos semblables à celle-ci, avec la même lumière et le même cadrage ?

### Étape 4 : Téléchargements

Le modèle fonctionne hors de la plateforme et sans connexion.

![Téléchargements](../img/guia/fr/60-descargas.webp)

| Destination | À quoi ça sert |
| --- | --- |
| TurboWarp | Extension avec des blocs (« classe reconnue », « confiance »…) et un projet d'exemple |
| App Inventor | Extension `.aix` et une appli d'exemple `.aia` pour le téléphone |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Projet Arduino à téléverser sur la carte (seulement les modèles qui y tiennent ; par exemple, MobileNet 96 pour les images) |
| MicroPython | Module Python pour ESP32 ou Raspberry Pi Pico avec MicroPython, à charger avec Thonny (nombres, et texte avec *compte des mots* ou *mots importants*) |
| micro:bit V2, CyberPi et kits scolaires | Expérimentaux. Programme pour la carte avec le modèle dedans. Ils apparaissent si l'administration a installé leur module : voir [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [kit Arduino](arduino-kit.md) et [kit micro:bit](microbit-kit.md) |
| Bibliothèque Python 3 | Pour un programme sur l'ordinateur ou sur un Raspberry Pi |
| Page web (HTML) | Une page qui s'ouvre d'un double-clic et teste le modèle avec la caméra, le micro ou le clavier |

Chaque destination a un bouton **Instructions** avec les étapes à suivre. Les téléchargements contiennent un `LEEME.md` avec un résumé technique du modèle.

![Instructions de TurboWarp](../img/guia/fr/61-descargas-instrucciones.webp)

## 4. Suivre le travail de la classe

**Tableau de bord** (en haut) résume tes groupes. Il se met à jour tout seul :

- la file d'entraînements de tes projets, avec pause, reprise et annulation ;
- les projets avec des élèves connectés en ce moment et l'activité récente ;
- les projets sans activité depuis 14 jours et ceux qui occupent le plus de place.

![Tableau de bord](../img/guia/fr/78-panel-docente.webp)

Depuis **Mes groupes**, tu peux ouvrir n'importe quel projet pour aider ou vérifier. Tu vois les modèles avec leurs fiches et qui les a entraînés (*enseignant* ou *élèves*).

![Un projet ouvert par l'enseignant](../img/guia/fr/79-proyecto-docente.webp)

### Si tu diriges l'établissement

Quand le serveur accueille plusieurs établissements, chacun a un compte de direction. Avec lui, tu vois en plus **Mon établissement** dans le menu :

- **Comptes et projets** : tu crées les comptes des enseignants de l'établissement, tu réinitialises leur mot de passe ou tu désactives leur compte, et tu vois tous les projets de l'établissement.
- **Modules et exportateurs** : tu peux désactiver dans ton établissement des algorithmes ou des téléchargements que vous ne voulez pas utiliser (par exemple, les expérimentaux). Les installer ou les retirer revient à l'administration du serveur.
- **Expiration et quotas** : combien de jours sans utilisation les projets attendent avant d'être archivés puis supprimés, et combien d'espace occupe l'établissement.
- **Sauvegardes de l'établissement** : une copie des données de l'établissement à télécharger et à garder.
- **Audit** : qui a fait quoi et quand dans ton établissement.

Le **Tableau de bord** et **Mes groupes** te montrent tout l'établissement. Personne d'un autre établissement ne voit rien du tien, ni toi du sien. Les élèves entrent comme d'habitude ; deux établissements peuvent avoir des projets du même nom.

![Mon établissement, vu par la direction](../img/guia/fr/81-centro-cuentas.webp)

## 5. Conseils pour la classe

- **Commence par les textes.** L'entraînement prend quelques secondes et on comprend tout de suite ce qu'est un exemple. Ensuite, les images ; les sons sont le plus difficile.
- **Peu de classes, et bien différentes** au début : 2 ou 3. Ensuite, ajouter une classe qui ressemble à une autre est une bonne expérience.
- **La variété avant la quantité.** Vingt photos avec des fonds, des lumières et des angles différents valent mieux que cent identiques. Pareil pour les voix et les phrases.
- **Une classe « rien » ou « fond ».** Pour la caméra (la table vide) et le micro (silence et bruit de la classe), afin que le modèle sache quand il n'y a rien à reconnaître.
- **Tester avec ce qu'il n'a pas vu.** Dans *Tests*, utilise toujours de nouveaux exemples ou ceux d'une autre personne. La fiche mesure déjà avec des exemples réservés, mais voir l'erreur en direct apprend davantage.
- **Parlez des biais.** Si toutes les photos de « chat » montrent un chat noir, que se passe-t-il avec un chat blanc ? Si une seule personne enregistre les ordres vocaux, est-ce que ça marche avec une autre ?
- **La file est partagée.** Avec 30 projets qui s'entraînent en même temps, chacun attend son tour. L'estimation du temps en tient déjà compte. Pour beaucoup d'images, « k voisins » est presque instantané si on a d'abord entraîné avec MobileNet.
- **Confidentialité.** Évite les photos de visages d'élèves si elles ne sont pas nécessaires. Archive ou supprime les projets en fin d'année ; la plateforme peut le faire toute seule si l'administration active l'expiration.

## 6. Questions fréquentes

**Les élèves ne se souviennent pas du mot de passe du projet.** Change-le avec l'icône de la clé et donne-leur le nouveau.

**La caméra ou le micro ne marchent pas.** L'adresse doit commencer par `https://`. Le navigateur demande l'autorisation la première fois : si elle a été refusée, on la change dans le cadenas de la barre d'adresse.

**Un entraînement reste longtemps « en attente ».** Regarde la file dans le **Tableau de bord** : d'autres projets passent avant. Si rien n'avance, préviens l'administration du serveur.

**« Pour entraîner, il faut au moins deux classes avec 2 exemples ».** Une classe vide ou avec un seul exemple ne compte pas.

**Le modèle réussit très bien sur la fiche mais se trompe dans Tests.** C'est souvent un manque de variété : les exemples de test sont différents de ceux de l'entraînement (autre lumière, autre fond, autre voix). Ajoute des exemples de ce genre et relance l'entraînement.

**Le téléchargement pour la carte n'apparaît pas.** Cet algorithme n'y tient pas, ou le module de cette carte n'est pas installé. Pour les cartes ESP32, entraîne les images avec *MobileNet 96 px* ou avec le *petit réseau convolutif*, et les sons avec le *reconnaisseur de sons (spectrogramme)* ou l'*empreinte du son*. L'Arduino UNO R4 accepte les modèles de nombres et ceux de texte avec *compte des mots* ou *mots importants*. Les cartes de la classe (micro:bit V2 et les kits) ont leur propre algorithme.

**« Il n'y a plus de place dans le projet ».** Vide la corbeille du projet ou supprime les modèles inutilisés. Tu peux aussi augmenter son quota avec l'icône du disque.

**Peut-on l'utiliser à la maison ?** Seulement si le serveur est ouvert sur internet. C'est l'établissement qui décide (voir [l'installation](installation.md#ouvrir-la-plateforme-hors-de-létablissement-nat-et-https)).
