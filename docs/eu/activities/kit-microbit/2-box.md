# micro:bit kita 2. Nork ukitzen duen nabaritzen duen kutxa

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-microbit/2-caja.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-3 · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** plakaren azelerometroa, bibrazioa eta LDR argia · **Irteerak:** semaforoa eta burrunbagailua

Kutxak mugitzen, kolpatzen edo irekitzen duten bereizten du, eta alarma behar denean bakarrik jotzen du. Kitaren 5. egoeraren jarraipena da, *Sistema de alarma para una caja secreta*, iman batekin eta Reed sentsore batekin abisatzen duena.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

Erabili tapa duen kutxa opaku bat. Barruan doaz plaka bere pilekin, bibrazio-sentsorea hondoan itsatsita eta LDRa taparantz begira. Semaforoa zulo batetik ateratzen da.

| Klasea | Nola grabatu |
| --- | --- |
| **Atsedenean** | Itxita eta geldirik. Txanda bat norbait hurbil ibiltzen edo mahaian bermatzen dela |
| **Mugitzen dute** | Itxita eta eskuan: altxatu, biratu eta leku batetik bestera eraman gelditu gabe |
| **Kolpatzen dute** | Itxita, hatz-koskoen kolpe leunekin, bat edo gehiago segundoko |
| **Irekita** | Tapa kenduta. Txanda bat argi askorekin, beste bat gutxirekin eta beste bat eskua sartuz |

Grabatu irakurgailutik, kablea zulo batetik pasatuta: kutxa itxita dagoela ez da botoietara iristen.

## Programa

```javascript
let aldiz = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Atsedenean, function () {
    basic.showNumber(aldiz)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.MugitzenDute, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.KolpatzenDute, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Irekita, function () {
    aldiz += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Egiaztapena

Taldeko pertsona batek 12 ekintza egiten ditu nahasian eta besteek, begiratu gabe, zer egin duen esaten dute semaforoagatik eta txistuengatik. Gero, utzi hamar minutuz mahai batean jendea lanean dagoela: zenbat alarma faltsu ematen ditu?

## Eredua ala araua?

Irekita dagoen jakiteko nahikoa da sentsore bat eta «baldin... orduan» bat. Eta kolpe bat mugimendu batetik bereizteko? Begiratu bi klaseak grafikoan eta saiatu araua idazten.

## Pentsatzeko

- Zer gertatzen da norbaitek ilunpetan irekitzen badu?
- Zer da okerragoa kutxa honetan, alarma faltsu bat ala abisurik gabeko lapurreta bat? Aldatuko zenuke gutxieneko segurtasuna?

## Haratago joateko

- Gehitu Reed sentsorea imana tapan duela. Egiaztatu aurretik grafikoan aldatzen dela: gure probetan ez zuen beti erantzun.
- Mugitu morroilo bat servoarekin kutxa «Atsedenean» dagoenean.
