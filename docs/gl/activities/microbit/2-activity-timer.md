# micro:bit 2. Temporizador de actividades

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/microbit/2-temporizador-actividades.md), vale o orixinal.

**Nivel:** 1º-3º de ESO · **Duración:** 2 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

A placa vai no nocello e conta canto tempo camiñas, saltas e estás quieto. Adaptada de [AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/), da Fundación Micro:bit.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Camiñar** | Unha quenda amodo, outra normal e outra á présa |
| **Saltar** | Saltos seguidos durante os 10 segundos. Descansa entre quendas |
| **Quieto** | De pé, sentado e movendo un pouco o pé |

Placa na parte interior do nocello dereito, co botón B cara a arriba.

## Programa

```javascript
let caminar = 0
let saltar = 0
let quieto = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Caminar, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Caminar, function (duracion) {
    basic.clearScreen()
    caminar += duracion
})
miModelo.alEmpezar(ClaseML.Saltar, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Saltar, function (duracion) {
    basic.clearScreen()
    saltar += duracion
})
miModelo.alEmpezar(ClaseML.Quieto, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Quieto, function (duracion) {
    basic.clearScreen()
    quieto += duracion
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(caminar / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(saltar / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(quieto / 1000))
})
```

- **A** mostra os segundos camiñando, **B** os de saltos e **A+B** os de estar quieto.
- O tempo que a placa responde «non o sei» non se suma a ningunha clase.

## Comprobación

Reinicia a placa, salta 30 segundos, queda quieto 5 e preme B. Repíteo camiñando, con A. Con que actividade se equivoca máis? Compárao coa matriz de confusión da ficha.

## Para pensar

- Que filas se parecen máis entre si, as de camiñar ou as de saltar? Mírao nas columnas `var_x`, `var_y` e `var_z`.
- Intenta enganar o modelo: salta co outro pé, move a perna sentado. Que exemplos lle faltan?

## Para ir máis alá

- Engade a clase **Subir escaleiras**, adestra outra vez e mostra o seu tempo ao tocar o logo.
- Adestra unha árbore e un bosque pequeno, e compáraos en **3. Probas** coas mesmas filas.
