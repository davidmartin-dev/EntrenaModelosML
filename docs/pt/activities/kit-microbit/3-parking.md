# Kit micro:bit 3. Estacionar melhor

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-microbit/3-aparcar.md).

**Nível:** 8.º-10.º ano · **Duração:** 2 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** ultrassons · **Saídas:** semáforo e buzzer

O assistente não vê só a que distância está o carro, também como se move. Continua a situação 9 do kit, *Aparcar con el oído*, que apita mais depressa quanto mais perto está.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

Cola o sensor na «parede», à altura de uma caixa de sapatos que faz de carro. Marca no chão 20, 100 e 200 cm.

| Classe | Como gravá-la |
| --- | --- |
| **Parado** | Carro parado. Uma série a 20 cm, outra a 100 e outra a 200 |
| **Vem devagar** | De 200 a 50 cm em 10 segundos |
| **Vem depressa** | De 200 a 20 cm em 3 segundos. Para a gravação ao chegar e repete 10 vezes |
| **Afasta-se** | De 20 a 200 cm, umas vezes devagar e outras depressa |

- Começa a mover o carro antes de carregar em **A**. Ao chegar, carrega em **A** outra vez para parar: uma linha com o carro já parado ficaria na classe errada.
- Com o carro parado quase todas as linhas são iguais. Move-o uns centímetros entre uma série e outra.
- Mantém a caixa de frente: se se entortar, o eco perde-se e o sensor marca 400.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Parado, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.VemDevagar, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.VemDepressa, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.AfastaSe, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Junta as duas ideias: o modelo diz como se move e uma regra vê se está perto.

## Verificação

Façam 5 vezes cada movimento, em desordem, e apontem a resposta. O aviso demora entre um e dois segundos. Quanto avança o carro nesse tempo?

## Modelo ou regra?

Aqui a regra é boa rival. Experimenta com `eco_cambio`: se for muito negativo, vem depressa. Escrevam os limites à mão e comparem os acertos com o mesmo CSV de teste. Vale a pena o modelo?

## Para pensar

- O que acontece se passar uma pessoa? E com um carro coberto de tecido?
- Deixarias um carro a sério travar sozinho com este modelo? O que mais lhe pedirias?

## Para ir mais longe

- Baixa uma cancela com o servo quando o carro «Vem depressa».
- Grava também uma pessoa a andar e acrescenta uma classe para ela.
