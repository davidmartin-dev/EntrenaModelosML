# 4. jarduera. Zer egiten ari naiz? Mugimendu-detektagailu bat

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../actividades/04-movimientos-sensores.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 3-4, Batxilergoa eta LH · **Iraupena:** 50 minutuko 3 saio · **Taldekatzea:** 3 laguneko taldeak · **Proiektu mota:** zenbakiak (sentsoreak)

Talde bakoitzak azelerometro batekin neurtzen du pertsona bat nola mugitzen den (geldirik, oinez, korrika edo saltoka), hori ezagutzen duen erabaki-zuhaitz bat entrenatzen du eta plakara eramaten du; plakak zuzenean esaten du zein mugimendu ikusten ari den. Irudiekin edo soinuekin ez bezala, hemen datuak **ikasleek beraiek neurtzea erabakitzen dituzten zenbakiak** dira: segundo bakoitzetik zer laburbildu problemaren zati bat da.

## Helburuak

- Eredu batek neurketetatik ikasten duela eta zer neurtu aukeratzeak (*zutabeak*) algoritmoak adina garrantzi duela ulertzea.
- Erabaki-zuhaitz bat irakurtzea: urrats bakoitzean zer galdetzen duen eta zergatik.
- Zutabe bakoitzaren garrantzia fisikoki gertatzen denarekin lotzea.
- Eredu bat mikrokontrolagailu batera eramatea eta benetako datuekin probatzea.

## Prestaketa

- **Zenbakiak (sentsoreak)** motako proiektu bat talde bakoitzeko.
- Talde bakoitzeko: **MicroPython** duen **ESP32** plaka bat (edo Raspberry Pi Pico), **MPU6050** azelerometroa, kableak, USB kable bat eta USB bateria bat edo kable luze bat. [Thonny](https://thonny.org) duen ordenagailu bat.
- Neurketa-programa: [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Segundo bakoitzean 5 zenbakiko errenkada bat idazten du: ardatz bakoitzaren batez bestekoa (`media_x`, `media_y`, `media_z`), azelerazioa zenbat aldatzen den (`variacion`) eta haren baliorik handiena (`pico`).
- **Plakarik gabe:** [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) multzoak klase bakoitzeko 40 errenkada ditu, zutabe berekin. Datu **simulatuak** dira: 1. eta 2. saioak egiteko balio dute, baina ez benetako mugimenduei buruzko ondorioak ateratzeko. Lau `.csv` fitxategiak editorera arrastatuz inportatzen dira, bat klase bakoitzera.

MPU6050-ren konexioak: VCC 3V3-ra, GND GND-ra, SDA ESP32-ren 21. pinera eta SCL 22.era (Pico-n, SDA GP0-ra eta SCL GP1-era, `medir.py`-ko `I2C_BUS` lerroa aldatuz).

Proiekturako jarraibideak (kopiatu eta itsatsi):

```markdown
## Erronka: zer egiten ari naiz?

Sortu lau klase: **geldirik**, **oinez**, **korrika** eta **saltoka**.

1. Lotu plaka gerrira, beti berdin (posizio eta orientazio bera).
2. Thonny-n `medir.py` erabiliz, neurtu **mugimendu bakoitzeko gutxienez 30 segundo**. Segundo bakoitza errenkada bat da.
3. Itsatsi errenkadak beren klasean. Kontsolako lehen lerroa zutabeen izenak dira: jarri *Aldatu zutabeen izenak* aukerarekin.
4. Entrenatu *Erabaki-zuhaitza* erabiliz eta begiratu zuhaitza ereduaren fitxan. Apuntatu zer galdetzen duen lehenik.
5. Deskargatu **MicroPython**erako eta egin plakak zuzenean esan dezan zer egiten ari zaren.
```

## 1. saioa: neurtu

1. **(10 min) Hasiera.** Galdetu: nola daki kirol-erloju batek korrika ari zarela? Marraztu arbelean azelerometro batek zutik neurtuko lukeena (grabitatea, 9,8 m/s², beherantz) eta salto egitean neurtuko lukeena (gorabehera handiak). Aurkeztu bost zutabeak: ez da neurketa bakoitza gordetzen, **segundo bakoitzaren laburpena** baizik.
2. **(10 min) Muntaketa.** Talde bakoitzak MPU6050 konektatzen du, `medir.py` Thonny-n irekitzen du eta plaka mahai gainean geldirik dagoela exekutatzen du. `media_z` 9,8tik gertu atera behar da (edo -9,8tik, sentsorea nola dagoen) eta `variacion` txikia.
3. **(20 min) Neurtu.** Taldeko pertsona batek plaka gerrian lotuta darama; beste batek Thonny kontrolatzen du; hirugarrenak zer eta noiz neurtzen den apuntatzen du. Mugimendu bakoitzerako: exekutatu, 30-40 segundoz mugitu, gelditu, errenkadak kopiatu eta beren klasean itsatsi. Baztertu lehen eta azken errenkadak, oraindik mugitzen ez zenekoak.
4. **(10 min) Lehen begirada.** Editorean, alderatu *geldirik* eta *saltoka* klaseetako errenkadak. Zein zutabe aldatzen da gehien? Idatzi iragarpen bat: «ereduak batez ere zutabe hau erabiliko du:...».

## 2. saioa: entrenatu eta ulertu

1. **(10 min) Entrenatu.** **2. Sortu eredua** atalean, *Erabaki-zuhaitza* erabiliz. Segundo bat behar du. Ireki fitxa.
2. **(15 min) Zuhaitza irakurri.** Fitxak zuhaitza marrazten du: kutxa bakoitza honelako galdera bat da: «variacion ≤ 1,2?». Egin bidea klase bakoitzeko errenkada batekin. Galderak:
   - Zer galdetzen du lehenik? Bat al dator zuen iragarpenarekin?
   - Zer dio **zutabe bakoitzaren garrantziak**? Ba al dago % 0 duenik? Zergatik ez du laguntzen?
3. **(10 min) Algoritmoak alderatu.** Entrenatu *Ausazko basoa* eta *Auzokide hurbilenak* ere. Alderatu asmatzeak eta nahasmen-matrizea. Zein bi mugimendu nahasten dira gehien? Zentzurik al du fisikoki?
4. **(15 min) Probatu.** **3. Probak** atalean, idatzi asmatutako errenkadak: zer behar da ereduak *korrika* esan dezan? Probatu plakarekin berriro neurtutako errenkadak ere (hainbat lerrorekin bakoitza probatzen da).

## 3. saioa: detektagailua plakan

1. **(15 min) Deskargatu.** **4. Deskargak → MicroPython** atalean, deskargatu .zip-a eta jarraitu **Jarraibideak**: kopiatu plakara, Thonny-rekin, ereduaren modulua eta `main.py`. Kopiatu `medir.py` ere.
2. **(10 min) Sentsoreak zuzenean.** `main.py` fitxategian, aldatu `leer_sensores = None` lerroa eta jarri:

   ```python
   from medir import leer_sensores
   ```

   Horrela `main.py`-k datuak neurtu zituen funtzio bera erabiltzen du: errenkadak berdin kalkulatzen dira ikastean eta ezagutzean. Exekutatu `main.py`: segundo bakoitzean mugimendua eta haren konfiantza idazten ditu.
3. **(15 min) Proban jarri.** Plaka gerrian dela (eta USB bateriarekin, baldin badago), talde bakoitzak lau mugimenduak eta neurtu ez dituen beste batzuk probatzen ditu: eskailerak igo, eseri, dantza egin. Zer dio? Zein konfiantzarekin?
4. **(10 min) Bateratze-lana.**
   - Plaka alderantziz edo poltsikoan jartzen baduzue, asmatzen jarraitzen al du? Zergatik?
   - Talde baten ereduak beste talde bateko pertsonarekin funtzionatzen al du?
   - Zein zutabe gehituko zenukete *eskailerak igo* eta *oinez* bereizteko?
   - Kirol-erloju batek gauza bera egiten du. Zuri buruzko zein datu gordetzen ari da?

## Haratago joateko

- Klase berri bat (*eskailerak*, *bizikleta*) gehitzea eta neurtzea.
- Laburpena aldatzea: segundo 1 beharrean 2 neurtzea (`MEDIDAS = 100`), edo zutabe bat gehitzea (adibidez, baliorik txikiena). Dena berriro neurtu behar da, zutabeak aldatzen direlako.
- Ezagututako mugimenduaren arabera LED bat piztea edo serbo bat mugitzea.
- MicroPython-en ordez Arduinorekin: **ESP32-S3** helmugak, «Plakaren sentsoreak» sarrerarekin, `sensores.h` sortzen du, kalkulu berarekin osatzeko `leerSensores()` funtzio batekin.

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Datuak | 4 klase, 30 errenkada edo gehiagorekin, beti berdin neurtuta | Errenkada gutxi edo plaka posizio desberdinetan |
| Ulermena | Zuhaitzaren galderak eta zutabeen garrantzia azaltzen ditu | Asmatze-ehunekoa irakurtzen du interpretatu gabe |
| Alderaketa | Algoritmoak nahasmen-matrizearekin alderatzen ditu | Algoritmo bakarra probatzen du |
| Plaka | Detektagailuak zuzenean funtzionatzen du plakarekin | Webean bakarrik probatzen du |
| Hausnarketa | Akatsak fisikarekin eta neurtzeko moduarekin lotzen ditu | Ez ditu akatsak azaltzen |
