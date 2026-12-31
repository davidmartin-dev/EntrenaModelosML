# micro:bit 3. Lagun ipuin-kontalaria

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/microbit/3-amigo-cuentacuentos.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-2 · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 3 edo 4koak · **Sentsoreak:** azelerometroa

Pelutxe batek plaka lepoan darama eta aurpegiekin eta soinuekin erreakzionatzen du ipuinean gertatzen zaionaren aurrean: jauzi, itzulipurdi edo lo egiten du. Micro:bit Fundazioaren [AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/) jardueratik egokitua.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Saltoka** | Pelutxeak jarraian saltatzen du 10 segundoetan |
| **Itzulipurdika** | Itzulipurdiak jarraian, batzuk aurrerantz eta beste batzuk alde batera |
| **Lotan** | Etzanda ahoz gora, ahoz behera eta alboka, mugitu gabe |

Plaka pelutxearen lepoan, aurrera begira. Erabili **azelerometroa bakarrik**: mikrofonoarekin, plakak bere soinuak entzungo lituzke.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Saltoka, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Saltoka, function (iraupena) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Itzulipurdika, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Itzulipurdika, function (iraupena) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Lotan, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Lotan, function (iraupena) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

Plakak mugimendua egin eta segundo batera edo bira erantzuten du. Ipuinean, errepikatu mugimendu bakoitza pelutxeak erreakzionatu arte.

## Egiaztapena

Pertsona batek pelutxea mugitzen du eta beste batek, begiratu gabe, zer egiten ari den esaten du soinuagatik. Egin 10 mugimendu nahasian eta zenbatu asmatutakoak.

## Pentsatzeko

- Noiz agertzen da pantaila hutsik? Hobe da pelutxeak ezer ez egitea ala huts egitea?
- Aldatu gutxieneko segurtasuna 40ra eta 90era. Zer irabazten eta zer galtzen du ipuinak balio bakoitzarekin?

## Haratago joateko

- Aldatu klaseak zuen ipuin bateko eszenengatik eta grabatu berriro.
- Marraztu aurpegiak **erakutsi LEDak** blokearekin.
