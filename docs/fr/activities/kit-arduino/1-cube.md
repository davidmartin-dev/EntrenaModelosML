# Kit Arduino 1. Le cube qui se reconnaît

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-arduino/1-cubo.md) fait foi.

**Niveau :** 5e-3e · **Durée :** 2 ou 3 séances de 50 minutes · **Groupes :** de 2 ou 3 · **Capteurs :** accéléromètre

Un cube qui sait quelle face est en haut et bipe autant de fois que son numéro. Il remarque aussi quand on le secoue. Il prolonge la situation 6 du kit, *El cubo inteligente* : le même cube imprimé convient, ou une boîte en carton.

Lis d'abord les [étapes communes](README.md#étapes-communes).

## Classes et enregistrement

Numérote les faces de 1 à 6 et colle l'accéléromètre à l'intérieur, sans qu'il bouge. La carte peut rester dehors, avec le câble long.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Face 1** | Le 1 en haut. Une série sur la table, une dans la main et une un peu incliné |
| **Face 2** | Pareil, avec le 2 en haut |
| **Face 3** | Pareil, avec le 3 en haut |
| **Face 4** | Pareil, avec le 4 en haut |
| **Face 5** | Pareil, avec le 5 en haut |
| **Face 6** | Pareil, avec le 6 en haut |
| **Secouer** | Le secouer sans arrêt pendant les 10 secondes, dans toutes les directions |

Quand le cube est immobile sur la table, beaucoup de lignes sont identiques et écartées. C'est pourquoi il faut les séries dans la main. La mémoire de la carte contient 272 lignes.

Crée les classes dans cet ordre : le numéro de la matrice sera ainsi celui de la face.

## Programme

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_SECOUER);
  if (clase >= CLASE_FACE_1 && clase <= CLASE_FACE_6) pitar(clase - CLASE_FACE_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Vérification

Écris une liste dans le désordre avec 3 fois chaque face et 3 fois « secouer ». Une personne la lit, une autre place le cube et une autre note ce qu'il répond. Recommence avec quelqu'un qui n'a pas enregistré.

## Modèle ou règle ?

Une face se reconnaît avec une règle : l'axe tourné vers le haut indique environ 9,8 m/s². Écrivez les six règles sur papier et comparez-les aux questions de l'arbre. Lesquelles sont les plus courtes ? Essayez maintenant avec « Secouer ».

## Pour réfléchir

- Que répond le cube posé sur un coin ? L'aviez-vous enregistré ?
- Si tu tournes l'accéléromètre dans le cube, est-ce que ça marche encore ? Pourquoi ?

## Pour aller plus loin

- Ajoute la classe « Frapper » et regarde avec laquelle elle se confond.
- Fais-en un dé : il ne doit biper que quand il passe de « Secouer » à une face.
