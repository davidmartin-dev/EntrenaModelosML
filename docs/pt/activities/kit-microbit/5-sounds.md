# Kit micro:bit 5. Sons da sala

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-microbit/5-sonidos.md).

**Nível:** 9.º ano ao secundário · **Duração:** 2 ou 3 sessões de 50 minutos · **Grupos:** de 3 · **Sensores:** microfone da placa, por tons · **Saída:** fita de leds (opcional)

Uma lâmpada que se acende e se apaga com palmas, e que não se confunde com o ruído da turma.

Lê antes os [passos comuns](README.md#passos-comuns) e [Reconhecer sons](../../microbit-kit.md#reconhecer-sons).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Palma** | Palmas seguidas, pelo menos uma por segundo. Uma série perto, outra a dois metros e outra com outra pessoa |
| **Apito** | Soprar sem parar, com pausas curtas para respirar. Serve uma flauta |
| **Voz** | Falar normalmente. Uma voz diferente em cada série |
| **Silêncio** | Sem falar, com o ruído de fundo da sala |
| **Ruído de sala** | Mexer cadeiras, abrir a mochila, andar e várias pessoas a falar ao longe |

Façam turnos com outros grupos para gravar: o microfone ouve toda a turma.

## Programa

```javascript
let acesa = false
function lampara() {
    if (acesa) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palma, function () {
    acesa = !(acesa)
    lampara()
})
miModelo.alEmpezar(ClaseML.Apito, function () {
    acesa = false
    lampara()
})
```

O programa não apita nem mexe o servo: o microfone ouvi-los-ia.

## Verificação

1. Façam 20 vezes cada som, em desordem, e vejam no leitor o que a placa responde. Esperem dois segundos entre um e outro.
2. Deixem a placa dez minutos com a turma a trabalhar. Quantas vezes se acende sozinha?

## Modelo ou regra?

Um interruptor de palmas dos de sempre só vê se o som é forte. O que lhe acontece quando cai um livro? Vejam no gráfico que bandas sobem com o apito e com a voz.

## Para pensar

- Se tirares a classe «Ruído de sala» e voltares a treinar, o que responde a placa quando alguém arrasta uma cadeira?
- A placa não guarda o que se diz. Como o provarias a alguém que desconfia?

## Para ir mais longe

- Aumenta a segurança mínima para 80. Falha menos? Responde menos?
- Compara estas palmas com as do [interruptor de luz](../microbit/4-light-switch.md), que usa o acelerómetro no pulso.
