# Kit micro:bit 1. Le pot qui prévient

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-microbit/1-maceta.md) fait foi.

**Niveau :** 5e-3e · **Durée :** 2 ou 3 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** humidité de la terre et lumière LDR · **Sortie :** feu tricolore

Le pot surveille à la fois la terre et la lumière et prévient avec le feu tricolore. Il prolonge la situation 6 du kit, *La maceta inteligente*, qui décide quand arroser avec un seuil.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

Prépare trois gobelets de terre : sèche, humide et très mouillée. Pas besoin d'attendre des jours. Pour le soleil, utilise une lampe de poche ou la fenêtre.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Bien** | Terre humide ou très mouillée, à la lumière de la salle. Une série à l'ombre |
| **A soif** | Terre sèche. Une série à la lumière de la salle, une à l'ombre et une avec la lampe de poche |
| **Trop de soleil** | Terre humide et la lampe de poche ou le soleil sur la LDR, plus près et plus loin |

- Retire et replante le capteur entre deux séries, sans mouiller la partie des câbles. Si rien ne bouge, les lignes sont identiques et écartées.
- Regarde dans le graphique si le nombre monte ou descend quand on mouille la terre. Cela dépend du module.
- Nettoie et sèche le capteur à la fin : il s'abîme s'il reste dans la terre mouillée.

## Programme

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Bien, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.ASoif, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.TropDeSoleil, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

Avec **changer de classe après 3 mesures égales**, une ombre qui passe ne change pas l'avertissement.

## Vérification

Prépare 12 situations dans le désordre : 4 de chaque classe, avec une autre terre ou une autre plante. Note ce que tu attendais et ce que dit le feu.

## Modèle ou règle ?

Écrivez les règles avec deux seuils : un pour la terre et un pour la lumière. Comparez-les aux questions de l'arbre. Que doit dire le pot avec une terre sèche et beaucoup de soleil ? Dans la fiche, c'est nous qui avons décidé. Où est-ce écrit dans le modèle ?

## Pour réfléchir

- Le même modèle convient-il à un cactus ?
- Qui a décidé ce qu'est « trop » de soleil, le modèle ou la personne qui a enregistré les lignes ?

## Pour aller plus loin

- Utilise le servo pour tourner un parasol en carton avec « Trop de soleil ».
- Regarde dans la fiche quel capteur pèse le plus et essaie d'enlever l'autre.
