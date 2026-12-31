# Activité 1. Un assistant qui comprend

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../actividades/01-asistente-texto.md) fait foi.

**Niveau :** 5e et 4e · **Durée :** 2 séances de 50 minutes · **Organisation :** en binômes · **Type de projet :** textes

Les élèves entraînent un modèle qui reconnaît l'intention d'une phrase (saluer, dire au revoir, demander de l'aide ou remercier). Ensuite, ils programment dans TurboWarp un personnage qui répond selon ce qu'on lui écrit.

## Objectifs

- Comprendre qu'un modèle apprend avec des exemples et qu'il se trompe avec ce qu'il n'a pas vu.
- Distinguer entraîner, tester et utiliser un modèle.
- Utiliser la confiance d'un modèle pour décider dans un programme.

## Préparation

- Un projet de textes par binôme. Crée-les toi-même ou distribue le code du groupe.
- Des ordinateurs avec un navigateur et l'accès à [TurboWarp](https://turbowarp.org) (la version de bureau, sans connexion, marche aussi).
- En option : le jeu `ejemplos/texto_asistente` (30 phrases en espagnol par classe), pour comparer à la fin avec un jeu « venu d'ailleurs ».

Instructions pour le projet (à copier et coller) :

```markdown
## Défi : un assistant qui comprend

Crée quatre classes : **saluer**, **dire_au_revoir**, **demander_aide** et **remercier**.

1. Écris au moins **15 phrases différentes** dans chaque classe. Invente : soutenues, familières, courtes, longues, avec des fautes…
2. Entraîne avec *Compte des mots* et teste avec de nouvelles phrases dans **3. Tests**.
3. Note trois phrases où il se trompe.
4. Télécharge-le pour **TurboWarp** et fais répondre ton personnage.
```

## Séance 1 : données, entraînement et tests

1. **(10 min) Démarrage.** Demande à la classe comment un ordinateur saurait que « hé, ça va ! » est une salutation. Recueille des idées : une liste de mots ? Et si j'écris « coucou » ? Présente l'idée d'apprendre avec des exemples.
2. **(20 min) Données.** Chaque binôme entre dans son projet, crée les quatre classes et écrit ses phrases. Insiste sur la variété.
3. **(10 min) Entraîner.** Dans **2. Générer le modèle**, avec *Compter les mots (Naive Bayes)*. Il faut quelques secondes. Ouvrez la fiche : quel est le pourcentage de réussite ? Quelles classes confond-il ?
4. **(10 min) Tester.** Dans **3. Tests**, en activant « tester pendant la saisie ». Chaque binôme cherche des phrases qui trompent le modèle et les note.

## Séance 2 : améliorer et utiliser

1. **(10 min) Améliorer.** Ajoutez des exemples semblables aux phrases ratées et entraînez à nouveau. Comparez le nouveau modèle au précédent dans **Tests** (*Comparer avec un autre modèle*).
2. **(25 min) TurboWarp.** Dans **4. Téléchargements → TurboWarp**, téléchargez le .zip et suivez les **Instructions** : ouvrir le projet d'exemple (`Fichier → Importer depuis votre ordinateur`, en acceptant l'extension **sans sandbox**) ou charger l'extension dans votre propre projet (bouton des extensions → **Extension personnalisée** → onglet **Fichier**). Défis :
   - Le personnage demande avec « demander et attendre », reconnaît la `réponse` avec `reconnaître le texte [réponse]` et dit autre chose selon la `classe reconnue`.
   - Si la `confiance de [classe reconnue]` est inférieure à 60, il dit « Je ne t'ai pas compris ».
3. **(15 min) Mise en commun.** Questions :
   - Quelles phrases trompaient le modèle ? Pourquoi se trompait-il, à votre avis ?
   - Si toutes les phrases de « saluer » sont écrites par la même personne, comprendra-t-il quelqu'un d'autre ?
   - Quelle est la différence entre cet assistant et un autre qui cherche seulement le mot « bonjour » ?

## Pour aller plus loin

- Ajouter une classe **autre_chose** avec des phrases qui ne sont d'aucune des quatre, pour que l'assistant sache dire qu'il n'a pas compris.
- Essayer *Mots importants (régression logistique)* et comparer avec le compte des mots.
- Échanger les modèles entre binômes : le modèle d'un autre binôme marche-t-il aussi bien avec vos phrases ?

## Évaluation

| Critère | Acquis | En cours |
| --- | --- | --- |
| Données | 4 classes avec 15 phrases variées ou plus | Peu de phrases ou très semblables |
| Tests | Trouve et explique des erreurs du modèle | Ne teste que des phrases déjà présentes |
| Amélioration | Ajoute des exemples choisis et compare les modèles | Entraîne à nouveau sans rien changer |
| Programme | Le personnage répond et utilise la confiance | Le personnage répond toujours la même chose |
| Réflexion | Relie les erreurs aux exemples | N'explique pas les erreurs |
