# Kit Arduino 3. La machine va-t-elle bien ?

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-arduino/3-maquina.md) fait foi.

**Niveau :** lycée · **Durée :** 3 séances de 50 minutes · **Groupes :** de 3 · **Capteurs :** accéléromètre et son par hauteur

Dans les usines, on colle des capteurs aux moteurs pour savoir si quelque chose va mal avant la panne. Ici, on fait la même chose avec un petit moteur.

Lis d'abord les [étapes communes](README.md#étapes-communes) et [Reconnaître des sons](../../arduino-kit.md#reconnaître-des-sons).

## Matériel et sécurité

Un moteur de jouet de 3 à 5 V avec ses piles, un disque en carton d'environ 6 cm, de la pâte à modeler et une planche.

- Fixe le moteur à la planche et colle l'accéléromètre à côté. Le module de son, à une vingtaine de centimètres.
- **Arrête le moteur avant de toucher le disque** et mets une seule boule de pâte à modeler de la taille d'un petit pois, bien pressée.
- Portez des lunettes de protection et ne vous placez pas dans le plan du disque. Ne le faites pas avec un ventilateur ni avec une autre vraie machine.
- Le moteur a ses propres piles : ne le branche pas à la carte.

## Classes et enregistrement

| Classe | Comment l'enregistrer |
| --- | --- |
| **Arrêtée** | Moteur éteint. Une série en silence, une avec des gens qui parlent et une en tapotant la table |
| **Normale** | Disque sans pâte à modeler. Enlève et remets le disque entre deux séries |
| **Déséquilibrée** | Pâte à modeler au bord. Une série avec moins, une avec plus et une à mi-rayon |

Des piles usées changent la vitesse. Alterne les classes au lieu d'enregistrer d'abord tout le normal : sinon, le modèle peut apprendre l'usure des piles.

## Programme

```cpp
int suite = 0;                 // secondes de suite où ça va mal

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  suite = clase == CLASE_DESEQUILIBREE ? suite + 1 : 0;
  led(suite >= 3);
}
```

La led attend trois secondes de suite. Ainsi, un coup sur la table ne déclenche pas l'alarme.

## Vérification

Une personne prépare le moteur sans que le groupe la voie et le couvre d'une boîte. Le groupe dit dans quel état il est en regardant seulement la carte. Recommencez 12 fois et notez les bonnes réponses.

Comptez séparément les deux erreurs : avertir quand tout va bien et se taire quand ça va mal.

## Modèle ou règle ?

Cherchez dans le graphique une limite pour `eje_total_var` qui sépare « Normale » de « Déséquilibrée ». Réussit-elle autant que le modèle ? Reste-t-elle valable si la planche bouge ?

## Pour réfléchir

- Laquelle des deux erreurs est la pire dans un ascenseur ? Et dans une imprimante ?
- Le modèle ne connaît qu'une panne. Que dira-t-il avec un disque cassé ?

## Pour aller plus loin

- Remplace les trois secondes par une, puis par dix. Que gagne-t-on et que perd-on ?
- Entraîne un modèle avec le mouvement seul et un autre avec le son seul. Lequel supporte le mieux le bruit de la classe ?
