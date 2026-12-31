# micro:bit 2. Minuteur d'activités

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/microbit/2-temporizador-actividades.md) fait foi.

**Niveau :** 5e-3e · **Durée :** 2 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** accéléromètre

La carte se porte à la cheville et compte combien de temps tu marches, tu sautes et tu restes immobile. Adaptée d'[AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/), de la Fondation Micro:bit.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Marcher** | Une série lentement, une normalement et une vite |
| **Sauter** | Des sauts à la suite pendant les 10 secondes. Repose-toi entre les séries |
| **Immobile** | Debout, assis et en bougeant un peu le pied |

Carte à l'intérieur de la cheville droite, avec le bouton B vers le haut.

## Programme

```javascript
let marcher = 0
let sauter = 0
let immobile = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Marcher, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Marcher, function (duree) {
    basic.clearScreen()
    marcher += duree
})
miModelo.alEmpezar(ClaseML.Sauter, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Sauter, function (duree) {
    basic.clearScreen()
    sauter += duree
})
miModelo.alEmpezar(ClaseML.Immobile, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Immobile, function (duree) {
    basic.clearScreen()
    immobile += duree
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(marcher / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(sauter / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(immobile / 1000))
})
```

- **A** montre les secondes de marche, **B** celles de sauts et **A+B** celles d'immobilité.
- Le temps où la carte répond « je ne sais pas » ne s'ajoute à aucune classe.

## Vérification

Réinitialise la carte, saute 30 secondes, reste immobile 5 et appuie sur B. Recommence en marchant, avec A. Avec quelle activité se trompe-t-elle le plus ? Compare avec la matrice de confusion de la fiche.

## Pour réfléchir

- Quelles lignes se ressemblent le plus entre elles, celles de la marche ou celles des sauts ? Regarde dans les colonnes `var_x`, `var_y` et `var_z`.
- Essaie de tromper le modèle : saute sur l'autre pied, bouge la jambe assis. Quels exemples lui manquent ?

## Pour aller plus loin

- Ajoute la classe **Monter les escaliers**, entraîne à nouveau et montre son temps quand on touche le logo.
- Entraîne un arbre et une petite forêt, et compare-les dans **3. Tests** avec les mêmes lignes.
