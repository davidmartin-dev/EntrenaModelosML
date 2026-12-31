# micro:bit 5. Registo desportivo

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/microbit/5-registro-deportivo.md).

**Nível:** 9.º ano e secundário · **Duração:** 3 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

A placa aponta a cada segundo o que está a fazer quem a leva. Depois, os dados analisam-se numa folha de cálculo. Adaptada de [AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/), da Fundação Micro:bit.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Parado** | Em pé, sentado e com o braço em diferentes posturas |
| **Andar** | Uma série devagar, outra normal e outra depressa |
| **Correr** | Em linha reta e com curvas, no recreio ou no ginásio |

Placa no pulso esquerdo, como um relógio, com o logótipo para cima.

## Programa

Antes de o colar, acrescenta a extensão de registo: no MakeCode, **Extensões** e **datalogger**. Sem ela, o programa dá erro.

```javascript
let registando = false
let atividade = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("atividade")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    registando = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    registando = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    registando = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("atividade")
})
loops.everyInterval(1000, function () {
    if (registando) {
        atividade = -1
        if (miModelo.seDetecta(ClaseML.Parado)) {
            atividade = 0
        } else if (miModelo.seDetecta(ClaseML.Andar)) {
            atividade = 1
        } else if (miModelo.seDetecta(ClaseML.Correr)) {
            atividade = 2
        }
        datalogger.log(datalogger.createCV("atividade", atividade))
    }
})
```

- **A** começa a apontar, **B** para e **A+B** apaga os dados. Na tabela, 0 é parado, 1 andar, 2 correr e -1 «não sei».
- Carregar o programa apaga as linhas que houvesse na placa: transfere antes o CSV com que treinaste.

## Analisar os dados

1. Liga a placa, abre **MY_DATA.HTM** na unidade **MICROBIT** e transfere o CSV.
2. Abre-o numa folha de cálculo. Se as atividades estiverem na coluna B, `=CONTAR.SE(B:B;1)` dá os segundos a andar.
3. Desenha um gráfico da atividade ao longo do tempo.

## Verificação

Segue um plano com cronómetro: 30 segundos parado, 60 a andar e 30 a correr. Compara os segundos da tabela com o plano.

## Para pensar

- Que segundos aparecem como «não sei»? Coincidem com as mudanças de atividade?
- A quem serviriam estes dados? Quem deveria poder vê-los?

## Para ir mais longe

- Regista uma guarda-redes e uma médio durante um jogo, com a sua autorização, e compara os seus gráficos.
- Acrescenta uma classe tua, de um desporto, como **Lançar**.
