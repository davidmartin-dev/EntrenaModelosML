# micro:bit 2. Temporizador de atividades

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/microbit/2-temporizador-actividades.md).

**Nível:** 7.º-9.º ano · **Duração:** 2 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

A placa vai no tornozelo e conta quanto tempo andas, saltas e estás parado. Adaptada de [AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/), da Fundação Micro:bit.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Andar** | Uma série devagar, outra normal e outra depressa |
| **Saltar** | Saltos seguidos durante os 10 segundos. Descansa entre séries |
| **Parado** | Em pé, sentado e mexendo um pouco o pé |

Placa na parte interior do tornozelo direito, com o botão B para cima.

## Programa

```javascript
let andar = 0
let saltar = 0
let parado = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Andar, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Andar, function (duracao) {
    basic.clearScreen()
    andar += duracao
})
miModelo.alEmpezar(ClaseML.Saltar, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Saltar, function (duracao) {
    basic.clearScreen()
    saltar += duracao
})
miModelo.alEmpezar(ClaseML.Parado, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Parado, function (duracao) {
    basic.clearScreen()
    parado += duracao
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(andar / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(saltar / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(parado / 1000))
})
```

- **A** mostra os segundos a andar, **B** os de saltos e **A+B** os de estar parado.
- O tempo em que a placa responde «não sei» não se soma a nenhuma classe.

## Verificação

Reinicia a placa, salta 30 segundos, fica parado 5 e carrega em B. Repete a andar, com A. Com que atividade se engana mais? Compara com a matriz de confusão da ficha.

## Para pensar

- Que linhas se parecem mais entre si, as de andar ou as de saltar? Vê nas colunas `var_x`, `var_y` e `var_z`.
- Tenta enganar o modelo: salta com o outro pé, mexe a perna sentado. Que exemplos lhe faltam?

## Para ir mais longe

- Acrescenta a classe **Subir escadas**, treina outra vez e mostra o seu tempo ao tocar no logótipo.
- Treina uma árvore e uma floresta pequena, e compara-as em **3. Testes** com as mesmas linhas.
