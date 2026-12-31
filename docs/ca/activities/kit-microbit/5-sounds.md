# Kit de micro:bit 5. Sons de l'aula

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-microbit/5-sonidos.md), val l'original.

**Nivell:** 3r d'ESO a Batxillerat · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 3 · **Sensors:** micròfon de la placa, per tons · **Sortida:** tira de leds (opcional)

Un llum que s'encén i s'apaga amb palmades, i que no es confon amb el soroll de la classe.

Llegeix abans els [passos comuns](README.md#passos-comuns) i [Reconèixer sons](../../microbit-kit.md#reconèixer-sons).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Palmada** | Palmades seguides, com a mínim una per segon. Una tanda a prop, una altra a dos metres i una altra amb una altra persona |
| **Xiulet** | Bufar sense parar, amb pauses curtes per respirar. Val una flauta |
| **Veu** | Parlar normal. Una veu diferent a cada tanda |
| **Silenci** | Sense parlar, amb el soroll de fons de l'aula |
| **Soroll de classe** | Moure cadires, obrir la motxilla, caminar i diverses persones parlant lluny |

Feu torns amb altres grups per gravar: el micròfon sent tota la classe.

## Programa

```javascript
let encesa = false
function lampara() {
    if (encesa) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    encesa = !(encesa)
    lampara()
})
miModelo.alEmpezar(ClaseML.Xiulet, function () {
    encesa = false
    lampara()
})
```

El programa no xiula ni mou el servo: el micròfon els sentiria.

## Comprovació

1. Feu 20 vegades cada so, en desordre, i mireu al lector el que respon la placa. Espereu dos segons entre un i un altre.
2. Deixeu la placa deu minuts amb la classe treballant. Quantes vegades s'encén sola?

## Model o regla?

Un interruptor de palmades dels de sempre només mira si el so és fort. Què li passa quan cau un llibre? Mireu al gràfic quines bandes pugen amb el xiulet i amb la veu.

## Per pensar

- Si treus la classe «Soroll de classe» i tornes a entrenar, què respon la placa quan algú arrossega una cadira?
- La placa no desa el que es diu. Com l'hi demostraries a algú que no se'n refia?

## Per anar més enllà

- Apuja la seguretat mínima a 80. Falla menys? Contesta menys?
- Compara aquestes palmades amb les de l'[interruptor de llum](../microbit/4-light-switch.md), que fa servir l'acceleròmetre al canell.
