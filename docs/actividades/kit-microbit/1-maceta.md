# Kit de micro:bit 1. La maceta que avisa

**Nivel:** 1º-3º de ESO · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** humedad de tierra y luz LDR · **Salida:** semáforo

La maceta mira la tierra y la luz a la vez y avisa con el semáforo. Continúa la situación 6 del kit, *La maceta inteligente*, que decide cuándo regar con un umbral.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

Prepara tres vasos de tierra: seca, húmeda y muy mojada. Así no hay que esperar días. Para el sol, usa una linterna o la ventana.

| Clase | Cómo grabarla |
| --- | --- |
| **Bien** | Tierra húmeda o muy mojada, con la luz del aula. Una tanda a la sombra |
| **Necesita agua** | Tierra seca. Una tanda con la luz del aula, otra a la sombra y otra con la linterna |
| **Demasiado sol** | Tierra húmeda y la linterna o el sol sobre la LDR, más cerca y más lejos |

- Saca y vuelve a clavar el sensor entre una tanda y otra, sin mojar la parte de los cables. Con todo quieto, las filas salen iguales y se descartan.
- Mira en la gráfica si el número sube o baja al mojar la tierra. Depende del módulo.
- Limpia y seca el sensor al terminar: se estropea si vive en la tierra mojada.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Bien, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.NecesitaAgua, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.DemasiadoSol, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

Con **cambiar de clase tras 3 medidas iguales**, una sombra que pasa no cambia el aviso.

## Comprobación

Prepara 12 situaciones en desorden: 4 de cada clase, con otra tierra u otra planta. Apunta lo que esperabas y lo que dice el semáforo.

## ¿Modelo o regla?

Escribid las reglas con dos umbrales: uno para la tierra y otro para la luz. Comparadlas con las preguntas del árbol. ¿Qué debe decir la maceta con tierra seca y mucho sol? En la ficha lo hemos decidido nosotros. ¿Dónde está escrito en el modelo?

## Para pensar

- ¿Sirve el mismo modelo para un cactus?
- ¿Quién ha decidido qué es «demasiado» sol, el modelo o quien grabó las filas?

## Para ir más allá

- Usa el servo para girar una sombrilla de cartón con «Demasiado sol».
- Mira en la ficha qué sensor pesa más y prueba a quitar el otro.
