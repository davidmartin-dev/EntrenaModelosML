# Kit d'Arduino 3. Està bé la màquina?

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-arduino/3-maquina.md), val l'original.

**Nivell:** 4t d'ESO i Batxillerat · **Durada:** 3 sessions de 50 minuts · **Grups:** de 3 · **Sensors:** acceleròmetre i so per tons

A les fàbriques s'enganxen sensors als motors per saber si alguna cosa va malament abans que es trenquin. Aquí es fa el mateix amb un motor petit.

Llegeix abans els [passos comuns](README.md#passos-comuns) i [Reconèixer sons](../../arduino-kit.md#reconèixer-sons).

## Material i seguretat

Un motor de joguina de 3 a 5 V amb les seves piles, un disc de cartró d'uns 6 cm, plastilina i una fusta.

- Fixa el motor a la fusta i enganxa l'acceleròmetre al costat. El mòdul de so, a un pam.
- **Para el motor abans de tocar el disc** i posa només una bola de plastilina de la mida d'un pèsol, ben premuda.
- Feu servir ulleres de protecció i no us poseu al pla del disc. No ho feu amb un ventilador ni amb cap altra màquina de veritat.
- El motor porta les seves pròpies piles: no el connectis a la placa.

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Aturada** | Motor apagat. Una tanda en silenci, una altra amb gent parlant i una altra fent copets a la taula |
| **Normal** | Disc sense plastilina. Treu i torna a posar el disc entre una tanda i una altra |
| **Desequilibrada** | Plastilina a la vora. Una tanda amb menys quantitat, una altra amb més i una altra a meitat del radi |

Les piles gastades canvien la velocitat. Alterna les classes en lloc de gravar primer tot el que és normal: si no, el model pot aprendre el desgast de les piles.

## Programa

```cpp
int seguits = 0;                 // segons seguits en què va malament

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguits = clase == CLASE_DESEQUILIBRADA ? seguits + 1 : 0;
  led(seguits >= 3);
}
```

El led espera tres segons seguits. Així un cop a la taula no fa saltar l'alarma.

## Comprovació

Una persona prepara el motor sense que el grup ho vegi i el tapa amb una caixa. El grup diu com està mirant només la placa. Repetiu-ho 12 vegades i apunteu els encerts.

Compteu per separat els dos errors: avisar quan va bé i callar quan va malament.

## Model o regla?

Busqueu al gràfic un límit per a `eje_total_var` que separi «Normal» de «Desequilibrada». Encerta tant com el model? Continua valent si es mou la fusta?

## Per pensar

- Quin dels dos errors és pitjor en un ascensor? I en una impressora?
- El model només coneix una avaria. Què dirà amb el disc trencat?

## Per anar més enllà

- Canvia els tres segons per un i per deu. Què s'hi guanya i què s'hi perd?
- Entrena un model només amb el moviment i un altre només amb el so. Quin aguanta millor el soroll de la classe?
