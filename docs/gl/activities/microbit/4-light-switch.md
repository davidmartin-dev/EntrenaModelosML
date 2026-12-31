# micro:bit 4. Interruptor de luz

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/microbit/4-interruptor-luz.md), vale o orixinal.

**Nivel:** 2º-4º de ESO · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro e micrófono

Coa placa no pulso, unhas palmadas acenden a luz e un saúdo apágaa. Adaptada de [AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/), da Fundación Micro:bit. A orixinal só usa o acelerómetro: aquí engádese o micrófono, porque as palmadas tamén se oen.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Palmada** | Palmadas seguidas durante os 10 segundos, unhas quendas fortes e outras frouxas |
| **Saúdo** | Axitar a man de lado a lado sen parar |
| **Quieto** | Man quieta, cara a arriba e cara a abaixo. Grava unha quenda con xente falando preto |

Placa no pulso, como un reloxo. Cada fila resume un segundo: se nese segundo non hai ningunha palmada, a fila está mal. Por iso hai que repetir o xesto mentres se grava e tamén ao usala.

## Programa cunha placa

A propia pantalla da placa fai de luz.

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
miModelo.alEmpezar(ClaseML.Saudo, function () {
    basic.clearScreen()
})
```

## Programa con dúas placas

A placa do pulso recoñece o xesto e envíao por radio. Elixe un grupo de radio distinto para cada parella.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("acender")
})
miModelo.alEmpezar(ClaseML.Saudo, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("apagar")
})
miModelo.alEmpezar(ClaseML.Quieto, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

A outra placa fai de lámpada. O seu programa vai nun proxecto novo de MakeCode, sen modelo:

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "acender") {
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

## Comprobación

Fai 10 veces cada xesto, en desorde, e apunta se a luz fai o que debe. Despois, usa a placa 2 minutos facendo vida normal. Cantas veces se acende soa?

## Para pensar

- Un interruptor de parede acerta sempre. Para quen pode ser mellor este?
- Que columnas usa máis o modelo, as do movemento ou as do son? Mira a súa importancia na ficha.
- Que pasa se dá palmadas outra persoa que está ao lado?

## Para ir máis alá

- Adestra outro proxecto só co acelerómetro e compara os acertos.
- Engade un xesto que baixe o brillo á metade.
- Descarga o proxecto coa [palabra de activación](../../microbit.md#a-palabra-de-activación) e acende a luz ao dicir «música». Cal falla menos, a palabra ou a palmada?
