# micro:bit 4. Interruptor de luz

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/microbit/4-interruptor-luz.md).

**Nível:** 8.º-10.º ano · **Duração:** 2 ou 3 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro e microfone

Com a placa no pulso, umas palmas acendem a luz e um aceno apaga-a. Adaptada de [AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/), da Fundação Micro:bit. A original só usa o acelerómetro: aqui acrescenta-se o microfone, porque as palmas também se ouvem.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Palma** | Palmas seguidas durante os 10 segundos, umas séries fortes e outras fracas |
| **Aceno** | Agitar a mão de um lado para o outro sem parar |
| **Parado** | Mão parada, para cima e para baixo. Grava uma série com gente a falar por perto |

Placa no pulso, como um relógio. Cada linha resume um segundo: se nesse segundo não houver nenhuma palma, a linha está errada. Por isso é preciso repetir o gesto enquanto se grava e também ao usá-la.

## Programa com uma placa

O próprio ecrã da placa faz de luz.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palma, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Aceno, function () {
    basic.clearScreen()
})
```

## Programa com duas placas

A placa do pulso reconhece o gesto e envia-o por rádio. Escolhe um grupo de rádio diferente para cada par.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palma, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("acender")
})
miModelo.alEmpezar(ClaseML.Aceno, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("apagar")
})
miModelo.alEmpezar(ClaseML.Parado, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

A outra placa faz de lâmpada. O seu programa vai num projeto novo do MakeCode, sem modelo:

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

## Verificação

Faz 10 vezes cada gesto, em desordem, e aponta se a luz faz o que deve. Depois, usa a placa 2 minutos na vida normal. Quantas vezes se acende sozinha?

## Para pensar

- Um interruptor de parede acerta sempre. Para quem pode ser melhor este?
- Que colunas usa mais o modelo, as do movimento ou as do som? Vê a sua importância na ficha.
- O que acontece se bater palmas outra pessoa que está ao lado?

## Para ir mais longe

- Treina outro projeto só com o acelerómetro e compara os acertos.
- Acrescenta um gesto que baixe o brilho para metade.
- Transfere o projeto com a [palavra de ativação](../../microbit.md#a-palavra-de-ativação) e acende a luz ao dizer «música». Qual falha menos, a palavra ou a palma?
