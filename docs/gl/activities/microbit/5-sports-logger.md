# micro:bit 5. Rexistro deportivo

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/microbit/5-registro-deportivo.md), vale o orixinal.

**Nivel:** 3º-4º de ESO e Bacharelato · **Duración:** 3 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

A placa apunta cada segundo que está facendo quen a leva. Despois, os datos analízanse nunha folla de cálculo. Adaptada de [AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/), da Fundación Micro:bit.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Quieto** | De pé, sentado e co brazo en distintas posturas |
| **Camiñar** | Unha quenda amodo, outra normal e outra á présa |
| **Correr** | En liña recta e con xiros, no patio ou no ximnasio |

Placa no pulso esquerdo, como un reloxo, co logo cara a arriba.

## Programa

Antes de pegalo, engade a extensión de rexistro: en MakeCode, **Extensións** e **datalogger**. Sen ela, o programa dá erro.

```javascript
let rexistrando = false
let actividade = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("actividade")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    rexistrando = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    rexistrando = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    rexistrando = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("actividade")
})
loops.everyInterval(1000, function () {
    if (rexistrando) {
        actividade = -1
        if (miModelo.seDetecta(ClaseML.Quieto)) {
            actividade = 0
        } else if (miModelo.seDetecta(ClaseML.Caminar)) {
            actividade = 1
        } else if (miModelo.seDetecta(ClaseML.Correr)) {
            actividade = 2
        }
        datalogger.log(datalogger.createCV("actividade", actividade))
    }
})
```

- **A** empeza a apuntar, **B** para e **A+B** borra os datos. Na táboa, 0 é quieto, 1 camiñar, 2 correr e -1 «non o sei».
- Cargar o programa borra as filas que houbese na placa: descarga antes o CSV co que adestraches.

## Analizar os datos

1. Conecta a placa, abre **MY_DATA.HTM** na unidade **MICROBIT** e descarga o CSV.
2. Ábreo nunha folla de cálculo. Se as actividades están na columna B, `=CONTAR.SI(B:B;1)` dá os segundos camiñando.
3. Debuxa un gráfico da actividade ao longo do tempo.

## Comprobación

Segue un plan con cronómetro: 30 segundos quieto, 60 camiñando e 30 correndo. Compara os segundos da táboa co plan.

## Para pensar

- Que segundos saen como «non o sei»? Coinciden cos cambios de actividade?
- A quen lle servirían estes datos? Quen debería poder velos?

## Para ir máis alá

- Rexistra unha porteira e unha centrocampista durante un partido, co seu permiso, e compara os seus gráficos.
- Engade unha clase propia dun deporte, como **Lanzar**.
