# micro:bit kita 4. Keinuak joystickarekin

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-microbit/4-joystick.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-4 · **Iraupena:** 50 minutuko 2 saio · **Taldeak:** 2koak · **Sentsoreak:** joysticka · **Irteera:** led-zerrenda (aukerakoa)

Joystickarekin egindako keinu bakoitzak kolore bat pizten du, bideojoko bateko trukoek bezala. Kitaren 10. egoeraren jarraipena da, *Atrapa la moneda*, non joystickak pertsonaia mugitzen duen.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Geldirik** | Ukitu gabe, eta hatza gainean mugitu gabe ere bai |
| **Zirkulua** | Bira osoak ertzetik, bat edo gehiago segundoko. Txanda batzuk noranzko batean eta beste batzuk bestean |
| **Sigi-saga** | Alde batetik bestera, ezkerra eta eskuina, gelditu gabe |
| **Astindua** | Kolpe labur eta azkarrak gorantz eta beherantz |

Grabatzen duenak keinua martxan du beste pertsona batek **A** sakatu aurretik. Eutsi joystickari beti posizio berean.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Geldirik, function () {
    salidasML.encenderTira(0, ColorML.Rojo)
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.Zirkulua, function () {
    salidasML.encenderTira(30, ColorML.Azul)
    basic.showIcon(IconNames.Target)
})
miModelo.alEmpezar(ClaseML.SigiSaga, function () {
    salidasML.encenderTira(15, ColorML.Verde)
    basic.showIcon(IconNames.SmallDiamond)
})
miModelo.alEmpezar(ClaseML.Astindua, function () {
    salidasML.encenderTira(30, ColorML.Rojo)
    basic.showIcon(IconNames.Surprised)
})
```

## Egiaztapena

Pertsona batek 12 keinu egiten ditu nahasian eta beste batek, eskua begiratu gabe, koloreagatik asmatzen ditu. Gero, aldatu pertsona: berdin asmatzen du grabatu ez zuenarekin?

## Eredua ala araua?

Joysticka ezkerrean dagoen jakiteko nahikoa da arau bat. Zirkulu bat ezagutzeko, bi ardatzak segundo batean nola aldatzen diren ikusi behar da. Begiratu fitxan aldakuntza-zutabeak, `joystick_x_var` eta `joystick_y_var`: nolakoak dira keinu bakoitzean?

## Pentsatzeko

- Ereduak ez daki posizioen ordena, batezbestekoa, aldakuntza, minimoa eta maximoa bakarrik. Bereiz dezake eskuinerako zirkulu bat ezkerrerakotik?
- Zure keinuetatik zein nahasiko litzateke «Zirkulua» klasearekin?

## Haratago joateko

- Asmatu zure keinu bat eta gehitu klase berri gisa.
- Egin pasahitz bat: bi keinu jarraian, ordenan, ate bat irekitzen dute servoarekin.
