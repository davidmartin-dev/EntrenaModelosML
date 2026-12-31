# CyberPi 3. Landarea ureztatu behar dut?

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/cyberpi/3-riego.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 2-4 · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** lurzoruaren hezetasuna eta argia

Plakak lurra eta argia begiratzen ditu eta ureztatu behar den aholkatzen du. Lurra lehor badago baina eguzki asko ematen badu, hobe da jaitsi arte itxarotea, uraren zati bat lurrundu egiten delako.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

Prestatu bi loreontzi, bat lur lehorrarekin eta bestea ureztatu berria, eta eguzkiarena egingo duen lanpara bat. Sartu sentsorearen hankak bakarrik lurrean: zati elektronikoa ezin da busti.

| Klasea | Nola grabatu |
| --- | --- |
| **Ureztatu** | Lur lehorra eta argi gutxi. Txanda bat loreontziaren gune bakoitzean |
| **Itxaron** | Lur lehorra eta lanpara argi-sentsoretik hurbil, hainbat distantziatan |
| **Ez ureztatu** | Lur hezea, txanda batzuk lanpararekin eta beste batzuk hura gabe |

Atera sentsorea eta sartu berriro txanda batetik bestera. Tarteko balioak izateko, bota ur pixka bat loreontzi lehorrean eta grabatu beste txanda bat: taldeak erabakitzen du oraindik ureztatu behar den.

## Blokeekin egindako programa

```text
CyberPi abiaraztean
erabili eredua [eredua.txt fitxategiko testua]
gutxieneko segurtasuna [70] %
betiko
    neurtu eta erabaki (segundo 1)
    erakutsi erantzuna pantailan
    baldin <klasea [Ureztatu] da?> orduan
        piztu argiak urdinez
    bestela
        itzali argiak
```

## Python programa

Aldatu `SEGURIDAD = 60` ere, eta jarri `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Ureztatu":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Itxaron":
        cyberpi.led.on(120, 90, 0)
    elif clase == "Ez ureztatu":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Lurra: %d" % valores["suelo"])
```

## Egiaztapena

Probatu grabatzean erabili ez duzun loreontzi batekin. Plaka begiratu aurretik, taldeko pertsona bakoitzak ureztatuko lukeen esaten du. Bat zatozte zuen artean? Eta plakarekin?

## Pentsatzeko

- Marraztu ereduaren zuhaitza. Lurrari buruz ala argiari buruz galdetzen du lehenengo? Zergatik?
- Ereduak zuen irizpidea ikasi du. Zer gertatuko litzateke landareei buruz ez dakien norbaitek grabatu izan balu?
- Kaktus batek eta iratze batek ez dute gauza bera behar. Eredu berak balio du?

## Haratago joateko

- Gehitu tenperaturaren eta airearen sentsorea (Humiture) eta grabatu egun desberdinetan.
- Utzi plaka bateria batekin eta apuntatu astebetez aholkatzen duena.
