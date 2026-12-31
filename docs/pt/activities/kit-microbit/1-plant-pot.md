# Kit micro:bit 1. O vaso que avisa

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-microbit/1-maceta.md).

**Nível:** 7.º-9.º ano · **Duração:** 2 ou 3 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** humidade da terra e luz LDR · **Saída:** semáforo

O vaso observa a terra e a luz ao mesmo tempo e avisa com o semáforo. Continua a situação 6 do kit, *La maceta inteligente*, que decide quando regar com um limiar.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

Prepara três copos de terra: seca, húmida e muito molhada. Assim não é preciso esperar dias. Para o sol, usa uma lanterna ou a janela.

| Classe | Como gravá-la |
| --- | --- |
| **Bem** | Terra húmida ou muito molhada, com a luz da sala. Uma série à sombra |
| **Precisa de água** | Terra seca. Uma série com a luz da sala, outra à sombra e outra com a lanterna |
| **Sol a mais** | Terra húmida e a lanterna ou o sol sobre a LDR, mais perto e mais longe |

- Tira e volta a espetar o sensor entre uma série e outra, sem molhar a parte dos cabos. Com tudo parado, as linhas saem iguais e descartam-se.
- Vê no gráfico se o número sobe ou desce ao molhar a terra. Depende do módulo.
- Limpa e seca o sensor no fim: estraga-se se viver na terra molhada.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Bem, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.PrecisaDeAgua, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.SolAMais, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

Com **mudar de classe após 3 medidas iguais**, uma sombra que passa não muda o aviso.

## Verificação

Prepara 12 situações em desordem: 4 de cada classe, com outra terra ou outra planta. Aponta o que esperavas e o que diz o semáforo.

## Modelo ou regra?

Escrevam as regras com dois limiares: um para a terra e outro para a luz. Comparem-nas com as perguntas da árvore. O que deve dizer o vaso com terra seca e muito sol? Na ficha decidimos nós. Onde está escrito no modelo?

## Para pensar

- Serve o mesmo modelo para um cato?
- Quem decidiu o que é sol «a mais», o modelo ou quem gravou as linhas?

## Para ir mais longe

- Usa o servo para rodar um guarda-sol de cartão com «Sol a mais».
- Vê na ficha que sensor pesa mais e experimenta tirar o outro.
