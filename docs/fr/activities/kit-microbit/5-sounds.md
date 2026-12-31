# Kit micro:bit 5. Les sons de la classe

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-microbit/5-sonidos.md) fait foi.

**Niveau :** de la 3e au lycée · **Durée :** 2 ou 3 séances de 50 minutes · **Groupes :** de 3 · **Capteurs :** micro de la carte, par hauteur · **Sortie :** ruban de leds (facultatif)

Une lampe qui s'allume et s'éteint quand on tape dans ses mains, et qui ne se laisse pas tromper par le bruit de la classe.

Lis d'abord les [étapes communes](README.md#étapes-communes) et [Reconnaître des sons](../../microbit-kit.md#reconnaître-des-sons).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Clap** | Taper dans ses mains sans arrêt, au moins une fois par seconde. Une série près, une à deux mètres et une avec une autre personne |
| **Sifflet** | Souffler sans arrêt, avec de courtes pauses pour respirer. Une flûte convient |
| **Voix** | Parler normalement. Une voix différente à chaque série |
| **Silence** | Sans parler, avec le bruit de fond de la salle |
| **Bruit de classe** | Bouger des chaises, ouvrir un sac, marcher et plusieurs personnes qui parlent au loin |

Relayez-vous avec les autres groupes pour enregistrer : le micro entend toute la classe.

## Programme

```javascript
let allumee = false
function lampara() {
    if (allumee) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Clap, function () {
    allumee = !(allumee)
    lampara()
})
miModelo.alEmpezar(ClaseML.Sifflet, function () {
    allumee = false
    lampara()
})
```

Le programme ne bipe pas et ne bouge pas le servo : le micro les entendrait.

## Vérification

1. Faites 20 fois chaque son, dans le désordre, et regardez dans le lecteur ce que répond la carte. Attendez deux secondes entre deux sons.
2. Laissez la carte dix minutes pendant que la classe travaille. Combien de fois s'allume-t-elle toute seule ?

## Modèle ou règle ?

Un interrupteur sonore classique regarde seulement si le son est fort. Que fait-il quand un livre tombe ? Regardez dans le graphique quelles bandes montent avec le sifflet et avec la voix.

## Pour réfléchir

- Si tu enlèves la classe « Bruit de classe » et que tu entraînes à nouveau, que répond la carte quand quelqu'un traîne une chaise ?
- La carte ne garde pas ce qu'on dit. Comment le prouverais-tu à quelqu'un qui se méfie ?

## Pour aller plus loin

- Monte la confiance minimale à 80. Se trompe-t-elle moins ? Répond-elle moins ?
- Compare ces claps avec ceux de l'[interrupteur de lumière](../microbit/4-light-switch.md), qui utilise l'accéléromètre au poignet.
