# Kit de micro:bit 3. Aparcar mellor

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-microbit/3-aparcar.md), vale o orixinal.

**Nivel:** 2º-4º de ESO · **Duración:** 2 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** ultrasóns · **Saídas:** semáforo e zumbador

O asistente non só mira a que distancia está o coche, tamén como se move. Continúa a situación 9 do kit, *Aparcar con el oído*, que pita máis á présa canto máis preto está.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

Pega o sensor na «parede», á altura dunha caixa de zapatos que fai de coche. Marca no chan 20, 100 e 200 cm.

| Clase | Como gravala |
| --- | --- |
| **Quieto** | Coche parado. Unha quenda a 20 cm, outra a 100 e outra a 200 |
| **Achégase amodo** | De 200 a 50 cm en 10 segundos |
| **Achégase á présa** | De 200 a 20 cm en 3 segundos. Para a gravación ao chegar e repite 10 veces |
| **Afástase** | De 20 a 200 cm, unhas veces amodo e outras á présa |

- Empeza a mover o coche antes de premer **A**. Ao chegar, preme **A** outra vez para parar: unha fila co coche xa quieto estaría na clase equivocada.
- Co coche quieto case todas as filas son iguais. Móveo uns centímetros entre unha quenda e outra.
- Mantén a caixa de fronte: se se torce, o eco pérdese e o sensor marca 400.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Quieto, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.AchegaseAmodo, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.AchegaseAPresa, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.Afastase, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Mestura as dúas ideas: o modelo di como se move e unha regra mira se está preto.

## Comprobación

Facede 5 veces cada movemento, en desorde, e apuntade a resposta. O aviso tarda entre un e dous segundos. Canto avanza o coche nese tempo?

## Modelo ou regra?

Aquí a regra é boa rival. Proba con `eco_cambio`: se é moi negativo, achégase á présa. Escribide os límites á man e comparade os acertos co mesmo CSV de proba. Paga a pena o modelo?

## Para pensar

- Que pasa se se cruza unha persoa? E cun coche cuberto de tea?
- Deixarías que freara só un coche de verdade con este modelo? Que máis lle pedirías?

## Para ir máis alá

- Baixa unha barreira co servo cando o coche «Achégase á présa».
- Grava tamén unha persoa andando e engade unha clase para ela.
