# CyberPi 2. La boîte surveillée

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/cyberpi/2-caja-vigilada.md) fait foi.

**Niveau :** 5e-3e · **Durée :** 2 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** distance et lumière

Les capteurs sont dans une boîte avec couvercle et la carte, dehors. Elle sait si la boîte est fermée, ouverte ou si quelqu'un y a mis la main, et compte combien de fois on l'a ouverte.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

Colle les deux capteurs au fond de la boîte, tournés vers le couvercle, et fais passer le câble par un trou.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Fermée** | Couvercle en place. Une série avec la lumière de la salle allumée, une éteinte et une avec un petit objet à l'intérieur |
| **Ouverte** | Sans couvercle. Une série près de la fenêtre, une loin et une avec le store baissé |
| **Main dedans** | La main qui entre et bouge à différentes hauteurs, sans toucher les capteurs |

Avec le couvercle, les valeurs ne changent presque pas et beaucoup de lignes seront identiques. Bouge un peu le couvercle ou la boîte entre deux lignes.

## Programme avec des blocs

```text
quand CyberPi démarre
utiliser le modèle [texte de modele.txt]
mettre la variable « fois » à 0
répéter indéfiniment
    mesurer et décider (1 seconde)
    montrer la réponse à l'écran
    si <[Main dedans] vient de commencer ?> alors
        allumer les lumières en rouge
        ajouter 1 à la variable « fois »
    si <la classe est [Fermée] ?> alors
        éteindre les lumières
    montrer « fois » à l'écran
```

## Programme en Python

```python
fois = 0


def al_empezar(clase):
    global fois
    if clase == "Main dedans":
        fois += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Ouverte":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Mains: %d" % fois)
```

`al_empezar` et **… vient de commencer ?** n'agissent qu'au changement de classe. C'est pourquoi une main qui reste dix secondes dedans compte une seule fois.

## Vérification

Écris une liste dans le désordre avec 5 fois chaque situation. Une personne la lit, une autre la réalise et une autre note ce que dit la carte. Ensuite, change la boîte de place et recommence.

## Pour réfléchir

- Un seul capteur suffirait-il ? Entraîne un autre projet avec la lumière seule et compare les réussites.
- Que se passe-t-il la nuit, lumière éteinte ? L'avais-tu enregistré ?
- Dans quels cas serait-il injuste de surveiller quelqu'un ainsi, sans prévenir ?

## Pour aller plus loin

- Ajoute la classe « Boîte vide » pour prévenir si on a pris l'objet.
- Montre à l'écran la distance mesurée : `valores["distancia"]` ou **valeur mesurée de [distance]**.
