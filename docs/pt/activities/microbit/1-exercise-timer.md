# micro:bit 1. Temporizador de exercício

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/microbit/1-temporizador-ejercicio.md).

**Nível:** 7.º-8.º ano · **Duração:** 2 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

A placa vai no pulso, sabe se te estás a mexer e conta os segundos de exercício e de descanso. Adaptada de [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/), da Fundação Micro:bit.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Exercício** | Correr no lugar, dar saltos abertos e andar depressa: uma série de 10 linhas de cada coisa |
| **Sem exercício** | Sem se mexer, em pé, com o braço apoiado e com a mão para cima: uma série de cada postura |

Placa no pulso, sempre o mesmo e com o logótipo para o mesmo lado.

## Programa

```javascript
let exercicio = 0
let descanso = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Exercicio, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Exercicio, function (duracao) {
    basic.clearScreen()
    exercicio += duracao
})
miModelo.alEmpezar(ClaseML.SemExercicio, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.SemExercicio, function (duracao) {
    basic.clearScreen()
    descanso += duracao
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(exercicio / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(descanso / 1000))
})
```

- O botão **A** mostra os segundos de exercício e o **B**, os de descanso. O botão de reinício, atrás da placa, põe-nos a zero.
- O tempo soma-se **ao terminar** cada classe. Para ver o de exercício, para antes de carregar em A.
- Com duas classes e segurança mínima 50, a placa nunca responde «não sei» e não se perde tempo.
- Com 2 medidas iguais, um segundo solto não interrompe a conta. A placa demora uns dois segundos a mudar de cara.

## Verificação

Reinicia a placa, faz exercício 30 segundos com um cronómetro, fica parado 5 segundos e carrega em A. Aponta o número e repete três vezes. Quanto se afasta de 30?

## Para pensar

- Na ficha do modelo, que pergunta faz primeiro a árvore? Conseguirias escrever essa regra sem aprendizagem automática?
- Passa a placa a outra pessoa. Continua a funcionar? E no tornozelo?
- O que acontece se fizeres agachamentos e não os tiveres gravado?

## Para ir mais longe

- Grava linhas de outra pessoa do grupo, volta a treinar e repete a verificação.
- Faz tocar uma melodia ao chegar aos 60 segundos.
