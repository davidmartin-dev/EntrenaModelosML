# Kit de micro:bit 2. La caja que nota quién la toca

**Nivel:** 1º-3º de ESO · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** acelerómetro de la placa, vibración y luz LDR · **Salidas:** semáforo y zumbador

La caja distingue si la mueven, la golpean o la abren, y solo hace saltar la alarma cuando toca. Continúa la situación 5 del kit, *Sistema de alarma para una caja secreta*, que avisa con un imán y un sensor Reed.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

Usa una caja opaca con tapa. Dentro van la placa con sus pilas, el sensor de vibración pegado al fondo y la LDR mirando a la tapa. El semáforo asoma por un agujero.

| Clase | Cómo grabarla |
| --- | --- |
| **En reposo** | Cerrada y quieta. Una tanda con alguien andando cerca o apoyándose en la mesa |
| **La mueven** | Cerrada y en la mano: levantarla, girarla y llevarla de un sitio a otro sin parar |
| **La golpean** | Cerrada, con golpes suaves de los nudillos, uno o más por segundo |
| **Abierta** | Tapa quitada. Una tanda con mucha luz, otra con poca y otra metiendo la mano |

Graba desde el lector, con el cable por un agujero: con la caja cerrada no se llega a los botones.

## Programa

```javascript
let veces = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.EnReposo, function () {
    basic.showNumber(veces)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.LaMueven, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.LaGolpean, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Abierta, function () {
    veces += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Comprobación

Una persona del grupo hace 12 acciones en desorden y las demás, sin mirar, dicen qué ha hecho por el semáforo y los pitidos. Después, déjala diez minutos en una mesa con gente trabajando: ¿cuántas falsas alarmas da?

## ¿Modelo o regla?

Para saber si está abierta basta con un sensor y un «si... entonces». ¿Y para distinguir un golpe de un movimiento? Mirad las dos clases en la gráfica y probad a escribir la regla.

## Para pensar

- ¿Qué pasa si alguien la abre a oscuras?
- ¿Qué es peor en esta caja, una falsa alarma o un robo sin aviso? ¿Cambiarías la seguridad mínima?

## Para ir más allá

- Añade el sensor Reed con el imán en la tapa. Comprueba antes en la gráfica que cambia: en nuestras pruebas no siempre respondió.
- Mueve un pestillo con el servo cuando la caja está «En reposo».
