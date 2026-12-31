# Kit d'Arduino 1. El cub que es reconeix

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-arduino/1-cubo.md), val l'original.

**Nivell:** 1r-3r d'ESO · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** acceleròmetre

Un cub que sap quina cara té a dalt i xiula tantes vegades com el seu número. També nota si l'agiten. Continua la situació 6 del kit, *El cubo inteligente*: serveix el mateix cub imprès, o una caixa de cartró.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

Numera les cares de l'1 al 6 i enganxa l'acceleròmetre a dins, sense que es mogui. La placa pot anar fora, amb el cable llarg.

| Classe | Com gravar-la |
| --- | --- |
| **Cara 1** | Amb l'1 a dalt. Una tanda a la taula, una altra a la mà i una altra una mica inclinat |
| **Cara 2** | Igual, amb el 2 a dalt |
| **Cara 3** | Igual, amb el 3 a dalt |
| **Cara 4** | Igual, amb el 4 a dalt |
| **Cara 5** | Igual, amb el 5 a dalt |
| **Cara 6** | Igual, amb el 6 a dalt |
| **Agitar** | Agitar-lo sense parar durant els 10 segons, en totes direccions |

Amb el cub quiet a la taula moltes files són iguals i es descarten. Per això calen les tandes a la mà. A la memòria de la placa hi caben 272 files.

Crea les classes en aquest ordre: així el número de la matriu és el de la cara.

## Programa

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_AGITAR);
  if (clase >= CLASE_CARA_1 && clase <= CLASE_CARA_6) pitar(clase - CLASE_CARA_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Comprovació

Escriu una llista desordenada amb 3 vegades cada cara i 3 vegades «agitar». Una persona la llegeix, una altra col·loca el cub i una altra apunta el que respon. Repeteix-la amb algú que no hagi gravat.

## Model o regla?

Una cara es reconeix amb una regla: l'eix que mira cap amunt marca uns 9,8 m/s². Escriviu en paper les sis regles i compareu-les amb les preguntes de l'arbre. Quines són més curtes? Ara intenteu-ho amb «Agitar».

## Per pensar

- Què respon el cub recolzat en una cantonada? Ho havíeu gravat?
- Si gires l'acceleròmetre dins del cub, continua funcionant? Per què?

## Per anar més enllà

- Afegeix la classe «Colpejar» i mira amb quina es confon.
- Fes un dau: que només xiuli quan passa d'«Agitar» a una cara.
