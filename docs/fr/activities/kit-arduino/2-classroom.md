# Kit Arduino 2. Quelle ambiance dans la salle ?

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../../../actividades/kit-arduino/2-aula.md) fait foi.

**Niveau :** 4e-2de · **Durée :** 2 ou 3 séances de 50 minutes, et enregistrer à plusieurs moments de la journée · **Groupes :** de 3 ou 4 · **Capteurs :** lumière et son par hauteur

La carte reconnaît ce qui se passe dans la salle et allume la led si le vacarme dure trop longtemps. Elle élargit la situation 2 du kit, *Medidor de luz del aula*, qui classe la lumière avec des seuils.

Lis d'abord les [étapes communes](README.md#étapes-communes) et [Reconnaître des sons](../../arduino-kit.md#reconnaître-des-sons).

## Avant de commencer

La carte n'enregistre pas le son : elle garde seulement la part de grave et d'aigu, et leur force. Prévenez quand même les personnes présentes qu'on mesure, et pourquoi.

## Classes et enregistrement

Laisse toujours la carte au même endroit, loin de la personne qui parle le plus et à l'abri du soleil.

| Classe | Comment l'enregistrer |
| --- | --- |
| **Vide** | Personne. Une série avec les lumières allumées, une éteintes et une avec le store baissé |
| **En silence** | La classe qui lit ou en contrôle |
| **En groupes** | Travail en groupes, avec des conversations normales |
| **Récréation** | Entrée, sortie ou changement de cours, avec des chaises et des voix fortes |

Enregistre chaque classe sur deux jours ou à deux heures différentes. Si « Récréation » est toujours enregistrée le matin et « Vide » l'après-midi, le modèle peut apprendre la lumière du soleil et non le bruit.

## Programme

```cpp
int suite = 0;                 // secondes de vacarme sans arrêt

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  suite = clase == CLASE_RECREATION ? suite + 1 : 0;
  led(suite >= 10);
}
```

## Vérification

Laissez la carte marcher 20 minutes. Chaque minute, une personne note ce qui se passe dans la salle et une autre ce que dit la carte. Combien de fois sont-elles d'accord ?

## Modèle ou règle ?

Essayez cette règle : « si `bandas_fuerza` dépasse un nombre, il y a du vacarme ». Cherchez le meilleur nombre dans le graphique du lecteur. Distingue-t-elle les quatre cas ? Et « Vide » de « En silence » ?

## Pour réfléchir

- La fiche du modèle peut signaler qu'il dépend du lieu. Marcherait-il dans une autre salle ?
- Est-il juste d'utiliser cette carte pour donner une punition ? Qui décide de ce qui est trop bruyant ?

## Pour aller plus loin

- Entraîne un autre projet avec le son seul et compare les réussites.
- Ajoute la température et l'humidité. Ce module n'a pas été testé sur une vraie carte et change lentement.
