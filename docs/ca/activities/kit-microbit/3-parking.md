# Kit de micro:bit 3. Aparcar millor

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-microbit/3-aparcar.md), val l'original.

**Nivell:** 2n-4t d'ESO · **Durada:** 2 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** ultrasons · **Sortides:** semàfor i brunzidor

L'assistent no només mira a quina distància és el cotxe, també com es mou. Continua la situació 9 del kit, *Aparcar con el oído*, que xiula més de pressa com més a prop és.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

Enganxa el sensor a la «paret», a l'altura d'una caixa de sabates que fa de cotxe. Marca a terra 20, 100 i 200 cm.

| Classe | Com gravar-la |
| --- | --- |
| **Quiet** | Cotxe parat. Una tanda a 20 cm, una altra a 100 i una altra a 200 |
| **S'acosta a poc a poc** | De 200 a 50 cm en 10 segons |
| **S'acosta de pressa** | De 200 a 20 cm en 3 segons. Para la gravació en arribar i repeteix 10 vegades |
| **S'allunya** | De 20 a 200 cm, unes vegades a poc a poc i altres de pressa |

- Comença a moure el cotxe abans de prémer **A**. En arribar, prem **A** una altra vegada per parar: una fila amb el cotxe ja quiet estaria a la classe equivocada.
- Amb el cotxe quiet gairebé totes les files són iguals. Mou-lo uns centímetres entre una tanda i una altra.
- Mantén la caixa de front: si es torça, l'eco es perd i el sensor marca 400.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Quiet, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.SAcostaAPocAPoc, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.SAcostaDePressa, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.SAllunya, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Barreja les dues idees: el model diu com es mou i una regla mira si és a prop.

## Comprovació

Feu 5 vegades cada moviment, en desordre, i apunteu la resposta. L'avís triga entre un i dos segons. Quant avança el cotxe en aquest temps?

## Model o regla?

Aquí la regla és bona rival. Prova amb `eco_cambio`: si és molt negatiu, s'acosta de pressa. Escriviu els límits a mà i compareu els encerts amb el mateix CSV de prova. Val la pena el model?

## Per pensar

- Què passa si es creua una persona? I amb un cotxe cobert de tela?
- Deixaries que frenés sol un cotxe de veritat amb aquest model? Què més li demanaries?

## Per anar més enllà

- Abaixa una barrera amb el servo quan el cotxe «S'acosta de pressa».
- Grava també una persona caminant i afegeix una classe per a ella.
