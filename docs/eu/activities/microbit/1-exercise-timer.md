# micro:bit 1. Ariketa-tenporizadorea

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/microbit/1-temporizador-ejercicio.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-2 · **Iraupena:** 50 minutuko 2 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** azelerometroa

Plaka eskumuturrean doa, mugitzen ari zaren badaki eta ariketako eta atsedeneko segundoak zenbatzen ditu. Micro:bit Fundazioaren [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/) jardueratik egokitua.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Ariketa** | Lekuan korrika egin, jauzi irekiak egin eta azkar ibili: 10 errenkadako txanda bat gauza bakoitzetik |
| **Ariketarik gabe** | Mugitu gabe, zutik, besoa bermatuta eta eskua gorantz: txanda bat jarrera bakoitzetik |

Plaka eskumuturrean, beti berean eta logotipoa alde berera begira.

## Programa

```javascript
let ariketa = 0
let atsedena = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Ariketa, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Ariketa, function (iraupena) {
    basic.clearScreen()
    ariketa += iraupena
})
miModelo.alEmpezar(ClaseML.AriketarikGabe, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.AriketarikGabe, function (iraupena) {
    basic.clearScreen()
    atsedena += iraupena
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(ariketa / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(atsedena / 1000))
})
```

- **A** botoiak ariketako segundoak erakusten ditu eta **B** botoiak, atsedenekoak. Plakaren atzeko berrabiarazteko botoiak zeroan jartzen ditu.
- Denbora klase bakoitza **amaitzean** gehitzen da. Ariketakoa ikusteko, gelditu A sakatu aurretik.
- Bi klaserekin eta 50eko gutxieneko segurtasunarekin, plakak ez du inoiz «ez dakit» erantzuten eta ez da denborarik galtzen.
- 2 neurketa berdinekin, segundo solte batek ez du kontua eteten. Plakak bi segundo inguru behar ditu aurpegia aldatzeko.

## Egiaztapena

Berrabiarazi plaka, egin ariketa 30 segundoz kronometro batekin, egon geldirik 5 segundoz eta sakatu A. Apuntatu zenbakia eta errepikatu hiru aldiz. Zenbat urruntzen da 30etik?

## Pentsatzeko

- Ereduaren fitxan, zein galdera egiten du lehenengo zuhaitzak? Idatz zenezake zuk arau hori ikasketa automatikorik gabe?
- Eman plaka beste pertsona bati. Funtzionatzen jarraitzen du? Eta orkatilan?
- Zer gertatzen da kuklilletan jarri eta altxatzen bazara eta grabatu ez baduzu?

## Haratago joateko

- Grabatu taldeko beste pertsona baten errenkadak, entrenatu berriro eta errepikatu egiaztapena.
- Egin melodia batek jo dezala 60 segundora iristean.
