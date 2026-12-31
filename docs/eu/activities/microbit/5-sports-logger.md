# micro:bit 5. Kirol-erregistroa

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/microbit/5-registro-deportivo.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 3-4 eta Batxilergoa · **Iraupena:** 50 minutuko 3 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** azelerometroa

Plakak segundo bakoitzean apuntatzen du daramana zer egiten ari den. Gero, datuak kalkulu-orri batean aztertzen dira. Micro:bit Fundazioaren [AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/) jardueratik egokitua.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Geldirik** | Zutik, eserita eta besoa hainbat jarreratan |
| **Oinez** | Txanda bat poliki, beste bat normal eta beste bat azkar |
| **Korrika** | Lerro zuzenean eta biraketekin, patioan edo gimnasioan |

Plaka ezkerreko eskumuturrean, erloju bat bezala, logotipoa gorantz.

## Programa

Itsatsi aurretik, gehitu erregistro-luzapena: MakeCoden, **Luzapenak** eta **datalogger**. Hori gabe, programak errorea ematen du.

```javascript
let erregistratzen = false
let jarduera = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("jarduera")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    erregistratzen = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    erregistratzen = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    erregistratzen = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("jarduera")
})
loops.everyInterval(1000, function () {
    if (erregistratzen) {
        jarduera = -1
        if (miModelo.seDetecta(ClaseML.Geldirik)) {
            jarduera = 0
        } else if (miModelo.seDetecta(ClaseML.Oinez)) {
            jarduera = 1
        } else if (miModelo.seDetecta(ClaseML.Korrika)) {
            jarduera = 2
        }
        datalogger.log(datalogger.createCV("jarduera", jarduera))
    }
})
```

- **A** botoiak apuntatzen hasten du, **B** botoiak gelditzen du eta **A+B** konbinazioak datuak ezabatzen ditu. Taulan, 0 geldirik da, 1 oinez, 2 korrika eta -1 «ez dakit».
- Programa kargatzeak plakan zeuden errenkadak ezabatzen ditu: deskargatu aurretik entrenatzeko erabili zenuen CSVa.

## Datuak aztertu

1. Konektatu plaka, ireki **MY_DATA.HTM** **MICROBIT** unitatean eta deskargatu CSVa.
2. Ireki kalkulu-orri batean. Jarduerak B zutabean badaude, `=CONTAR.SI(B:B;1)` formulak oinezko segundoak ematen ditu.
3. Marraztu jardueraren grafiko bat denboran zehar.

## Egiaztapena

Jarraitu plan bat kronometroarekin: 30 segundo geldirik, 60 oinez eta 30 korrika. Alderatu taulako segundoak planarekin.

## Pentsatzeko

- Zein segundo agertzen dira «ez dakit» gisa? Bat datoz jarduera-aldaketekin?
- Nori balioko liokete datu hauek? Nork ikusi ahal izan beharko lituzke?

## Haratago joateko

- Erregistratu atezain bat eta erdilari bat partida batean, haien baimenarekin, eta alderatu haien grafikoak.
- Gehitu kirol bateko klase bat, **Jaurti** adibidez.
