# Kit de micro:bit 3. Aparcar mejor

**Nivel:** 2º-4º de ESO · **Duración:** 2 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** ultrasonidos · **Salidas:** semáforo y zumbador

El asistente no solo mira a qué distancia está el coche, también cómo se mueve. Continúa la situación 9 del kit, *Aparcar con el oído*, que pita más deprisa cuanto más cerca está.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

Pega el sensor en la «pared», a la altura de una caja de zapatos que hace de coche. Marca en el suelo 20, 100 y 200 cm.

| Clase | Cómo grabarla |
| --- | --- |
| **Quieto** | Coche parado. Una tanda a 20 cm, otra a 100 y otra a 200 |
| **Se acerca despacio** | De 200 a 50 cm en 10 segundos |
| **Se acerca deprisa** | De 200 a 20 cm en 3 segundos. Para la grabación al llegar y repite 10 veces |
| **Se aleja** | De 20 a 200 cm, unas veces despacio y otras deprisa |

- Empieza a mover el coche antes de pulsar **A**. Al llegar, pulsa **A** otra vez para parar: una fila con el coche ya quieto estaría en la clase equivocada.
- Con el coche quieto casi todas las filas son iguales. Muévelo unos centímetros entre una tanda y otra.
- Mantén la caja de frente: si se tuerce, el eco se pierde y el sensor marca 400.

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
miModelo.alEmpezar(ClaseML.SeAcercaDespacio, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.SeAcercaDeprisa, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.SeAleja, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Mezcla las dos ideas: el modelo dice cómo se mueve y una regla mira si está cerca.

## Comprobación

Haced 5 veces cada movimiento, en desorden, y apuntad la respuesta. El aviso tarda entre uno y dos segundos. ¿Cuánto avanza el coche en ese tiempo?

## ¿Modelo o regla?

Aquí la regla es buena rival. Prueba con `eco_cambio`: si es muy negativo, se acerca deprisa. Escribid los límites a mano y comparad los aciertos con el mismo CSV de prueba. ¿Merece la pena el modelo?

## Para pensar

- ¿Qué pasa si se cruza una persona? ¿Y con un coche cubierto de tela?
- ¿Dejarías que frenara solo un coche de verdad con este modelo? ¿Qué más le pedirías?

## Para ir más allá

- Baja una barrera con el servo cuando el coche «Se acerca deprisa».
- Graba también una persona andando y añade una clase para ella.
