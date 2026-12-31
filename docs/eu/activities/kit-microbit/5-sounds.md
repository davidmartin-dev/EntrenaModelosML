# micro:bit kita 5. Gelako soinuak

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-microbit/5-sonidos.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 3tik Batxilergora · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 3koak · **Sentsoreak:** plakaren mikrofonoa, tonuka · **Irteera:** led-zerrenda (aukerakoa)

Txaloekin pizten eta itzaltzen den lanpara bat, gelako zaratarekin nahasten ez dena.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak) eta [Soinuak ezagutu](../../microbit-kit.md#soinuak-ezagutzea).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Txaloa** | Txaloak jarraian, segundoko bat gutxienez. Txanda bat hurbil, beste bat bi metrora eta beste bat beste pertsona batekin |
| **Txistua** | Putz egin gelditu gabe, arnasa hartzeko etenaldi laburrekin. Flauta batek balio du |
| **Ahotsa** | Normal hitz egin. Ahots desberdin bat txanda bakoitzean |
| **Isiltasuna** | Hitz egin gabe, gelako hondo-zaratarekin |
| **Gelako zarata** | Aulkiak mugitu, motxila ireki, ibili eta hainbat pertsona urrun hizketan |

Txandakatu beste taldeekin grabatzeko: mikrofonoak gela osoa entzuten du.

## Programa

```javascript
let piztuta = false
function lampara() {
    if (piztuta) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Txaloa, function () {
    piztuta = !(piztuta)
    lampara()
})
miModelo.alEmpezar(ClaseML.Txistua, function () {
    piztuta = false
    lampara()
})
```

Programak ez du txisturik egiten eta ez du servoa mugitzen: mikrofonoak entzungo lituzke.

## Egiaztapena

1. Egin 20 aldiz soinu bakoitza, nahasian, eta begiratu irakurgailuan plakak erantzuten duena. Itxaron bi segundo batetik bestera.
2. Utzi plaka hamar minutuz gela lanean dagoela. Zenbat aldiz pizten da bere kabuz?

## Eredua ala araua?

Betiko txalo-etengailu batek soinua indartsua den bakarrik begiratzen du. Zer gertatzen zaio liburu bat erortzean? Begiratu grafikoan zein banda igotzen diren txistuarekin eta ahotsarekin.

## Pentsatzeko

- «Gelako zarata» klasea kentzen baduzu eta berriro entrenatzen baduzu, zer erantzuten du plakak norbaitek aulki bat arrastatzean?
- Plakak ez du esaten dena gordetzen. Nola erakutsiko zenioke fidatzen ez den norbaiti?

## Haratago joateko

- Igo gutxieneko segurtasuna 80ra. Gutxiago huts egiten du? Gutxiago erantzuten du?
- Alderatu txalo hauek [argi-etengailuarenekin](../microbit/4-light-switch.md), eskumuturreko azelerometroa erabiltzen baitu.
