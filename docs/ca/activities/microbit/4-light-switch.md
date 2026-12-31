# micro:bit 4. Interruptor de llum

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/microbit/4-interruptor-luz.md), val l'original.

**Nivell:** 2n-4t d'ESO · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** acceleròmetre i micròfon

Amb la placa al canell, unes palmades encenen el llum i una salutació l'apaga. Adaptada d'[AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/), de la Fundació Micro:bit. L'original només fa servir l'acceleròmetre: aquí s'hi afegeix el micròfon, perquè les palmades també se senten.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Palmada** | Palmades seguides durant els 10 segons, unes tandes fortes i altres fluixes |
| **Salutació** | Agitar la mà de costat a costat sense parar |
| **Quiet** | Mà quieta, cap amunt i cap avall. Grava una tanda amb gent parlant a prop |

Placa al canell, com un rellotge. Cada fila resumeix un segon: si en aquell segon no hi ha cap palmada, la fila està malament. Per això cal repetir el gest mentre es grava i també en fer-la servir.

## Programa amb una placa

La mateixa pantalla de la placa fa de llum.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Salutacio, function () {
    basic.clearScreen()
})
```

## Programa amb dues plaques

La placa del canell reconeix el gest i l'envia per ràdio. Tria un grup de ràdio diferent per a cada parella.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("encendre")
})
miModelo.alEmpezar(ClaseML.Salutacio, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("apagar")
})
miModelo.alEmpezar(ClaseML.Quiet, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

L'altra placa fa de llum. El seu programa va en un projecte nou de MakeCode, sense model:

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "encendre") {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            `)
    } else if (receivedString == "apagar") {
        basic.clearScreen()
    }
})
```

## Comprovació

Fes 10 vegades cada gest, en desordre, i apunta si el llum fa el que ha de fer. Després, fes servir la placa 2 minuts fent vida normal. Quantes vegades s'encén sola?

## Per pensar

- Un interruptor de paret encerta sempre. Per a qui pot ser millor aquest?
- Quines columnes fa servir més el model, les del moviment o les del so? Mira'n la importància a la fitxa.
- Què passa si pica de mans una altra persona que és al costat?

## Per anar més enllà

- Entrena un altre projecte només amb l'acceleròmetre i compara els encerts.
- Afegeix un gest que baixi la brillantor a la meitat.
- Descarrega el projecte amb la [paraula d'activació](../../microbit.md#la-paraula-dactivació) i encén el llum en dir «música». Quina falla menys, la paraula o la palmada?
