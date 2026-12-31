# Kit micro:bit 4. Gestos com o joystick

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-microbit/4-joystick.md).

**Nível:** 7.º-10.º ano · **Duração:** 2 sessões de 50 minutos · **Grupos:** de 2 · **Sensores:** joystick · **Saída:** fita de leds (opcional)

Cada gesto com o joystick acende uma cor, como os truques de um videojogo. Continua a situação 10 do kit, *Atrapa la moneda*, onde o joystick move a personagem.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Parado** | Sem lhe tocar, e também com o dedo em cima sem o mexer |
| **Círculo** | Voltas completas pela borda, uma ou mais por segundo. Umas séries num sentido e outras no outro |
| **Ziguezague** | De um lado para o outro, esquerda e direita, sem parar |
| **Sacudida** | Toques curtos e rápidos para cima e para baixo |

Quem grava já está a fazer o gesto antes de outra pessoa carregar em **A**. Segura o joystick sempre na mesma posição.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Parado, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Circulo, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.Ziguezague, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Sacudida, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Verificação

Uma pessoa faz 12 gestos em desordem e outra, sem olhar para a mão, adivinha-os pela cor. Depois, troquem de pessoa: acerta igual com quem não gravou?

## Modelo ou regra?

Para saber se o joystick está à esquerda basta uma regra. Para reconhecer um círculo é preciso ver como mudam os dois eixos durante um segundo. Vejam na ficha as colunas de variação, `joystick_x_var` e `joystick_y_var`: como são em cada gesto?

## Para pensar

- O modelo não sabe a ordem das posições, só a média, a variação, o mínimo e o máximo. Consegue distinguir um círculo para a direita de outro para a esquerda?
- Qual dos teus gestos se confundiria com «Círculo»?

## Para ir mais longe

- Inventa um gesto teu e acrescenta-o como classe nova.
- Faz uma palavra-passe: dois gestos seguidos, por ordem, abrem uma porta com o servo.
