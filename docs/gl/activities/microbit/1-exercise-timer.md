# micro:bit 1. Temporizador de exercicio

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/microbit/1-temporizador-ejercicio.md), vale o orixinal.

**Nivel:** 1º-2º de ESO · **Duración:** 2 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

A placa vai no pulso, sabe se te estás movendo e conta os segundos de exercicio e de descanso. Adaptada de [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/), da Fundación Micro:bit.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Exercicio** | Correr no sitio, dar saltos abertos e camiñar á présa: unha quenda de 10 filas de cada cousa |
| **Sen exercicio** | Sen moverse, de pé, co brazo apoiado e coa man cara a arriba: unha quenda de cada postura |

Placa no pulso, sempre o mesmo e co logo cara ao mesmo lado.

## Programa

```javascript
let exercicio = 0
let descanso = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Exercicio, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Exercicio, function (duracion) {
    basic.clearScreen()
    exercicio += duracion
})
miModelo.alEmpezar(ClaseML.SenExercicio, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.SenExercicio, function (duracion) {
    basic.clearScreen()
    descanso += duracion
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(exercicio / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(descanso / 1000))
})
```

- O botón **A** mostra os segundos de exercicio e o **B**, os de descanso. O botón de reinicio, detrás da placa, ponos a cero.
- O tempo súmase **ao rematar** cada clase. Para ver o de exercicio, para antes de premer A.
- Con dúas clases e seguridade mínima 50, a placa nunca responde «non o sei» e non se perde tempo.
- Con 2 medidas iguais, un segundo solto non corta a conta. A placa tarda uns dous segundos en cambiar de cara.

## Comprobación

Reinicia a placa, fai exercicio 30 segundos cun cronómetro, queda quieto 5 segundos e preme A. Apunta o número e repíteo tres veces. Canto se afasta de 30?

## Para pensar

- Na ficha do modelo, que pregunta fai primeiro a árbore? Poderías escribir ti esa regra sen aprendizaxe automática?
- Pásalle a placa a outra persoa. Segue funcionando? E no nocello?
- Que pasa se fas agachadas e non as gravaches?

## Para ir máis alá

- Grava filas doutra persoa do grupo, volve adestrar e repite a comprobación.
- Fai que soe unha melodía ao chegar a 60 segundos.
