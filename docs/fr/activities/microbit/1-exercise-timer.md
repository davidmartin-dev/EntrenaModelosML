# micro:bit 1. Minuteur d'exercice

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/microbit/1-temporizador-ejercicio.md) fait foi.

**Niveau :** 5e-4e · **Durée :** 2 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** accéléromètre

La carte se porte au poignet, elle sait si tu bouges et compte les secondes d'exercice et de repos. Adaptée de [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/), de la Fondation Micro:bit.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Exercice** | Courir sur place, faire des sauts écartés et marcher vite : une série de 10 lignes pour chaque chose |
| **Sans exercice** | Sans bouger, debout, avec le bras posé et avec la main vers le haut : une série pour chaque posture |

Carte au poignet, toujours le même et avec le logo du même côté.

## Programme

```javascript
let exercice = 0
let repos = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Exercice, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Exercice, function (duree) {
    basic.clearScreen()
    exercice += duree
})
miModelo.alEmpezar(ClaseML.SansExercice, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.SansExercice, function (duree) {
    basic.clearScreen()
    repos += duree
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(exercice / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(repos / 1000))
})
```

- Le bouton **A** montre les secondes d'exercice et le **B**, celles de repos. Le bouton de réinitialisation, derrière la carte, les remet à zéro.
- Le temps s'ajoute **à la fin** de chaque classe. Pour voir celui d'exercice, arrête-toi avant d'appuyer sur A.
- Avec deux classes et une confiance minimale de 50, la carte ne répond jamais « je ne sais pas » et on ne perd pas de temps.
- Avec 2 mesures égales, une seconde isolée n'interrompt pas le compte. La carte met environ deux secondes à changer de visage.

## Vérification

Réinitialise la carte, fais de l'exercice 30 secondes avec un chronomètre, reste immobile 5 secondes et appuie sur A. Note le nombre et recommence trois fois. De combien s'éloigne-t-il de 30 ?

## Pour réfléchir

- Dans la fiche du modèle, quelle question l'arbre pose-t-il en premier ? Pourrais-tu écrire cette règle toi-même, sans apprentissage automatique ?
- Passe la carte à une autre personne. Est-ce que ça marche encore ? Et à la cheville ?
- Que se passe-t-il si tu fais des flexions sans les avoir enregistrées ?

## Pour aller plus loin

- Enregistre des lignes d'une autre personne du groupe, entraîne à nouveau et refais la vérification.
- Fais jouer une mélodie au bout de 60 secondes.
