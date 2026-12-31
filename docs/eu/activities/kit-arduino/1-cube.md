# Arduino kita 1. Bere burua ezagutzen duen kuboa

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-arduino/1-cubo.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-3 · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** azelerometroa

Goian zein aurpegi duen dakien kubo bat, bere zenbakiak adina aldiz txistu egiten duena. Astintzen duten ere nabaritzen du. Kitaren 6. egoeraren jarraipena da, *El cubo inteligente*: inprimatutako kubo berak balio du, edo kartoizko kutxa batek.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

Zenbatu aurpegiak 1etik 6ra eta itsatsi azelerometroa barruan, mugitu gabe. Plaka kanpoan joan daiteke, kable luzearekin.

| Klasea | Nola grabatu |
| --- | --- |
| **Aurpegia 1** | 1a goian. Txanda bat mahaian, beste bat eskuan eta beste bat pixka bat makurtuta |
| **Aurpegia 2** | Berdin, 2a goian |
| **Aurpegia 3** | Berdin, 3a goian |
| **Aurpegia 4** | Berdin, 4a goian |
| **Aurpegia 5** | Berdin, 5a goian |
| **Aurpegia 6** | Berdin, 6a goian |
| **Astindu** | Astindu gelditu gabe 10 segundoetan, norabide guztietan |

Kuboa mahaian geldirik dagoela errenkada asko berdinak dira eta baztertu egiten dira. Horregatik behar dira eskuan egindako txandak. Plakaren memorian 272 errenkada sartzen dira.

Sortu klaseak ordena honetan: horrela matrizeko zenbakia aurpegiarena da.

## Programa

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_ASTINDU);
  if (clase >= CLASE_AURPEGIA_1 && clase <= CLASE_AURPEGIA_6) pitar(clase - CLASE_AURPEGIA_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Egiaztapena

Idatzi zerrenda nahasi bat aurpegi bakoitza 3 aldiz eta «astindu» 3 aldiz jarrita. Pertsona batek irakurtzen du, beste batek kuboa jartzen du eta beste batek erantzuten duena apuntatzen du. Errepikatu grabatu ez duen norbaitekin.

## Eredua ala araua?

Aurpegi bat arau batekin ezagutzen da: gorantz begira dagoen ardatzak 9,8 m/s² inguru markatzen du. Idatzi paperean sei arauak eta alderatu zuhaitzaren galderekin. Zeintzuk dira laburragoak? Orain saiatu «Astindu» klasearekin.

## Pentsatzeko

- Zer erantzuten du kuboak ertz baten gainean bermatuta? Grabatu al zenuten?
- Azelerometroa kuboaren barruan biratzen baduzu, funtzionatzen jarraitzen du? Zergatik?

## Haratago joateko

- Gehitu «Kolpatu» klasea eta begiratu zeinekin nahasten den.
- Egin dado bat: txistu egin dezala «Astindu» klasetik aurpegi batera pasatzean bakarrik.
