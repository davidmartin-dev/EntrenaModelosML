# CyberPi 2. Kutxa zaindua

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/cyberpi/2-caja-vigilada.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-3 · **Iraupena:** 50 minutuko 2 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** distantzia eta argia

Sentsoreak tapa duen kutxa baten barruan doaz eta plaka, kanpoan. Kutxa itxita edo irekita dagoen edo norbaitek eskua sartu duen badaki, eta zenbat aldiz ireki duten zenbatzen du.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

Itsatsi bi sentsoreak kutxaren hondoan, taparantz begira, eta atera kablea zulo batetik.

| Klasea | Nola grabatu |
| --- | --- |
| **Itxita** | Tapa jarrita. Txanda bat gelako argia piztuta, beste bat itzalita eta beste bat barruan objektu txiki batekin |
| **Irekita** | Taparik gabe. Txanda bat leihoaren ondoan, beste bat urrun eta beste bat pertsiana jaitsita |
| **Eskua barruan** | Eskua sartzen eta hainbat altueratan mugitzen, sentsoreak ukitu gabe |

Tapa jarrita balioak ia ez dira aldatzen eta errenkada asko berdinak izango dira. Mugitu pixka bat tapa edo kutxa errenkada batetik bestera.

## Blokeekin egindako programa

```text
CyberPi abiaraztean
erabili eredua [eredua.txt fitxategiko testua]
jarri «aldiz» aldagaia 0 balioan
betiko
    neurtu eta erabaki (segundo 1)
    erakutsi erantzuna pantailan
    baldin <[Eskua barruan] hasi berri da?> orduan
        piztu argiak gorriz
        gehitu 1 «aldiz» aldagaiari
    baldin <klasea [Itxita] da?> orduan
        itzali argiak
    erakutsi «aldiz» pantailan
```

## Python programa

```python
aldiz = 0


def al_empezar(clase):
    global aldiz
    if clase == "Eskua barruan":
        aldiz += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Irekita":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Eskuak: %d" % aldiz)
```

`al_empezar` eta **… hasi berri da?** klasez aldatzean bakarrik exekutatzen dira. Horregatik, barruan hamar segundo dagoen esku bat behin zenbatzen da.

## Egiaztapena

Idatzi zerrenda nahasi bat egoera bakoitza 5 aldiz jarrita. Pertsona batek irakurtzen du, beste batek egiten du eta beste batek plakak dioena apuntatzen du. Gero, aldatu kutxa lekuz eta errepikatu.

## Pentsatzeko

- Nahikoa izango litzateke sentsore bakar batekin? Entrenatu beste proiektu bat argiarekin bakarrik eta alderatu asmatutakoak.
- Zer gertatzen da gauez, argia itzalita? Grabatu al zenuen?
- Zein kasutan izango litzateke bidegabea norbait horrela zaintzea, abisatu gabe?

## Haratago joateko

- Gehitu «Kutxa hutsik» klasea objektua eraman duten abisatzeko.
- Erakutsi pantailan neurtutako distantzia: `valores["distancia"]` edo **[distantzia] neurtutako balioa**.
