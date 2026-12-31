# Kit de micro:bit 4. Xestos co joystick

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-microbit/4-joystick.md), vale o orixinal.

**Nivel:** 1º-4º de ESO · **Duración:** 2 sesións de 50 minutos · **Grupos:** de 2 · **Sensores:** joystick · **Saída:** tira de ledes (opcional)

Cada xesto co joystick acende unha cor, como os trucos dun videoxogo. Continúa a situación 10 do kit, *Atrapa la moneda*, onde o joystick move o personaxe.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Quieto** | Sen tocalo, e tamén co dedo enriba sen movelo |
| **Círculo** | Voltas completas polo bordo, unha ou máis por segundo. Unhas quendas nun sentido e outras no outro |
| **Zigzag** | De lado a lado, esquerda e dereita, sen parar |
| **Sacudida** | Golpes curtos e rápidos cara a arriba e cara a abaixo |

Quen grava ten o xesto en marcha antes de que outra persoa prema **A**. Suxeita o joystick sempre na mesma posición.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Quieto, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Circulo, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.Zigzag, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Sacudida, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Comprobación

Unha persoa fai 12 xestos en desorde e outra, sen mirar a man, adivíñaos pola cor. Despois, cambiade de persoa: acerta igual con quen non gravou?

## Modelo ou regra?

Para saber se o joystick está á esquerda abonda cunha regra. Para recoñecer un círculo hai que ver como cambian os dous eixes durante un segundo. Mirade na ficha as columnas de variación, `joystick_x_var` e `joystick_y_var`: como son en cada xesto?

## Para pensar

- O modelo non sabe a orde das posicións, só a media, a variación, o mínimo e o máximo. Pode distinguir un círculo á dereita doutro á esquerda?
- Que xesto dos teus se confundiría con «Círculo»?

## Para ir máis alá

- Inventa un xesto propio e engádeo como clase nova.
- Fai un contrasinal: dous xestos seguidos, en orde, abren unha porta co servo.
