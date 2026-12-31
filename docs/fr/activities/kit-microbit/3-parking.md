# Kit micro:bit 3. Mieux se garer

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-microbit/3-aparcar.md) fait foi.

**Niveau :** 4e-2de · **Durée :** 2 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** ultrasons · **Sorties :** feu tricolore et buzzer

L'assistant ne regarde pas seulement à quelle distance se trouve la voiture, mais aussi comment elle bouge. Il prolonge la situation 9 du kit, *Aparcar con el oído*, qui bipe d'autant plus vite qu'elle est proche.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

Colle le capteur au « mur », à la hauteur d'une boîte à chaussures qui sert de voiture. Marque au sol 20, 100 et 200 cm.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Immobile** | Voiture arrêtée. Une série à 20 cm, une à 100 et une à 200 |
| **Approche lentement** | De 200 à 50 cm en 10 secondes |
| **Approche vite** | De 200 à 20 cm en 3 secondes. Arrête l'enregistrement à l'arrivée et recommence 10 fois |
| **S'éloigne** | De 20 à 200 cm, parfois lentement et parfois vite |

- Commence à bouger la voiture avant d'appuyer sur **A**. À l'arrivée, appuie à nouveau sur **A** pour arrêter : une ligne avec la voiture déjà immobile serait dans la mauvaise classe.
- Quand la voiture est immobile, presque toutes les lignes sont identiques. Déplace-la de quelques centimètres entre deux séries.
- Garde la boîte bien en face : si elle se tourne, l'écho se perd et le capteur indique 400.

## Programme

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Immobile, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.ApprocheLentement, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.ApprocheVite, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.SEloigne, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Mélange les deux idées : le modèle dit comment elle bouge et une règle regarde si elle est près.

## Vérification

Faites 5 fois chaque mouvement, dans le désordre, et notez la réponse. L'avertissement met une à deux secondes. De combien la voiture avance-t-elle pendant ce temps ?

## Modèle ou règle ?

Ici, la règle est une bonne rivale. Essaie avec `eco_cambio` : s'il est très négatif, la voiture approche vite. Écrivez les limites à la main et comparez les réussites avec le même CSV de test. Le modèle en vaut-il la peine ?

## Pour réfléchir

- Que se passe-t-il si une personne passe devant ? Et avec une voiture couverte de tissu ?
- Laisserais-tu une vraie voiture freiner toute seule avec ce modèle ? Que lui demanderais-tu de plus ?

## Pour aller plus loin

- Baisse une barrière avec le servo quand la voiture « Approche vite ».
- Enregistre aussi une personne qui marche et ajoute une classe pour elle.
