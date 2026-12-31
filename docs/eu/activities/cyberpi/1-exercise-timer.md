# CyberPi 1. Ariketa-tenporizadorea

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/cyberpi/1-temporizador-ejercicio.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1-2 · **Iraupena:** 50 minutuko 2 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** azelerometroa (plakan)

Plaka eskuan edo besoari lotuta doa, mugitzen ari zaren badaki eta ariketako segundoak zenbatzen ditu.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Ariketa** | Lekuan korrika egin, jauzi irekiak egin eta azkar ibili: txanda bat gauza bakoitzetik |
| **Atsedena** | Zutik, aulki batean eta eskua poliki mugituz: txanda bat gauza bakoitzetik |

Kableak konektatuta egon behar du grabatu bitartean. Utzi laxo, mugitu ordenagailutik hurbil eta beste pertsona batek eutsi diezaiola.

## Blokeekin egindako programa

```text
CyberPi abiaraztean
erabili eredua [eredua.txt fitxategiko testua]
jarri «ariketa» aldagaia 0 balioan
betiko
    neurtu eta erabaki (segundo 1)
    erakutsi erantzuna pantailan
    baldin <klasea [Ariketa] da?> orduan
        gehitu 1 «ariketa» aldagaiari
    erakutsi «ariketa» pantailan
```

## Python programa

```python
ariketa = 0


def al_empezar(clase):
    if clase == "Ariketa":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global ariketa
    if clase == "Ariketa":
        ariketa += 1
    cyberpi.console.println("Guztira: %d s" % ariketa)
```

Neurketa bakoitzak segundo bat irauten du, beraz neurketak zenbatzea segundoak zenbatzea da, atzerapen txiki batekin. Kontua 0tik hasten da plaka piztean.

## Egiaztapena

Piztu plaka, egin ariketa 30 segundoz kronometro batekin eta geratu geldirik. Apuntatu guztira eta errepikatu hiru aldiz. Zenbat urruntzen da 30etik?

## Pentsatzeko

- Ereduaren fitxan, zein galdera egiten du lehenengo zuhaitzak? Idatz zenezake zuk arau hori ikasketa automatikorik gabe?
- Eman plaka beste pertsona bati. Funtzionatzen jarraitzen du?
- Zer gertatzen da kuklilletan jarri eta altxatzen bazara eta grabatu ez baduzu?

## Haratago joateko

- Bereizi «Oinez» eta «Saltoka» bi klasetan eta zenbatu bakoitza.
- Piztu argiak gorriz 60 segundotik pasatzean.
