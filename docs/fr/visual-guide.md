# Guide visuel

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../guia-visual.md) fait foi.

Tous les écrans d'EntrenaModelosML, dans l'ordre où on les utilise et regroupés selon qui peut les voir. Chaque capture est accompagnée d'un court commentaire ; les détails sont dans le [manuel de l'enseignant](teacher-manual.md), le [guide des élèves](student-guide.md) et le [panneau d'administration](administration.md).

## Qui voit chaque partie

| Partie | Élèves | Enseignant | Direction | Administration |
| --- | :-: | :-: | :-: | :-: |
| [1. Écrans sans connexion](#1-écrans-sans-connexion) | ✓ | ✓ | ✓ | ✓ |
| [2. Le projet : données, modèle, tests et téléchargements](#2-le-projet) | ✓ (le leur) | ✓ (ceux de ses groupes) | ✓ (ceux de son établissement) | ✓ (tous) |
| [3. Enseignant : tableau de bord, groupes et projets](#3-enseignant) | | ✓ | ✓ | ✓ |
| [4. Direction : Mon établissement](#4-direction) | | | ✓ | ✓ (depuis *Établissements*) |
| [5. Administration](#5-administration) | | | | ✓ |

Les élèves entrent avec le nom et le mot de passe de leur projet, sans compte ni e-mail. Les autres se connectent avec un identifiant et un mot de passe depuis **Accès enseignants**.

Les établissements, les personnes et les projets des captures sont inventés. Les noms des classes (« margarita », « andando »…) sont écrits par chaque projet, ils ne changent donc pas avec la langue.

## 1. Écrans sans connexion

### Page d'accueil

À gauche, on entre dans un projet existant. À droite, on en crée un nouveau avec le code donné par l'enseignant ; l'administration peut retirer ce formulaire. Le lien **Accès enseignants** se trouve en dessous.

![Page d'accueil](../img/guia/fr/01-portada.webp)

### Créer un projet avec le code du groupe

Le code rattache le projet au groupe de l'enseignant. Il faut choisir ce qu'on va reconnaître (textes, images, sons ou nombres), et cela ne peut plus être changé. Mieux vaut noter le nom et le mot de passe : sans eux, impossible d'y revenir.

![Créer un nouveau projet](../img/guia/fr/05-crear-proyecto.webp)

### Pied de page : langue, thème et couleurs

Il est présent sur tous les écrans. Ce qu'on choisit ici n'est enregistré que dans ce navigateur et prime sur le profil de l'enseignant.

![Pied de page](../img/guia/fr/02-pie.webp)

Voici le style **En couleur**, où chaque étape a sa couleur, avec le thème clair et avec le thème sombre :

![Style en couleur avec le thème clair](../img/guia/fr/06-estilo-color.webp)

![Style en couleur avec le thème sombre](../img/guia/fr/07-estilo-oscuro.webp)

### À propos et Conditions d'utilisation

![À propos d'EntrenaModelosML](../img/guia/fr/03-acerca.webp)

Les conditions disent ce qui est enregistré, où et pendant combien de temps. C'est une bonne lecture à faire en classe avant de commencer.

![Conditions d'utilisation et confidentialité](../img/guia/fr/04-terminos.webp)

## 2. Le projet

Voici ce que les élèves voient dans leur projet. L'enseignant, la direction et l'administration voient la même chose en l'ouvrant. Les quatre étapes sont toujours en haut et on peut passer de l'une à l'autre.

### Instructions de l'enseignant

Elles s'affichent d'elles-mêmes à la première entrée. Ensuite, on les ouvre avec le bouton **Instructions**.

![Instructions du projet](../img/guia/fr/10-instrucciones.webp)

### Étape 1. Données

#### Images

Les classes sont à gauche, avec leur nombre d'exemples. À droite, les exemples de la classe choisie. En haut, l'espace utilisé et les boutons pour importer un .zip, exporter le projet et ouvrir la corbeille. Le bandeau jaune donne des conseils selon les données présentes.

![Classes et exemples d'images](../img/guia/fr/11-datos-imagen.webp)

Quand on coche des exemples, les boutons pour les déplacer vers une autre classe ou les mettre à la corbeille s'activent. On peut aussi les faire glisser vers une autre classe.

![Exemples cochés à déplacer ou à jeter](../img/guia/fr/12-seleccionar-mover.webp)

**Caméra** ouvre cette fenêtre. **Prendre une photo** en prend une ; avec **Rafale**, on en prend quatre par seconde tant qu'on reste appuyé.

![Prendre des photos avec la caméra](../img/guia/fr/13-camara.webp)

#### Sons

Chaque exemple dure une seconde et s'écoute avec son bouton ▶. Un long enregistrement est découpé en morceaux d'une seconde ou, si on coche la case, en un par mot.

![Classes et exemples de sons](../img/guia/fr/14-datos-sonido.webp)

![Enregistrer avec le micro](../img/guia/fr/15-microfono.webp)

#### Textes

On écrit ou on colle une phrase par ligne, ou on envoie un fichier .txt ou .csv. Les phrases répétées sont écartées.

![Classes et exemples de textes](../img/guia/fr/16-datos-texto.webp)

#### Nombres (capteurs)

Chaque exemple est une ligne de mesures. La première ligne fixe le nombre de colonnes. Les noms des colonnes se changent avec le crayon.

![Classes et lignes de nombres](../img/guia/fr/17-datos-numeros.webp)

![Noms des colonnes](../img/guia/fr/18-columnas.webp)

### Recueillir des données avec des cartes

Les projets de nombres ont quatre boutons de plus, un par carte : **micro:bit V2**, **CyberPi**, **kit Arduino** et **kit micro:bit**. Ils sont tous expérimentaux. Le chemin est toujours le même :

1. On crée les classes dans le projet.
2. On choisit les capteurs et on télécharge le programme pour la carte.
3. La carte mesure une ligne par seconde et lui donne la classe choisie.
4. On enregistre un fichier CSV et on l'envoie avec **Importer**. Chaque ligne va toute seule dans sa classe.

![Boutons des cartes dans un projet de nombres](../img/guia/fr/20-botones-placas.webp)

**micro:bit V2.** Avec une seule carte, les lignes sont enregistrées dans sa mémoire. Sous les capteurs, on voit les colonnes qu'aura chaque ligne. Plus dans [micro:bit V2](microbit.md).

![Enregistrer avec une micro:bit](../img/guia/fr/21-microbit-una-placa.webp)

Avec deux cartes, l'une mesure et envoie par radio et l'autre, reliée à l'ordinateur, enregistre. On peut ainsi utiliser aussi les boutons A et B comme données. Le groupe radio doit être différent pour chaque binôme de la classe.

![Enregistrer avec deux micro:bit par radio](../img/guia/fr/22-microbit-dos-placas.webp)

**CyberPi.** Fonctionne avec n'importe quelle combinaison de capteurs de la carte, modules mBuild, caméra et mBot2. S'il y a plusieurs modules identiques, on indique combien. Plus dans [CyberPi](cyberpi.md).

![Enregistrer avec CyberPi](../img/guia/fr/23-cyberpi.webp)

**Kit Arduino UNO R4 WiFi.** À côté de chaque capteur, on lit sur quel port il va. Le téléchargement contient le programme, le lecteur et une page avec les branchements. Plus dans [kit Arduino](arduino-kit.md).

![Enregistrer avec le kit Arduino](../img/guia/fr/24-kit-arduino.webp)

**Kit micro:bit.** Mélange les modules du kit et les capteurs de la carte elle-même, et répartit les broches. Plus dans [kit micro:bit](microbit-kit.md).

![Enregistrer avec le kit micro:bit](../img/guia/fr/26-kit-microbit.webp)

La page **conexiones.html**, fournie avec le téléchargement des kits, dit où brancher chaque module et quelles étapes suivre :

![Branchements du kit](../img/guia/fr/27-conexiones.webp)

Et **lector.html** reçoit les lignes par le câble USB, dessine les mesures en direct et enregistre le CSV. On l'ouvre avec Chrome ou Edge. Sur cette capture, la carte est simulée.

![Lecteur de données de la carte](../img/guia/fr/25-lector-placa.webp)

### Corbeille

Ce qu'on jette ne sert plus à l'entraînement, mais n'est pas supprimé : on peut le restaurer dans sa classe. **Supprimer définitivement** et vider la corbeille sont sans retour. La corbeille occupe aussi de l'espace dans le projet.

![Corbeille du projet](../img/guia/fr/19-papelera.webp)

### Étape 2. Générer le modèle

À gauche, les données qui vont servir. Au centre, les algorithmes pour ce type de données, avec leur niveau : *Pour commencer* ou *Avancé*. Sous le formulaire, on lit combien de temps cela prendra et quand cela commencera. En bas de la page se trouvent les modèles déjà entraînés.

![Générer le modèle](../img/guia/fr/30-generar-modelo.webp)

**Comment apprend-il ?** se déplie dans l'algorithme choisi et l'explique en deux phrases :

![Comment apprend-il ?, déplié](../img/guia/fr/31-como-aprende.webp)

**En savoir plus…** ouvre l'explication complète, avec des conseils sur le moment de l'utiliser :

![Fenêtre « En savoir plus… »](../img/guia/fr/32-saber-mas.webp)

**Afficher les options avancées** ajoute les paramètres de l'algorithme. Chacun a son explication. **Valeurs par défaut** ramène aux valeurs conseillées.

![Options avancées d'un réseau convolutif](../img/guia/fr/33-opciones-avanzadas.webp)

#### Pendant l'entraînement

On peut fermer la page : l'entraînement continue sur le serveur. Les deux boutons servent à mettre en pause et à annuler.

![Entraînement en cours](../img/guia/fr/34-entrenando.webp)

![Entraînement en pause](../img/guia/fr/35-en-pausa.webp)

#### Modèles du projet

Chaque entraînement crée un nouveau modèle et ne supprime pas les précédents. Les icônes de chaque ligne sont : voir la fiche, tester, télécharger, renommer et supprimer.

![Modèles du projet](../img/guia/fr/36-modelos.webp)

**Entraînements récents** garde aussi ceux qui ont été annulés ou qui ont échoué.

![Entraînements récents](../img/guia/fr/37-historial.webp)

### La fiche du modèle

Les réussites sont mesurées avec des exemples que le modèle n'a pas vus en apprenant. Dans la matrice de confusion, chaque ligne est la classe réelle et chaque colonne, la réponse donnée : les erreurs sont hors de la diagonale. À la fin, un cadre permet d'écrire des notes.

![Fiche d'un modèle d'images](../img/guia/fr/40-ficha-modelo.webp)

#### Comment le modèle décide

Les dessins changent selon l'algorithme. Pour les modèles de nombres, ils s'affichent d'eux-mêmes ; pour les autres, il faut appuyer sur **Dessiner le modèle**. Tous se téléchargent en SVG pour servir dans un exposé.

**Arbre.** Chaque case est une question sur une mesure. Quand on choisit une ligne, son chemin est marqué et chaque étape est expliquée.

![Arbre de décision avec le chemin d'une ligne](../img/guia/fr/41-ficha-arbol.webp)

**Importance de chaque colonne.** À quel point le modèle a utilisé chaque mesure. Une colonne à 0 % ne lui a pas servi.

![Importance de chaque colonne](../img/guia/fr/49-importancia-columnas.webp)

**Forêt.** Beaucoup de petits arbres qui votent. En appuyant sur l'un d'eux, on le voit en grand.

![Forêt aléatoire](../img/guia/fr/42-ficha-bosque.webp)

**Réseau de neurones.** Les lignes épaisses pèsent plus et les pointillés soustraient. Avec **Plus de détails**, on voit le calcul complet d'un neurone, pensé pour le lycée.

![Réseau de neurones avec le calcul d'un neurone](../img/guia/fr/43-red-neuronal.webp)

**Carte des zones.** La couleur dit ce que le modèle répondrait en chaque point. Près d'une frontière, un petit changement modifie la réponse. On choisit les deux mesures à croiser.

![Carte des zones d'un arbre](../img/guia/fr/44-mapa-zonas.webp)

Pour le modèle des voisins, la carte montre aussi les lignes les plus proches de celle qu'on teste :

![Carte des zones des plus proches voisins](../img/guia/fr/45-vecinos.webp)

**Mots.** Ceux qui poussent le plus vers chaque classe. S'il en apparaît un qui ne devrait pas compter, il manque des exemples variés.

![Mots les plus importants de chaque classe](../img/guia/fr/46-palabras.webp)

**Son moyen.** La moyenne des enregistrements de chaque classe. Plus les dessins sont différents, plus c'est facile pour le modèle.

![Son moyen de chaque classe](../img/guia/fr/47-sonido-medio.webp)

**Comment il est fait.** Présent dans tous les modèles : ce qui entre, en quels nombres cela se transforme, comment il décide et ce qu'il répond. S'il y a un réseau, ses couches sont montrées.

![Comment est fait un modèle d'images](../img/guia/fr/48-como-esta-hecho.webp)

### Étape 3. Tests

On teste avec de nouveaux exemples, qui ne sont pas enregistrés dans le projet.

![Tests avec des phrases](../img/guia/fr/50-pruebas-texto.webp)

![Tests avec une photo](../img/guia/fr/51-pruebas-imagen.webp)

Avec la caméra, on peut tester photo par photo ou **en direct** :

![Tests avec la caméra en direct](../img/guia/fr/52-camara-en-vivo.webp)

![Tests avec des sons](../img/guia/fr/53-pruebas-sonido.webp)

Dans les projets de nombres, un CSV avec la colonne « clase » donne les réussites de chaque classe et, en dessous, les lignes ratées :

![Tests avec un fichier CSV](../img/guia/fr/57-pruebas-csv.webp)

#### Comparer deux modèles

Les deux reçoivent la même chose. Dans cet exemple, ils ne sont pas d'accord : l'un voit un tournesol et l'autre une marguerite. C'est le bon moment pour demander pourquoi.

![Comparer deux modèles](../img/guia/fr/54-comparar-modelos.webp)

#### Pourquoi ?

Le bouton **Pourquoi ?** de chaque résultat montre ce qui a pesé dans la réponse : les mots d'une phrase, les parties d'une photo, les moments d'un son ou le chemin d'une ligne.

![Pourquoi ?, avec une phrase](../img/guia/fr/55-porque-texto.webp)

![Pourquoi ?, avec une photo](../img/guia/fr/56-porque-imagen.webp)

### Étape 4. Téléchargements

On choisit le modèle et une carte apparaît pour chaque endroit où on peut l'emporter. Seuls apparaissent ceux qui acceptent cet algorithme.

![Téléchargements d'un modèle de textes](../img/guia/fr/60-descargas.webp)

**Instructions** explique comment utiliser chaque téléchargement :

![Instructions pour TurboWarp](../img/guia/fr/61-descargas-instrucciones.webp)

Les téléchargements pour les cartes de la classe apparaissent quand le modèle est entraîné avec l'algorithme de cette carte :

![Téléchargements d'un modèle pour le kit Arduino](../img/guia/fr/62-descargas-placas.webp)

Une fois le modèle sur la carte, sa page dit quelle classe elle reconnaît à chaque instant. Sur cette capture, la carte est simulée.

![Page qui montre ce que reconnaît la carte](../img/guia/fr/65-placa-reconoce.webp)

![Téléchargement pour micro:bit V2](../img/guia/fr/64-descarga-microbit.webp)

La **page web** est un seul fichier qui s'ouvre d'un double-clic et fonctionne sans internet :

![Page web téléchargée](../img/guia/fr/63-pagina-html.webp)

## 3. Enseignant

### Se connecter

Les comptes sont créés par l'administration ou la direction. S'il existe une nouvelle version de la plateforme, cette page le signale.

![Accès enseignants](../img/guia/fr/70-acceso-docentes.webp)

### Tableau de bord

C'est le panneau principal. En haut, la file des entraînements, avec des boutons pour mettre en pause et annuler. En dessous, combien de projets sont ouverts, l'activité récente, ceux qui n'ont pas servi depuis deux semaines et ceux qui occupent le plus de place. Il se met à jour tout seul.

![Tableau de bord de l'enseignant](../img/guia/fr/78-panel-docente.webp)

### Mes groupes

En choisissant un groupe, on voit ses projets. À côté du **code**, deux boutons permettent de le remplacer et de fermer le groupe aux nouveaux projets. Le projet barré est archivé.

![Mes groupes](../img/guia/fr/71-mis-grupos.webp)

![Nouveau projet avec instructions](../img/guia/fr/72-nuevo-proyecto.webp)

Un .zip avec un dossier par classe, ou un .zip exporté d'un autre projet, devient un nouveau projet :

![Importer un projet depuis un .zip](../img/guia/fr/73-importar-proyecto.webp)

Les icônes de chaque ligne ouvrent des fenêtres comme celles-ci :

![Voir et modifier les instructions](../img/guia/fr/74-editar-instrucciones.webp)

![Déplacer un projet vers un autre groupe](../img/guia/fr/75-mover-proyecto.webp)

![Changer le quota d'un projet](../img/guia/fr/76-cuota-proyecto.webp)

### Mon profil

La langue et le style choisis ici servent aussi dans les projets de ses groupes.

![Mon profil](../img/guia/fr/77-perfil.webp)

### Un projet ouvert par l'enseignant

Il est identique à celui des élèves, avec le lien **Mes groupes** pour revenir.

![Un projet vu par l'enseignant](../img/guia/fr/79-proyecto-docente.webp)

## 4. Direction

Le compte de direction gère un établissement. Il a tout ce qu'a l'enseignant, mais avec les groupes et projets de tout l'établissement, et en plus **Mon établissement**.

### Tableau de bord de l'établissement

![Tableau de bord de la direction](../img/guia/fr/80-direccion-panel.webp)

### Mon établissement : comptes et projets

Ici, on crée les comptes des enseignants, on change leur mot de passe et on désactive des comptes.

![Comptes et projets de l'établissement](../img/guia/fr/81-centro-cuentas.webp)

### Mon établissement : modules et exportateurs

Ce qui est désactivé disparaît des projets de l'établissement. Installer ou retirer des modules revient à l'administration.

![Modules et exportateurs de l'établissement](../img/guia/fr/82-centro-modulos.webp)

### Mon établissement : expiration et quotas

![Expiration et quotas de l'établissement](../img/guia/fr/83-centro-caducidad.webp)

### Mon établissement : sauvegardes

![Sauvegardes de l'établissement](../img/guia/fr/84-centro-copias.webp)

### Mon établissement : audit

Qui a fait quoi et quand, seulement dans son établissement.

![Audit de l'établissement](../img/guia/fr/85-centro-auditoria.webp)

## 5. Administration

### Premier démarrage

Ne s'affiche qu'une fois, en ouvrant la plateforme qui vient d'être installée.

![Créer le compte d'administration](../img/guia/fr/90-instalacion.webp)

### Tableau de bord de toute l'installation

Il ajoute les connexions échouées et le disque du serveur. Avec plus d'un établissement, le sélecteur du haut les montre tous ou un seul.

![Tableau de bord de l'administration](../img/guia/fr/91-admin-panel.webp)

### Comptes et projets

![Comptes et projets de toute l'installation](../img/guia/fr/92-admin-cuentas.webp)

### Établissements

D'ici, on entre dans la vue de chaque établissement, la même que voit sa direction. Avec un seul établissement, la plateforme n'affiche aucun sélecteur.

![Établissements](../img/guia/fr/93-admin-centros.webp)

![Quotas d'un établissement](../img/guia/fr/94-admin-cuotas.webp)

### Modules

Les algorithmes et les exportateurs s'installent en envoyant un .zip. Un algorithme est testé avant d'être activé.

![Installer des modules et liste des algorithmes](../img/guia/fr/95-admin-modulos.webp)

S'il manque des paquets Python à l'un d'eux, c'est écrit en orange et un bouton propose de les installer :

![Exportateurs](../img/guia/fr/96-admin-exportadores.webp)

### Serveur

Utilisation du processeur, de la mémoire et du disque, processus d'entraînement en marche et profil de ressources. Le nombre de processus s'applique au redémarrage du service.

![État du serveur et profil de ressources](../img/guia/fr/97-admin-servidor.webp)

### Expiration

Désactivée au départ. **Voir les projets concernés** montre la liste avant d'enregistrer.

![Expiration des projets](../img/guia/fr/98-admin-caducidad.webp)

### Sauvegardes

Elles se restaurent depuis la console du serveur, avec la commande affichée à la fin.

![Sauvegardes](../img/guia/fr/99-admin-copias.webp)

### Base de données

![Migrer vers MySQL ou MariaDB](../img/guia/fr/100-admin-bd.webp)

### Audit

Avec des filtres par profil, utilisateur, établissement, groupe, module, activité et dates.

![Audit de toute l'installation](../img/guia/fr/101-admin-auditoria.webp)

---

Captures faites avec la version 2.1.2 et des données d'exemple. Les photos de fleurs viennent de « flower_photos » (TensorFlow), sous licence [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) ; celles des tests sont de [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) et [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). Les auteurs des autres figurent dans le fichier `CREDITOS.txt` du jeu d'exemple. Les sons viennent de « Speech Commands » (Google, CC BY 4.0).
