# micro:bit 5. Registro deportivo

**Nivel:** 3º-4º de ESO y Bachillerato · **Duración:** 3 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** acelerómetro

La placa apunta cada segundo qué está haciendo quien la lleva. Después, los datos se analizan en una hoja de cálculo. Adaptada de [AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/), de la Fundación Micro:bit.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Quieto** | De pie, sentado y con el brazo en distintas posturas |
| **Andar** | Una tanda despacio, otra normal y otra deprisa |
| **Correr** | En línea recta y con giros, en el patio o en el gimnasio |

Placa en la muñeca izquierda, como un reloj, con el logo hacia arriba.

## Programa

Antes de pegarlo, añade la extensión de registro: en MakeCode, **Extensiones** y **datalogger**. Sin ella, el programa da error.

```javascript
let registrando = false
let actividad = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("actividad")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    registrando = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    registrando = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    registrando = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("actividad")
})
loops.everyInterval(1000, function () {
    if (registrando) {
        actividad = -1
        if (miModelo.seDetecta(ClaseML.Quieto)) {
            actividad = 0
        } else if (miModelo.seDetecta(ClaseML.Andar)) {
            actividad = 1
        } else if (miModelo.seDetecta(ClaseML.Correr)) {
            actividad = 2
        }
        datalogger.log(datalogger.createCV("actividad", actividad))
    }
})
```

- **A** empieza a apuntar, **B** para y **A+B** borra los datos. En la tabla, 0 es quieto, 1 andar, 2 correr y -1 «no lo sé».
- Cargar el programa borra las filas que hubiera en la placa: descarga antes el CSV con el que entrenaste.

## Analizar los datos

1. Conecta la placa, abre **MY_DATA.HTM** en la unidad **MICROBIT** y descarga el CSV.
2. Ábrelo en una hoja de cálculo. Si las actividades están en la columna B, `=CONTAR.SI(B:B;1)` da los segundos andando.
3. Dibuja un gráfico de la actividad a lo largo del tiempo.

## Comprobación

Sigue un plan con cronómetro: 30 segundos quieto, 60 andando y 30 corriendo. Compara los segundos de la tabla con el plan.

## Para pensar

- ¿Qué segundos salen como «no lo sé»? ¿Coinciden con los cambios de actividad?
- ¿A quién le servirían estos datos? ¿Quién debería poder verlos?

## Para ir más allá

- Registra a una portera y a una centrocampista durante un partido, con su permiso, y compara sus gráficos.
- Añade una clase propia de un deporte, como **Lanzar**.
