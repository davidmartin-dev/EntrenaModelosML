# CyberPi 3. J'arrose la plante ?

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/cyberpi/3-riego.md) fait foi.

**Niveau :** 4e-2de · **Durée :** 2 ou 3 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** humidité du sol et lumière

La carte regarde la terre et la lumière et conseille d'arroser ou non. Si la terre est sèche mais en plein soleil, mieux vaut attendre qu'il baisse, car une partie de l'eau s'évapore.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

Prépare deux pots, l'un avec de la terre sèche et l'autre tout juste arrosé, et une lampe pour faire le soleil. N'enfonce que les pattes du capteur dans la terre : la partie électronique ne doit pas être mouillée.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Arroser** | Terre sèche et peu de lumière. Une série dans chaque zone du pot |
| **Attendre** | Terre sèche et la lampe près du capteur de lumière, à différentes distances |
| **Ne pas arroser** | Terre humide, certaines séries avec la lampe et d'autres sans |

Retire le capteur et replante-le entre deux séries. Pour avoir des valeurs intermédiaires, verse un peu d'eau dans le pot sec et enregistre une autre série : le groupe décide s'il faut encore arroser.

## Programme avec des blocs

```text
quand CyberPi démarre
utiliser le modèle [texte de modele.txt]
certitude minimale [70] %
répéter indéfiniment
    mesurer et décider (1 seconde)
    montrer la réponse à l'écran
    si <la classe est [Arroser] ?> alors
        allumer les lumières en bleu
    sinon
        éteindre les lumières
```

## Programme en Python

Change aussi `SEGURIDAD = 60` en `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Arroser":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Attendre":
        cyberpi.led.on(120, 90, 0)
    elif clase == "Ne pas arroser":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Sol: %d" % valores["suelo"])
```

## Vérification

Essaie avec un pot que tu n'as pas utilisé pour enregistrer. Avant de regarder la carte, chaque personne du groupe dit si elle l'arroserait. Êtes-vous d'accord entre vous ? Et avec la carte ?

## Pour réfléchir

- Dessine l'arbre du modèle. Pose-t-il d'abord une question sur la terre ou sur la lumière ? Pourquoi ?
- Le modèle a appris vos critères. Que se passerait-il s'il avait été enregistré par quelqu'un qui ne connaît pas les plantes ?
- Un cactus et une fougère n'ont pas les mêmes besoins. Le même modèle convient-il ?

## Pour aller plus loin

- Ajoute le capteur de température et d'air (Humiture) et enregistre à des jours différents.
- Laisse la carte sur batterie et note pendant une semaine ce qu'elle conseille.
