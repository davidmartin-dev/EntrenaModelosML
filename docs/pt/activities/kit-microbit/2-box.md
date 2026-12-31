# Kit micro:bit 2. A caixa que sente quem lhe toca

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-microbit/2-caja.md).

**Nível:** 7.º-9.º ano · **Duração:** 2 ou 3 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro da placa, vibração e luz LDR · **Saídas:** semáforo e buzzer

A caixa distingue se a mexem, se lhe batem ou se a abrem, e só faz disparar o alarme quando é preciso. Continua a situação 5 do kit, *Sistema de alarma para una caja secreta*, que avisa com um íman e um sensor Reed.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

Usa uma caixa opaca com tampa. Dentro vão a placa com as suas pilhas, o sensor de vibração colado ao fundo e a LDR virada para a tampa. O semáforo espreita por um buraco.

| Classe | Como gravá-la |
| --- | --- |
| **Em repouso** | Fechada e parada. Uma série com alguém a andar perto ou a apoiar-se na mesa |
| **Mexida** | Fechada e na mão: levantá-la, rodá-la e levá-la de um sítio para outro sem parar |
| **Batida** | Fechada, com pancadas leves dos nós dos dedos, uma ou mais por segundo |
| **Aberta** | Sem tampa. Uma série com muita luz, outra com pouca e outra a meter a mão |

Grava a partir do leitor, com o cabo por um buraco: com a caixa fechada não se chega aos botões.

## Programa

```javascript
let vezes = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.EmRepouso, function () {
    basic.showNumber(vezes)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.Mexida, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.Batida, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Aberta, function () {
    vezes += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Verificação

Uma pessoa do grupo faz 12 ações em desordem e as outras, sem olhar, dizem o que fez pelo semáforo e pelos apitos. Depois, deixa-a dez minutos numa mesa com gente a trabalhar: quantos falsos alarmes dá?

## Modelo ou regra?

Para saber se está aberta basta um sensor e um «se... então». E para distinguir uma pancada de um movimento? Vejam as duas classes no gráfico e tentem escrever a regra.

## Para pensar

- O que acontece se alguém a abrir às escuras?
- O que é pior nesta caixa, um falso alarme ou um roubo sem aviso? Mudarias a segurança mínima?

## Para ir mais longe

- Acrescenta o sensor Reed com o íman na tampa. Verifica antes no gráfico se muda: nos nossos testes nem sempre respondeu.
- Mexe um trinco com o servo quando a caixa está «Em repouso».
