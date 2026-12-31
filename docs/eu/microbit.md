# Datuak micro:bit V2-rekin erregistratzea (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../microbit.md) bat ez badator, jatorrizkoa da baliozkoa.

micro:bit V2 batek bere sentsoreekin neur dezake eta **Zenbakiak (sentsoreak)** motako proiektu baten errenkadak sor ditzake. Plataformak plakaren programa prestatzen du eta zuk [MakeCode](https://makecode.microbit.org)-rekin kargatzen duzu. Ez da programatu behar.

![«Erregistratu micro:bitekin» leihoa](../img/guia/eu/21-microbit-una-placa.webp)

## Plaka batekin

1. Sortu proiektuaren klaseak (adibidez, *Geldirik*, *Oinez* eta *Saltoka*). Programak barruan daramatza: gero aldatzen badituzu, deskargatu berriro.
2. Sakatu plakaren ikonoa, **Erregistratu micro:bitekin**, aukeratu sentsoreak eta sakatu **Deskargatu programa**.
3. makecode.microbit.org gunean, sakatu **Inportatu**, **Inportatu fitxategia** eta aukeratu `.mkcd` fitxategia. Gero kargatu programa plakan **Deskargatu** botoiarekin.
4. Plakan:

   | Botoia | Zer egiten duen |
   | --- | --- |
   | **B** | Klasez aldatzen du. Pantailak haren zenbakia erakusten du |
   | **A** | 10 errenkada grabatzen ditu, segundoko bat. Grabatzen ari bada, gelditu egiten da |
   | **A+B**, bi aldiz jarraian | Gordetako guztia ezabatzen du. Lehen aldian «?» erakusten du |

   Izkinako LEDak keinu egiten du errenkada bakoitzarekin. Onarpen-markak amaitu duela adierazten du, eta buruhezurrak memoria beteta dagoela.
5. Deskonektatu plaka eta konektatu berriro. **MICROBIT** unitatean, ireki **MY_DATA.HTM** eta deskargatu CSVa.
6. Proiektuan, sakatu **Inportatu** eta aukeratu CSVa. Errenkada bakoitza bere klasera doa.

**Deskargatu CSVa beste programa bat kargatu aurretik:** programa bat kargatzean gordetako datuak ezabatzen dira.

## Bi plakarekin

Plaka batek neurtzen du eta besteak, ordenagailura konektatuta, gordetzen du. Neurtzen duena arropan edo objektu batean joan daiteke, eta haren botoiak libre geratzen dira sentsore gisa erabiltzeko.

1. Aukeratu **Bi plaka** eta irrati-talde desberdin bat gelako bikote bakoitzarentzat.
2. Deskargatu bi programak eta kargatu bakoitza bere plakan.
3. Grabatu gordetzen duen plakaren botoiekin. Haren pantailako gurutze batek bestetik ezer iristen ez dela adierazten du.
4. Deskargatu gordetzen duen plakaren CSVa, aurreko kasuan bezala. Errenkadak USB bidez ere ateratzen dira: MakeCode-n, **Erakutsi gailuaren datuak** eta testu gordina gordetzeko botoia. `.txt` fitxategi hori ere inporta daiteke.

![Bi micro:bit-ekin irratiz erregistratzea](../img/guia/eu/22-microbit-dos-placas.webp)

## Zer neurtzen duen sentsore bakoitzak

Errenkada bakoitzak segundo bat laburbiltzen du 50 irakurketarekin, zenbaki osoetan.

| Sentsorea | Zutabeak |
| --- | --- |
| Azelerometroa | Ardatz bakoitzeko: batez bestekoa, aldakuntza, minimoa eta maximoa (`media_x`, `var_x`, `min_x`, `max_x`...). Eta indar osoa: `fuerza_media` eta `fuerza_var`. g-ren milarenetan: geldirik dagoen plakak 1000 inguruko indarra markatzen du |
| Mikrofonoa | `sonido_media` eta `sonido_max` (bolumena, 0tik 255era) eta `golpes` (bolumena bat-batean zenbat aldiz igotzen den). Ez ditu hitzak ezagutzen: horretarako [aktibazio-hitza](#aktibazio-hitza) dago |
| Argia | `luz` (0tik 255era), pantailarekin neurtuta. Argi indartsua bakarrik nabaritzen du: gela bateko argi arruntarekin 0 marka dezake |
| Tenperatura | Prozesadorearen `temperatura`, °C-tan. Airearena baino zertxobait handiagoa izan ohi da |
| Iparrorratza | `campo_x`, `campo_y` eta `campo_z` (eremu magnetikoa, µT-tan). Plakak kalibratzeko eska diezazuke: okertu pantaila bete arte |
| Botoiak | `boton_a` eta `boton_b`: 1, segundo horretan sakatu badira |
| Logoa | `logo`: 1, segundo horretan ukitu bada |

## Plakarako eredu bat entrenatzea

**micro:bit V2rako zuhaitza** algoritmoa modulu esperimental bereizi bat da: administratzaileak bere `.zip`-arekin instalatzen du *Administrazioa > Moduluak* atalean. Gero zenbakien proiektuetako **2. Sortu eredua** atalean agertzen da.

- **Zuhaitz bat** fitxan marrazten da eta irakur daiteke. **Baso txiki bat** bozkatzen duten 10 zuhaitz biltzen ditu eta gehiago asmatu ohi du keinuekin.
- Ereduak zenbaki osoak erabiltzen ditu, plakak bezala, biek gauza bera erantzun dezaten.

Ikasi aurretik errenkadak egiaztatzen ditu, eta emaitza ereduaren fitxan idatzita uzten du, **Egiaztapenak** atalean:

| Zer begiratzen duen | Abisatzen du | Ez du jarraitzen |
| --- | --- | --- |
| Tamaina | 45 KB baino gehiago | 100 KB baino gehiago (programa hutsak 173 KB inguru uzten ditu libre) |
| Errenkadak klase bakoitzeko | 20 baino gutxiago, edo klase batek beste batek halako hiru baino gehiago | 5 baino gutxiago |
| Zutabeak | 18 baino gehiago, edo inoiz aldatzen ez denen bat | micro:bit batenak ez badira |
| Balioak | | Hamartarrekin edo sentsorearentzat ezinezkoak |
| Lekua | Eredua argian, tenperaturan edo iparrorratzean oinarritzen bada eta beste sentsore batzuk badaude | |

Tamaina estimazio bat da, konpiladore ofizialarekin doitua. Eredua **Probak** atalean erabil daiteke eta TurboWarp, App Inventor, Python eta HTMLrako ere deskarga daiteke.

## Eredua plakara eramatea

**micro:bit V2 (MakeCode)** esportatzailea beste modulu esperimental bat da: administratzaileak bere `.zip`-arekin instalatzen du *Administrazioa > Moduluak* atalean. Aurreko algoritmoaren ereduetan bakarrik agertzen da.

1. **4. Deskargak** atalean, aukeratu eredua eta deskargatu **micro:bit V2 (MakeCode)**.
2. makecode.microbit.org gunean, sakatu **Inportatu**, **Inportatu fitxategia** eta aukeratu `.mkcd`-a. Konektatu plaka eta sakatu **Deskargatu**.
3. Erabili plaka errenkadak grabatzean bezala. Pantailak klasearen zenbakia erakusten du, edo «?» eredua ziur ez badago.

![Proiektua MakeCode-n irekita](../img/microbit-makecode.png)

Plakak segundo bat neurtzen du, erabakitzen du eta berriro neurtzen du, ordenagailurik eta internetik gabe. Blokeak **Nire eredua** taldean daude:

| Blokea | Zertarako balio duen |
| --- | --- |
| klase bat **hastean** | Zerbait egitea plaka hura ezagutzen hasten denean |
| klase bat **amaitzean** | Zerbait egitea hura ezagutzeari uzten dionean. **Iraupena** ematen du, milisegundotan |
| klase bat **detektatzen da** | «Baldin» baten barruan erabiltzea |
| **ezagututako klasea** eta **botoak** | Erakustea, irratiz bidaltzea edo gordetzea |
| **gutxieneko segurtasuna** | Boto gutxiagorekin, erantzuna **ez dakit** da. 60 / 100 balioan hasten da |
| **aldatu klasea 2 neurketa berdinen ondoren** | Segundo solte batengatik aldaketak saihestea. Plakak gehiago behar du erantzuteko |
| **idatzi neurketa bakoitza USB bidez** | Klasea, segurtasuna eta zutabeak ikustea, eta erantzuna **Probak** atalekoarekin alderatzea |

- «Ez dakit» botoak banatuta daudenean agertzen da. Inoiz ikusi ez duen zerbaiten aurrean, eredua segurtasun handiz oker daiteke: grabatu beste gauza batzuk dituen klase bat ere.
- Berriro entrenatzen baduzu, deskargatu proiektua beste behin. Gehitu dituzun blokeak ez dira berrira kopiatzen.
- Ereduak mikrofonoa erabiltzen badu, plakak bere burua entzuten du programak soinu bat jotzen duenean.

### Aktibazio-hitza

**micro:bit V2 (MakeCode)** deskargatzean «música» **aktibazio-hitza** aukera dezakezu, gaztelaniaz. Orduan proiektuak **«música» entzutean** blokea dauka, **Hitza** taldean. Zure ereduarekin batera eta internetik gabe dabil.

- Hitza entrenatuta dator eta ezin da beste batekin ordeztu. Zuenak erabiltzeko, ikus [Zuen hitzak](#zuen-hitzak).
- **Ez du beti asmatzen.** Plaka batekin egindako proban 20tik 18 entzun zituen. Beste ahots batzuen grabazioekin 100etik 80 eta 85 artean entzun zituen, eta hizketa-ordu bakoitzeko behin inguru entzun zuela uste izan zuen. Ez erabili ezer garrantzitsurako.
- Entzuten ez badu, jaitsi gutxieneko segurtasuna edo hurbildu plakara. Bere kabuz aktibatzen bada, igo 80ra.
- Plakak denbora guztian entzuten du, baina ez du soinua gordetzen ez bidaltzen.
- Prozesadorearen herena inguru eta 50 KB inguru erabiltzen ditu. Lehen deskargak gehiago irauten du, MakeCode-k zati hori internet bidez konpilatu behar duelako.
- Simulagailuan blokeak ez du ezer egiten: plakan probatu behar da.

Sarea MLCommons-en [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/) multzoarekin entrenatu zen (CC-BY 4.0).

### Zuen hitzak

Plakak **taldeak grabatutako hitz bat, bi edo hiru** entzun ditzake. Beste bi modulu esperimental behar dira, administratzaileak *Administrazioa > Moduluak* atalean instalatzen dituenak: **Hitzak micro:bit V2rako** (`audio_palabras`) eta **Hitzak micro:bit V2an (MakeCode)** (`microbit_palabras`). Lehenengoak TensorFlow behar du, sareak dituzten beste algoritmoek bezala.

1. Sortu **soinuen** proiektu bat, hitz bakoitzeko klase batekin eta **Beste hitz batzuk** izeneko beste batekin.
2. Hitzaren klasean, ireki **Mikrofonoa** eta sakatu **Grabatu hitzak**. Esan hainbat aldiz, tartean segundo bateko isiltasuna utziz. Aldi bakoitza adibide bat izango da. Grabazio luze bat baduzu, markatu **Gorde grabazioko hitz bakoitza adibide gisa** igo aurretik.
3. **Beste hitz batzuk** klasean, grabatu **Grabatu** botoiarekin berriketa, beste hitz batzuk eta gelako zarata: minutu erdi edo gehiago.
4. Entrenatu **Hitzak micro:bit V2rako** erabiliz eta irakurri fitxako abisuak.
5. **4. Deskargak** atalean, deskargatu **Hitzak micro:bit V2an (MakeCode)** eta inportatu MakeCode-n besteak bezala.

Zerk eragiten duen ondo ibiltzea:

- **Hiru silaba edo gehiagoko hitzak**, elkarren antzik ez dutenak.
- **Plaka erabiliko duenak grabatzea**, gutxienez 3 aldiz. Grabatu ez zuten ahotsak askoz okerrago ezagutzen dira.
- Hitz bakoitzeko **24 grabazio edo gehiago**, distantzia eta bolumena pixka bat aldatuz.

| Blokea | Zertarako balio duen |
| --- | --- |
| hitz bat **entzutean** | Zerbait egitea plakak hura ezagutzen duenean |
| **gutxieneko segurtasuna** | 70 / 100 balioan hasten da. Igo bere kabuz aktibatzen bada eta jaitsi hitza entzuten ez badu |
| hitz baten **segurtasuna** **orain** | Hitz egin ahala nola aldatzen den ikustea |

Zure plakan nola dabilen neurtzeko, egin «entzutean» blokeak aldagai bati bat gehi diezaion eta zenbakia erakuts dezan. Esan hitza 20 aldiz eta begiratu zenbat zenbatzen dituen. Gero utzi plaka 10 minutuz elkarrizketa batean hitza esan gabe: zenbatzen duen guztia alarma faltsuak dira.

Abiapuntuko sarea eta konparazio-hitzak gaztelaniaz daude. Beste hizkuntza batzuetako hitzekin alarma faltsu gehiago egon daitezke.

[Prestatutako bost jarduera](activities/microbit/README.md) daude, CreateAIren jardueretatik egokituak, itsasteko prest dagoen programarekin.

## Aholkuak

- Aukeratu behar diren sentsoreak bakarrik. Zutabe gutxiagorekin errenkada gehiago sartzen dira eta eredua errazago ulertzen da.
- Erabili beti sentsore berak proiektu batean: errenkada guztiek zutabe berak izan behar dituzte.
- Plataformak errepikatutako errenkadak baztertzen ditu. Gutxi aldatzen diren sentsoreekin, tenperatura bakarrik adibidez, gutxi geratuko dira.
- Grabatu klase bakoitza hainbat aldiz, pertsona desberdinekin eta plaka berdin jarrita.
- micro:bit V1-ek ez du balio: ez du datu-erregistrorik, mikrofonorik ez logo ukigarririk.

## Zeure CSV bat, «clase» zutabearekin

**Inportatu** botoiak goiburua eta `clase` izeneko zutabe bat (edo `class`, `classe`, `Klasse`, `klasea`, `etiqueta` edo `label`) dituen edozein CSV onartzen du, zutabea edozein lekutan dagoela. Existitzen ez diren klaseak sortu egiten dira.
