# micro:bit 4. Interrupteur de lumière

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/microbit/4-interruptor-luz.md) fait foi.

**Niveau :** 4e-2de · **Durée :** 2 ou 3 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** accéléromètre et micro

Avec la carte au poignet, taper dans les mains allume la lumière et un salut l'éteint. Adaptée d'[AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/), de la Fondation Micro:bit. L'original n'utilise que l'accéléromètre : ici, on ajoute le micro, car on entend aussi les claquements de mains.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Clap** | Taper dans les mains sans arrêt pendant les 10 secondes, certaines séries fort et d'autres doucement |
| **Salut** | Agiter la main d'un côté à l'autre sans s'arrêter |
| **Immobile** | Main immobile, vers le haut et vers le bas. Enregistre une série avec des gens qui parlent à côté |

Carte au poignet, comme une montre. Chaque ligne résume une seconde : s'il n'y a aucun clap pendant cette seconde, la ligne est fausse. Il faut donc répéter le geste pendant l'enregistrement, et aussi à l'utilisation.

## Programme avec une carte

C'est l'écran de la carte qui sert de lumière.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Clap, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Salut, function () {
    basic.clearScreen()
})
```

## Programme avec deux cartes

La carte du poignet reconnaît le geste et l'envoie par radio. Choisis un groupe radio différent pour chaque binôme.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Clap, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("allumer")
})
miModelo.alEmpezar(ClaseML.Salut, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("eteindre")
})
miModelo.alEmpezar(ClaseML.Immobile, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

L'autre carte sert de lampe. Son programme va dans un nouveau projet MakeCode, sans modèle :

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "allumer") {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            `)
    } else if (receivedString == "eteindre") {
        basic.clearScreen()
    }
})
```

## Vérification

Fais 10 fois chaque geste, dans le désordre, et note si la lumière fait ce qu'elle doit. Ensuite, garde la carte 2 minutes en vivant normalement. Combien de fois s'allume-t-elle toute seule ?

## Pour réfléchir

- Un interrupteur mural ne se trompe jamais. Pour qui celui-ci peut-il être mieux ?
- Quelles colonnes le modèle utilise-t-il le plus, celles du mouvement ou celles du son ? Regarde leur importance dans la fiche.
- Que se passe-t-il si une personne à côté tape dans ses mains ?

## Pour aller plus loin

- Entraîne un autre projet avec l'accéléromètre seul et compare les réussites.
- Ajoute un geste qui baisse la luminosité de moitié.
- Télécharge le projet avec le [mot d'activation](../../microbit.md#le-mot-dactivation) et allume la lumière en disant « música ». Lequel se trompe le moins, le mot ou le clap ?
