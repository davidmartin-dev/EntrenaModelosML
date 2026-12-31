# Kit micro:bit 2. La boîte qui sent qui la touche

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-microbit/2-caja.md) fait foi.

**Niveau :** 5e-3e · **Durée :** 2 ou 3 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** accéléromètre de la carte, vibration et lumière LDR · **Sorties :** feu tricolore et buzzer

La boîte distingue si on la déplace, si on la frappe ou si on l'ouvre, et ne déclenche l'alarme que quand il le faut. Elle prolonge la situation 5 du kit, *Sistema de alarma para una caja secreta*, qui prévient avec un aimant et un capteur Reed.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

Utilise une boîte opaque avec couvercle. Dedans : la carte avec ses piles, le capteur de vibration collé au fond et la LDR tournée vers le couvercle. Le feu dépasse par un trou.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Au repos** | Fermée et immobile. Une série avec quelqu'un qui marche à côté ou s'appuie sur la table |
| **Déplacée** | Fermée et dans la main : la soulever, la tourner et la porter d'un endroit à l'autre sans arrêt |
| **Frappée** | Fermée, avec de légers coups des phalanges, un ou plus par seconde |
| **Ouverte** | Sans couvercle. Une série avec beaucoup de lumière, une avec peu et une en y mettant la main |

Enregistre depuis le lecteur, avec le câble par un trou : quand la boîte est fermée, on n'atteint pas les boutons.

## Programme

```javascript
let fois = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.AuRepos, function () {
    basic.showNumber(fois)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.Deplacee, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.Frappee, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Ouverte, function () {
    fois += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Vérification

Une personne du groupe fait 12 actions dans le désordre et les autres, sans regarder, disent ce qu'elle a fait d'après le feu et les bips. Ensuite, laisse la boîte dix minutes sur une table où l'on travaille : combien de fausses alertes donne-t-elle ?

## Modèle ou règle ?

Pour savoir si elle est ouverte, un capteur et un « si... alors » suffisent. Et pour distinguer un coup d'un mouvement ? Regardez les deux classes dans le graphique et essayez d'écrire la règle.

## Pour réfléchir

- Que se passe-t-il si quelqu'un l'ouvre dans le noir ?
- Qu'est-ce qui est pire pour cette boîte, une fausse alerte ou un vol sans avertissement ? Changerais-tu la confiance minimale ?

## Pour aller plus loin

- Ajoute le capteur Reed avec l'aimant sur le couvercle. Vérifie d'abord dans le graphique qu'il change : dans nos essais, il n'a pas toujours réagi.
- Bouge un verrou avec le servo quand la boîte est « Au repos ».
