# micro:bit 4. Argi-etengailua

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/microbit/4-interruptor-luz.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 2-4 · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** azelerometroa eta mikrofonoa

Plaka eskumuturrean dela, txalo batzuek argia pizten dute eta agur batek itzali. Micro:bit Fundazioaren [AI light switch](https://microbit.org/projects/make-it-code-it/ai-light-switch/) jardueratik egokitua. Jatorrizkoak azelerometroa bakarrik erabiltzen du: hemen mikrofonoa gehitzen da, txaloak entzun ere egiten direlako.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Txaloa** | Txaloak jarraian 10 segundoetan, txanda batzuk indartsu eta beste batzuk ahul |
| **Agurra** | Eskua alde batetik bestera astindu gelditu gabe |
| **Geldirik** | Eskua geldirik, gorantz eta beherantz. Grabatu txanda bat jendea hurbil hizketan dagoela |

Plaka eskumuturrean, erloju bat bezala. Errenkada bakoitzak segundo bat laburbiltzen du: segundo horretan txalorik ez badago, errenkada gaizki dago. Horregatik errepikatu behar da keinua grabatu bitartean eta erabiltzean ere bai.

## Plaka bakarreko programa

Plakaren pantaila bera da argia.

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Txaloa, function () {
    basic.showLeds(`
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        # # # # #
        `)
})
miModelo.alEmpezar(ClaseML.Agurra, function () {
    basic.clearScreen()
})
```

## Bi plakako programa

Eskumuturreko plakak keinua ezagutzen du eta irratiz bidaltzen du. Aukeratu irrati-talde desberdin bat bikote bakoitzarentzat.

```javascript
radio.setGroup(52)
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Txaloa, function () {
    basic.showIcon(IconNames.Yes)
    radio.sendString("piztu")
})
miModelo.alEmpezar(ClaseML.Agurra, function () {
    basic.showIcon(IconNames.No)
    radio.sendString("itzali")
})
miModelo.alEmpezar(ClaseML.Geldirik, function () {
    basic.clearScreen()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

Beste plaka lanpara da. Haren programa MakeCodeko proiektu berri batean doa, eredurik gabe:

```javascript receptora
radio.setGroup(52)
radio.onReceivedString(function (receivedString) {
    if (receivedString == "piztu") {
        basic.showLeds(`
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            # # # # #
            `)
    } else if (receivedString == "itzali") {
        basic.clearScreen()
    }
})
```

## Egiaztapena

Egin 10 aldiz keinu bakoitza, nahasian, eta apuntatu argiak behar duena egiten duen. Gero, erabili plaka 2 minutuz bizimodu normala eginez. Zenbat aldiz pizten da bere kabuz?

## Pentsatzeko

- Hormako etengailu batek beti asmatzen du. Norentzat izan daiteke hau hobea?
- Zein zutabe erabiltzen ditu gehien ereduak, mugimenduarenak ala soinuarenak? Begiratu haien garrantzia fitxan.
- Zer gertatzen da alboan dagoen beste pertsona batek txalo egiten badu?

## Haratago joateko

- Entrenatu beste proiektu bat azelerometroarekin bakarrik eta alderatu asmatutakoak.
- Gehitu distira erdira jaisten duen keinu bat.
- Deskargatu [aktibazio-hitza](../../microbit.md#aktibazio-hitza) duen proiektua eta piztu argia «música» esatean. Zeinek huts egiten du gutxiago, hitzak ala txaloak?
