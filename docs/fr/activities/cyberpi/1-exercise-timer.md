# CyberPi 1. Minuteur d'exercice

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/cyberpi/1-temporizador-ejercicio.md) fait foi.

**Niveau :** 5e-4e · **Durée :** 2 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** accéléromètre (sur la carte)

La carte se tient à la main ou se fixe au bras, elle sait si tu bouges et compte les secondes d'exercice.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Exercice** | Courir sur place, faire des sauts écartés et marcher vite : une série pour chaque chose |
| **Repos** | Debout, sur une chaise et en bougeant lentement la main : une série pour chaque chose |

Le câble doit être branché pendant l'enregistrement. Laisse du mou, bouge près de l'ordinateur et demande à quelqu'un de le tenir.

## Programme avec des blocs

```text
quand CyberPi démarre
utiliser le modèle [texte de modele.txt]
mettre la variable « exercice » à 0
répéter indéfiniment
    mesurer et décider (1 seconde)
    montrer la réponse à l'écran
    si <la classe est [Exercice] ?> alors
        ajouter 1 à la variable « exercice »
    montrer « exercice » à l'écran
```

## Programme en Python

```python
exercice = 0


def al_empezar(clase):
    if clase == "Exercice":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global exercice
    if clase == "Exercice":
        exercice += 1
    cyberpi.console.println("Total : %d s" % exercice)
```

Chaque mesure dure une seconde : compter les mesures, c'est compter les secondes, avec un petit retard. Le compte commence à 0 quand on allume la carte.

## Vérification

Allume la carte, fais de l'exercice 30 secondes avec un chronomètre et reste immobile. Note le total et recommence trois fois. De combien s'éloigne-t-il de 30 ?

## Pour réfléchir

- Dans la fiche du modèle, quelle question l'arbre pose-t-il en premier ? Pourrais-tu écrire cette règle toi-même, sans apprentissage automatique ?
- Passe la carte à une autre personne. Est-ce que ça marche encore ?
- Que se passe-t-il si tu fais des flexions sans les avoir enregistrées ?

## Pour aller plus loin

- Sépare « Marcher » et « Sauter » en deux classes et compte chacune.
- Allume les lumières en rouge au-delà de 60 secondes.
