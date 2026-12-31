# micro:bit 3. L'ami conteur

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/microbit/3-amigo-cuentacuentos.md) fait foi.

**Niveau :** 5e-4e · **Durée :** 2 ou 3 séances de 50 minutes · **Groupes :** de 3 ou 4 · **Capteurs :** accéléromètre

Une peluche porte la carte au cou et réagit avec des visages et des sons à ce qui lui arrive dans l'histoire : elle saute, roule ou dort. Adaptée d'[AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/), de la Fondation Micro:bit.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Sauter** | La peluche rebondit sans arrêt pendant les 10 secondes |
| **Rouler** | Des roulades à la suite, les unes vers l'avant et les autres sur le côté |
| **Dormir** | Allongée sur le dos, sur le ventre et sur le côté, sans la bouger |

Carte au cou de la peluche, tournée vers l'avant. Utilise **seulement l'accéléromètre** : avec le micro, la carte entendrait ses propres sons.

## Programme

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Sauter, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Sauter, function (duree) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Rouler, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Rouler, function (duree) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Dormir, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Dormir, function (duree) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

La carte répond une à deux secondes après le mouvement. Dans l'histoire, répète chaque mouvement jusqu'à ce que la peluche réagisse.

## Vérification

Une personne bouge la peluche et une autre, sans regarder, dit d'après le son ce qu'elle fait. Faites 10 mouvements dans le désordre et comptez les bonnes réponses.

## Pour réfléchir

- Quand l'écran reste-t-il vide ? Vaut-il mieux que la peluche ne fasse rien ou qu'elle se trompe ?
- Mets la confiance minimale à 40 puis à 90. Que gagne et que perd l'histoire avec chaque valeur ?

## Pour aller plus loin

- Remplace les classes par les scènes d'une histoire à vous et enregistre à nouveau.
- Dessine les visages avec le bloc **montrer LEDs**.
