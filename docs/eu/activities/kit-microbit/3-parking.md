# micro:bit kita 3. Hobeto aparkatu

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-microbit/3-aparcar.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 2-4 · **Iraupena:** 50 minutuko 2 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** ultrasoinuak · **Irteerak:** semaforoa eta burrunbagailua

Laguntzaileak ez du autoa zer distantziatara dagoen bakarrik begiratzen, nola mugitzen den ere bai. Kitaren 9. egoeraren jarraipena da, *Aparcar con el oído*, zenbat eta hurbilago egon orduan eta azkarrago txistu egiten duena.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

Itsatsi sentsorea «horman», autoarena egiten duen zapata-kutxa baten altueran. Markatu lurrean 20, 100 eta 200 cm.

| Klasea | Nola grabatu |
| --- | --- |
| **Geldirik** | Autoa geldirik. Txanda bat 20 cm-ra, beste bat 100era eta beste bat 200era |
| **Poliki dator** | 200etik 50 cm-ra 10 segundotan |
| **Azkar dator** | 200etik 20 cm-ra 3 segundotan. Gelditu grabazioa iristean eta errepikatu 10 aldiz |
| **Badoa** | 20tik 200 cm-ra, batzuetan poliki eta besteetan azkar |

- Hasi autoa mugitzen **A** sakatu aurretik. Iristean, sakatu **A** berriro gelditzeko: autoa geldirik duen errenkada bat okerreko klasean egongo litzateke.
- Autoa geldirik dagoela ia errenkada guztiak berdinak dira. Mugitu zentimetro batzuk txanda batetik bestera.
- Eduki kutxa aurrez aurre: okertzen bada, oihartzuna galtzen da eta sentsoreak 400 markatzen du.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Geldirik, function () {
    if (miModelo.valorDe(MedidaML.EcoMedia) < 30) {
        salidasML.semaforo(LuzML.Verde)
        basic.showIcon(IconNames.Yes)
    } else {
        salidasML.semaforo(LuzML.Ninguna)
        basic.clearScreen()
    }
})
miModelo.alEmpezar(ClaseML.PolikiDator, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.AzkarDator, function () {
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
miModelo.alEmpezar(ClaseML.Badoa, function () {
    salidasML.semaforo(LuzML.Ninguna)
    basic.clearScreen()
})
```

Nahasi bi ideiak: ereduak nola mugitzen den esaten du eta arau batek hurbil dagoen begiratzen du.

## Egiaztapena

Egin 5 aldiz mugimendu bakoitza, nahasian, eta apuntatu erantzuna. Abisuak segundo bat edo bi behar ditu. Zenbat aurreratzen du autoak denbora horretan?

## Eredua ala araua?

Hemen araua aurkari ona da. Probatu `eco_cambio` zutabearekin: oso negatiboa bada, azkar dator. Idatzi mugak eskuz eta alderatu asmatutakoak probako CSV berarekin. Merezi du ereduak?

## Pentsatzeko

- Zer gertatzen da pertsona bat gurutzatzen bada? Eta oihalez estalitako auto batekin?
- Utziko zenioke benetako auto bati eredu honekin bakarrik balaztatzen? Zer gehiago eskatuko zenioke?

## Haratago joateko

- Jaitsi langa bat servoarekin autoa «Azkar dator» klasean dagoenean.
- Grabatu pertsona bat oinez ere eta gehitu klase bat harentzat.
