# micro:bit 5. Journal sportif

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/microbit/5-registro-deportivo.md) fait foi.

**Niveau :** 3e et lycée · **Durée :** 3 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** accéléromètre

La carte note chaque seconde ce que fait la personne qui la porte. Ensuite, on analyse les données dans un tableur. Adaptée d'[AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/), de la Fondation Micro:bit.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Immobile** | Debout, assis et avec le bras dans différentes postures |
| **Marcher** | Une série lentement, une normalement et une vite |
| **Courir** | En ligne droite et avec des virages, dans la cour ou au gymnase |

Carte au poignet gauche, comme une montre, avec le logo vers le haut.

## Programme

Avant de le coller, ajoute l'extension d'enregistrement : dans MakeCode, **Extensions** et **datalogger**. Sans elle, le programme donne une erreur.

```javascript
let enregistre = false
let activite = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("activite")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    enregistre = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    enregistre = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    enregistre = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("activite")
})
loops.everyInterval(1000, function () {
    if (enregistre) {
        activite = -1
        if (miModelo.seDetecta(ClaseML.Immobile)) {
            activite = 0
        } else if (miModelo.seDetecta(ClaseML.Marcher)) {
            activite = 1
        } else if (miModelo.seDetecta(ClaseML.Courir)) {
            activite = 2
        }
        datalogger.log(datalogger.createCV("activite", activite))
    }
})
```

- **A** commence à noter, **B** arrête et **A+B** efface les données. Dans le tableau, 0 veut dire immobile, 1 marcher, 2 courir et -1 « je ne sais pas ».
- Charger le programme efface les lignes présentes sur la carte : télécharge d'abord le CSV qui t'a servi à entraîner.

## Analyser les données

1. Branche la carte, ouvre **MY_DATA.HTM** dans le lecteur **MICROBIT** et télécharge le CSV.
2. Ouvre-le dans un tableur. Si les activités sont dans la colonne B, `=NB.SI(B:B;1)` donne les secondes de marche.
3. Trace un graphique de l'activité au fil du temps.

## Vérification

Suis un plan au chronomètre : 30 secondes immobile, 60 en marchant et 30 en courant. Compare les secondes du tableau avec le plan.

## Pour réfléchir

- Quelles secondes sortent en « je ne sais pas » ? Coïncident-elles avec les changements d'activité ?
- À qui ces données serviraient-elles ? Qui devrait pouvoir les voir ?

## Pour aller plus loin

- Enregistre une gardienne et une milieu de terrain pendant un match, avec leur accord, et compare leurs graphiques.
- Ajoute une classe à toi, tirée d'un sport, comme **Lancer**.
