# micro:bit kita 1. Abisatzen duen loreontzia

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-microbit/1-maceta.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-3 · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** lurraren hezetasuna eta LDR argia · **Irteera:** semaforoa

Loreontziak lurra eta argia aldi berean begiratzen ditu eta semaforoarekin abisatzen du. Kitaren 6. egoeraren jarraipena da, *La maceta inteligente*, atalase batekin noiz ureztatu erabakitzen duena.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

Prestatu lurrez betetako hiru edalontzi: lehorra, hezea eta oso bustia. Horrela ez da egunik itxaron behar. Eguzkirako, erabili linterna bat edo leihoa.

| Klasea | Nola grabatu |
| --- | --- |
| **Ondo** | Lur hezea edo oso bustia, gelako argiarekin. Txanda bat itzalean |
| **Ura behar du** | Lur lehorra. Txanda bat gelako argiarekin, beste bat itzalean eta beste bat linternarekin |
| **Eguzki gehiegi** | Lur hezea eta linterna edo eguzkia LDRaren gainean, hurbilago eta urrunago |

- Atera eta sartu berriro sentsorea txanda batetik bestera, kableen zatia busti gabe. Dena geldirik dagoela, errenkadak berdinak ateratzen dira eta baztertu egiten dira.
- Begiratu grafikoan zenbakia igo edo jaitsi egiten den lurra bustitzean. Moduluaren araberakoa da.
- Garbitu eta lehortu sentsorea amaitzean: hondatu egiten da lur bustian uzten bada.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Ondo, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.UraBeharDu, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.EguzkiGehiegi, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

**aldatu klasea 3 neurketa berdinen ondoren** blokearekin, igarotzen den itzal batek ez du abisua aldatzen.

## Egiaztapena

Prestatu 12 egoera nahasian: 4 klase bakoitzetik, beste lur batekin edo beste landare batekin. Apuntatu espero zenuena eta semaforoak dioena.

## Eredua ala araua?

Idatzi arauak bi atalaserekin: bat lurrerako eta bestea argirako. Alderatu zuhaitzaren galderekin. Zer esan behar du loreontziak lur lehorrarekin eta eguzki askorekin? Fitxan guk erabaki dugu. Non dago idatzita ereduan?

## Pentsatzeko

- Balio du eredu berak kaktus baterako?
- Nork erabaki du zer den eguzki «gehiegi», ereduak ala errenkadak grabatu zituenak?

## Haratago joateko

- Erabili servoa kartoizko eguzkitako bat biratzeko «Eguzki gehiegi» klasearekin.
- Begiratu fitxan zein sentsorek duen pisu handiena eta probatu bestea kentzen.
