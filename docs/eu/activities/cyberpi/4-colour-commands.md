# CyberPi 4. Aginduak koloretako objektu batekin

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/cyberpi/4-ordenes-color.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 3tik Batxilergora · **Iraupena:** 50 minutuko 3 saio · **Taldeak:** 2 edo 3koak · **Sentsoreak:** Smart Camera

Kamerak kolore biziko objektu bat jarraitzen du eta plakak non jartzen duzun ulertzen du: ezkerrean, eskuinean edo hurbil. Ezer ukitu gabe aginduak emateko balio du.

> **Benetako kamera batekin probatu gabe.** Probatu klasera eraman aurretik.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak).

## Klaseak eta grabazioa

Kamerak ez du irudia bidaltzen. Kolorea ikusten duen (`cam_visto`), non (`cam_x`, `cam_y`) eta haren tamaina (`cam_ancho`, `cam_alto`) bakarrik esaten du. Horrekin nahikoa da jarduera honetarako eta ez da inoren argazkirik gordetzen.

Grabatu aurretik, sentsoreen pantailan, jarri objektua kameraren aurrean eta sakatu **B** kolorea ikas dezan. Erabili beti objektu bera eta utzi kamera finko.

| Klasea | Nola grabatu |
| --- | --- |
| **Ezkerra** | Objektua irudiaren ezkerrean, hainbat altuera eta distantziatan |
| **Eskuina** | Gauza bera, eskuinean |
| **Hurbil** | Objektua erdian eta kameratik oso hurbil |
| **Ezer ez** | Objekturik gabe, eta objektua erdian baina urrun |

## Python programa

Fitxa honetan erabili Python: sentsoreen pantailak kolorea berriro erakusteko aukera ematen du. Eduki **A** sakatuta agertu arte, sakatu **B** objektua aurrean dela eta irten **A** botoiarekin.

```python
def al_empezar(clase):
    if clase == "Ezkerra":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Eskuina":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Hurbil":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Egiaztapena

Egin 5 aldiz agindu bakoitza, nahasian. Errepikatu beste argi batekin eta beste hondo batekin. Zerk huts egiten du lehenago, ereduak ala kamerak? Begiratu `cam_visto` sentsoreen pantailan jakiteko.

## Pentsatzeko

- Idatz zenitzake arauak eskuz `cam_x` erabiliz? Zer irabazten da eredu bat entrenatuta?
- Norbaitek kolore bereko elastiko bat badarama, zer gertatzen da?
- Kamera honek ez du txakur bat katu batetik bereizten. Zein datu beharko lirateke horretarako?

## Haratago joateko

- mBot2 batekin, egin agindu bakoitzak gurpilak mugi ditzala. Jarri robota kutxa baten gainean lehenengo aldian, eror ez dadin.
- Gehitu «Gora» eta «Behera».
