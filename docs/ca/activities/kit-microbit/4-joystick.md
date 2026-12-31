# Kit de micro:bit 4. Gestos amb el joystick

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-microbit/4-joystick.md), val l'original.

**Nivell:** 1r-4t d'ESO · **Durada:** 2 sessions de 50 minuts · **Grups:** de 2 · **Sensors:** joystick · **Sortida:** tira de leds (opcional)

Cada gest amb el joystick encén un color, com els trucs d'un videojoc. Continua la situació 10 del kit, *Atrapa la moneda*, on el joystick mou el personatge.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Quiet** | Sense tocar-lo, i també amb el dit a sobre sense moure'l |
| **Cercle** | Voltes completes per la vora, una o més per segon. Unes tandes en un sentit i altres en l'altre |
| **Ziga-zaga** | De costat a costat, esquerra i dreta, sense parar |
| **Sacsejada** | Cops curts i ràpids cap amunt i cap avall |

Qui grava té el gest en marxa abans que una altra persona premi **A**. Subjecta el joystick sempre en la mateixa posició.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Quiet, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Cercle, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.ZigaZaga, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Sacsejada, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Comprovació

Una persona fa 12 gestos en desordre i una altra, sense mirar la mà, els endevina pel color. Després, canvieu de persona: encerta igual amb qui no va gravar?

## Model o regla?

Per saber si el joystick és a l'esquerra n'hi ha prou amb una regla. Per reconèixer un cercle cal veure com canvien els dos eixos durant un segon. Mireu a la fitxa les columnes de variació, `joystick_x_var` i `joystick_y_var`: com són en cada gest?

## Per pensar

- El model no sap l'ordre de les posicions, només la mitjana, la variació, el mínim i el màxim. Pot distingir un cercle cap a la dreta d'un altre cap a l'esquerra?
- Quin dels teus gestos es confondria amb «Cercle»?

## Per anar més enllà

- Inventa un gest propi i afegeix-lo com a classe nova.
- Fes una contrasenya: dos gestos seguits, en ordre, obren una porta amb el servo.
