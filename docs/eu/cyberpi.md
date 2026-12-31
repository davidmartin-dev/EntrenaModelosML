# CyberPi (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../cyberpi.md) bat ez badator, jatorrizkoa da baliozkoa.

Makeblock-en CyberPi batek bere sentsoreekin neur dezake eta **Zenbakiak (sentsoreak)** motako proiektu baten errenkadak sor ditzake. Plakarekin bakarrik edo moduluen edozein konbinaziorekin balio du: dituzunak aukeratzen dituzu. Plataformak programa prestatzen du eta zuk [mBlock](https://ide.mblock.cc)-ekin kargatzen duzu. Ez da programatu behar. Gero, [entrenatutako eredua plakara eramaten duzu](#eredua-plakara-eramatea).

![«Erregistratu CyberPirekin» leihoa](../img/guia/eu/23-cyberpi.webp)

Chrome edo Edge behar dituzu ordenagailu batean, eta USB kablea, grabatzen ari zaren bitartean konektatuta egon behar duena.

[Prestatutako lau jarduera](activities/cyberpi/README.md) daude: bat plakarekin bakarrik, bi kitetako sentsoreekin eta bat Smart Camerarekin.

## Datuak erregistratzea

1. Sortu proiektuaren klaseak. Programak barruan daramatza: gero aldatzen badituzu, deskargatu berriro.
2. Sakatu plakaren ikonoa, **Erregistratu CyberPirekin**, markatu zure sentsoreak eta idatzi bakoitzetik zenbat dituzun.
3. Deskargatu **programa** (`.mblock`) eta **irakurgailua** (`lector.html`). Irakurgailuak proiektu guztietarako balio du.
4. ide.mblock.cc gunean, ireki `.mblock` fitxategia ordenagailutik eta igo plakara **Igo** moduan.
5. mBlock-en, deskonektatu plaka edo itxi fitxa, kablea kendu gabe.
6. **Grabatu aurretik**, ireki `lector.html` klik bikoitzarekin, sakatu **Konektatu** eta aukeratu ataka. Plaka berrabiaraz daiteke konektatzean, eta orduan zituen errenkadak galtzen ditu.
7. Plakan:

   | Kontrola | Zer egiten duen |
   | --- | --- |
   | **A** | Sentsoreen pantailan orrialdez aldatzen du eta grabatzekora doa. Handik, sentsoreetara itzultzen da |
   | **Joysticka**, gora edo behera | Klasez aldatzen du |
   | **B** | 10 errenkada grabatzen ditu, segundoko bat. Eduki sakatuta gelditzeko |
   | **Joysticka**, eskuinera | Errenkada guztiak berriro bidaltzen ditu, irakurgailuak baten bat falta dela abisatzen badu |

8. Irakurgailuan, sakatu **Gorde CSVa**. Proiektuan, sakatu **Inportatu** eta aukeratu fitxategi hori. Errenkada bakoitza bere klasera doa.

**Egiaztatu sentsoreak grabatu aurretik.** Konektatuta ez dagoen sentsore batek 0 markatzen du, 0 neurtzen duen batek bezala, eta plakak ezin ditu bereizi. Ukitu edo estali eta begiratu balioa aldatzen den. `FALLA` jartzen badu, plaka horrek ezin du sentsorea irakurri: deskargatu programa hura gabe.

**Errepikatutako errenkadak baztertu egiten dira inportatzean.** Ia aldatzen ez diren sentsoreekin (tenperatura, hezetasuna) gutxi gera daitezke. Aldatu egoera pixka bat grabatzen duzun bitartean.

## Zer neurtzen duen sentsore bakoitzak

Errenkada bakoitzak segundo bat laburbiltzen du. Sentsore azkarrak 50 aldiz irakurtzen dira, eta gainerakoek geratzen den denbora banatzen dute.

| Sentsorea | Zutabeak |
| --- | --- |
| Azelerometroa | Ardatz bakoitzeko: batez bestekoa, aldakuntza, minimoa eta maximoa (`acel_x_media`, `acel_x_var`...), m/s²-tan. Eta indar osoa: `acel_fuerza_media` eta `acel_fuerza_var` |
| Giroskopioa | Ardatz bakoitzeko: `giro_x_media` eta `giro_x_var`... |
| Inklinazioa | `cabeceo` eta `balanceo`, gradutan |
| Plakaren argia eta bolumena | `luz_placa`, `volumen_media` eta `volumen_max` (0tik 100era) |
| Distantzia, ultrasoinuak, argia, tenperatura, lurzoruaren hezetasuna, sugarra, graduatzailea | Zutabe bat batez bestekoarekin |
| Humiture | `aire_temp` y `aire_humedad` |
| Gasa (MQ2), imana, presentzia, botoia, ukimena | 1, segundo horretan zerbait gertatu bada |
| Soinua | `sonido_media` y `sonido_max` |
| Joysticka, angelua, kolorea, lerroa, mugimendua eta zientzia-sentsorea | Zutabe bat datu bakoitzeko |
| Smart Camera | Ikasitako kolorea ikusten duen (`cam_visto`), non (`cam_x`, `cam_y`) eta haren tamaina (`cam_ancho`, `cam_alto`). Ez du argazkirik gordetzen |
| mBot2 | Gurpil bakoitzaren abiadura |

Bi modulu berdinekin, bigarrenaren zutabeak `_2` amaiera dute. Gehienez 60 zutabe izan daitezke.

Smart Camerarekin, sentsoreen pantailan jarri aurrean kolore biziko objektu bat eta sakatu **B** ikas dezan.

## Eredua plakara eramatea

Plakak bere sentsoreekin neurtzen du eta bakarrik erantzuten du, ordenagailurik eta internetik gabe. **CyberPi (mBlock)** (`cyberpi_mblock`) modulu esperimentala behar da, administrazioak *Administrazioa > Moduluak* atalean instalatzen duena.

1. Entrenatu zenbakien edozein algoritmorekin. **Erabaki-zuhaitza** eta **Ausazko basoa** dira leku gutxien hartzen dutenak.
2. **4. Deskargak** atalean, bilatu **CyberPi (mBlock)**, aukeratu **Python** eta deskargatu `.mblock` fitxategia. Blokeekin programatzeko, joan [Blokeekin](#blokeekin) atalera.
3. Ireki ide.mblock.cc gunean eta igo plakara **Igo** moduan. Sentsoreek grabatzean erabilitako berak izan behar dute.
4. Segundo bakoitzean, pantailak klasea eta ehunekoak erakusten ditu, eta argiek kolorez aldatzen dute klasearekin. Ehunekoa % 60ra iristen ez bada, `NO LO SE` jartzen du.

Eduki **A** sakatuta sentsoreak zuzenean ikusteko, eta sakatu **A** berriro jarraitzeko. Smart Camerarekin, erakutsi han kolorea **B** botoiarekin.

### Egiten duena aldatzea

Programaren hasieran ikasleek alda dezaketen zatia dago:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] neurtu berri dena da
```

`al_empezar` klasea aldatzean exekutatzen da, eta `en_cada_medida`, segundo bakoitzean. `"?"` «ez dakit» da. Zati horretan errore bat badago, pantailak erakusten du eta programa berriro hasten da bost segundora.

### Blokeekin

Aukeratu **Blokeak** deskargatzean. `.zip` fitxategiak luzapena (`emml_modelo.mext`), eredua testu gisa (`eredua.txt`), adibide-programa bat eta klaseen eta zutabeen izenak dituen LEEME bat dakartza.

1. **Behin Makeblock-eko kontu bakoitzeko:** [ext.mblock.cc](https://ext.mblock.cc) gunean, sakatu **Import data**, aukeratu `emml_modelo.mext` eta sakatu **Preview**. Luzapena bera da eredu guztientzat.
2. Aukeratu CyberPi eta **Igo** modua. Hasieran, jarri **erabili eredua** eta itsatsi barruan `eredua.txt` fitxategiko testu osoa. Blokea oso zabala geratzen da: normala da.
3. **betiko** bloke batean, jarri **neurtu eta erabaki** eta **erakutsi erantzuna pantailan**. Igo plakara.

| Blokea | Zertarako balio duen |
| --- | --- |
| **erabili eredua** | Eredua irakurtzen du eta haren sentsoreek erantzun arte itxaroten du |
| **neurtu eta erabaki** | Segundo bat neurtzen du eta klasea aukeratzen du |
| **ezagututako klasea**, **klasea … da?** | Erantzuna. `?` «ez dakit» da |
| **… hasi berri da?** | Egia klasea aldatzen den neurketan bakarrik |
| **segurtasuna**, **… klasearen ehunekoa** | 0tik 100era |
| **… neurtutako balioa** | Zutabe horrek neurtu duena |
| **gutxieneko segurtasuna** | Gutxiagorekin, erantzuna «ez dakit» da. 60 balioan hasten da |
| **erakutsi erantzuna**, **bidali neurketa kabletik** | Pantailan, edo `lector.html` orrira |

Berriro entrenatzen baduzu, itsatsi testu berria: programaren gainerakoak berdin balio du. Luzapena argitaratuta ez dagoen bitartean, proiektu bakoitzean kargatu behar da eta ez dabil instalatu zen konturik gabe. `adibidea.mblock` ondo irekitzen da **Preview** leihoan. Testuak 24 KB har ditzake gehienez. Zuhaitz batek 1 KB baino gutxiago hartzen du.

### Plataformak bezala erantzuten duela egiaztatzea

Ireki `lector.html`, konektatu plaka eta utzi neurtzen. CSVak plakak aukeratu duen klasea dakar, gutxieneko segurtasuna kontuan hartu gabe. Blokeekin, **bidali neurketa kabletik** behar da. Igo **3. Probak** atalean: ereduak errenkaden % 100 asmatu behar du, «clase» plakaren erantzuna delako.

### Mugak

- Programa osoak 60 KB hartzen ditu gehienez. Sartzen ez bada, deskargak esaten du. Oso nahasita dauden 450 errenkadako eta 50 zuhaitzeko baso batek 50 KB inguru hartzen ditu. **Auzokide hurbilenak** algoritmoak errenkada guztiak gordetzen ditu eta lehena da betetzen.
- Zutabeen izenak edo ordena aldatzen badituzu, ezin da deskargatu.
- Gertatzen dena baino segundo bat edo bi geroago erantzuten du.

## Benetako plaka batean probatu dena

44.01.016 firmwarearekin: kablea, eta distantzia, argia, tenperatura, Humiture, lurzoruaren hezetasuna, sugarra, imana, joysticka, graduatzailea eta MQ2 moduluak. Gainerakoak Makeblock-en dokumentazioak dioen bezala irakurtzen dira, baina probatu gabe daude. Eredua duen Python programa ere plakan probatuta dago. Blokeak ere bai, webeko mBlock-en.
