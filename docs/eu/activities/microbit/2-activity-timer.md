# micro:bit 2. Jarduera-tenporizadorea

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/microbit/2-temporizador-actividades.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-3 · **Iraupena:** 50 minutuko 2 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** azelerometroa

Plaka orkatilan doa eta oinez, saltoka eta geldirik zenbat denbora zauden zenbatzen du. Micro:bit Fundazioaren [AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/) jardueratik egokitua.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Oinez** | Txanda bat poliki, beste bat normal eta beste bat azkar |
| **Saltoka** | Jarraian jauzika 10 segundoetan. Atseden hartu txanden artean |
| **Geldirik** | Zutik, eserita eta oina pixka bat mugituz |

Plaka eskuineko orkatilaren barrualdean, B botoia gorantz.

## Programa

```javascript
let oinez = 0
let saltoka = 0
let geldirik = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Oinez, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Oinez, function (iraupena) {
    basic.clearScreen()
    oinez += iraupena
})
miModelo.alEmpezar(ClaseML.Saltoka, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Saltoka, function (iraupena) {
    basic.clearScreen()
    saltoka += iraupena
})
miModelo.alEmpezar(ClaseML.Geldirik, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Geldirik, function (iraupena) {
    basic.clearScreen()
    geldirik += iraupena
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(oinez / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(saltoka / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(geldirik / 1000))
})
```

- **A** botoiak oinezko segundoak erakusten ditu, **B** botoiak jauzietakoak eta **A+B** konbinazioak geldirik egotekoak.
- Plakak «ez dakit» erantzuten duen denbora ez zaio inongo klaseri gehitzen.

## Egiaztapena

Berrabiarazi plaka, egin jauzi 30 segundoz, egon geldirik 5 eta sakatu B. Errepikatu oinez, A botoiarekin. Zein jarduerarekin huts egiten du gehien? Alderatu fitxako nahasmen-matrizearekin.

## Pentsatzeko

- Zein errenkadak dute antz handiena elkarrekin, oinezkoek ala saltokakoek? Begiratu `var_x`, `var_y` eta `var_z` zutabeetan.
- Saiatu eredua engainatzen: egin jauzi beste oinarekin, mugitu hanka eserita. Zein adibide falta zaizkio?

## Haratago joateko

- Gehitu **Eskailerak igo** klasea, entrenatu berriro eta erakutsi haren denbora logotipoa ukitzean.
- Entrenatu zuhaitz bat eta baso txiki bat, eta alderatu **3. Probak** atalean errenkada berekin.
