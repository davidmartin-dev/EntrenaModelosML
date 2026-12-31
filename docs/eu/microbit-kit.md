# micro:bit V2 kita (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../kit-microbit.md) bat ez badator, jatorrizkoa da baliozkoa.

micro:bit V2-k, bere hedapen-plakarekin eta eskolako kitaren moduluekin, neur dezake eta **Zenbakiak (sentsoreak)** motako proiektu baten errenkadak sor ditzake. Ez da programatu behar. Kitaren moduluak plakak dagoeneko dituen sentsoreekin nahas daitezke.

![«Erregistratu micro:bit kitarekin» leihoa](../img/guia/eu/26-kit-microbit.webp)

Chrome edo Edge duen ordenagailu bat, datuetarako USB kable bat eta hedapen-plakaren pilak behar dituzu. Plakaren beraren sentsoreak bakarrik erabiliko badituzu, [Erregistratu micro:bitekin](microbit.md) aukerak ere balio du.

DBHrako eta Batxilergorako [prestatutako bost jarduera](activities/kit-microbit/README.md) daude.

## Datuak erregistratzea

1. Sortu proiektuaren klaseak. Programak barruan daramatza: gero aldatzen badituzu, deskargatu berriro.
2. Sakatu «+kit» duen plakaren ikonoa, **Erregistratu micro:bit kitarekin**, markatu moduluak eta sentsoreak, eta deskargatu `.zip`-a. Deskonprimitu.
3. Ireki `conexiones.html` eta konektatu modulu bakoitza taulak dioen bezala, hedapen-plaka itzalita eta USB kablerik gabe. Inprima daiteke.
4. Piztu hedapen-plaka bere pilekin.
5. [makecode.microbit.org](https://makecode.microbit.org) gunean, sakatu **Inportatu > Inportatu fitxategia**, aukeratu `.mkcd`-a eta deskargatu plakara. Gero **itxi fitxa hori**: irekita jarraitzen badu, kableko datuekin geratzen da.
6. Ireki `lector.html` klik bikoitzarekin eta sakatu **Konektatu**. Erabili sentsore bakoitza eta begiratu grafikoan aldatzen den.
7. Aukeratu klasea eta grabatu. Grabazio bakoitza 10 errenkada da, segundoko bat. Orritik edo botoiekin egin daiteke:

   | Botoia | Zer egiten duen |
   | --- | --- |
   | **B** | Klasez aldatzen du. Pantailak haren zenbakia erakusten du |
   | **A** | 10 errenkada grabatzen ditu. Berriro sakatzen baduzu, gelditu egiten da |
   | **A+B**, bi aldiz jarraian | Plakan gordetakoa ezabatzen du |

8. Sakatu **Gorde CSVa**. Proiektuan, sakatu **Inportatu** eta aukeratu fitxategi hori. Errenkada bakoitza bere klasera doa.

## Ordenagailutik urrun neurtzea

Pilekin nahikoa da. Errenkadak plakan gordetzen dira eta hor jarraitzen dute itzali arren. Itzultzean, konektatu kablea eta ireki `lector.html`: berez agertzen dira. MICROBIT unitateko `MY_DATA.HTM` fitxategian ere badaude.

- Deskarga-leihoak zenbat errenkada sartzen diren esaten du, gutxi gorabehera: 1.900 inguru bederatzi zutaberekin.
- **Plakan beste programa bat kargatzeak errenkadak ezabatzen ditu.** Gorde lehenago.

## Non doan modulu bakoitza

Pantaila piztuta, micro:bitek hiru pin analogiko (P0, P1 eta P2) eta bost digital (P16, P15, P14, P13 eta P8) uzten ditu libre. Programak ordenan banatzen ditu. Denak sartzen ez badira, leihoak esaten du.

- Seinalea taulako pinera doa, **VCC 3V3-ra** eta **GND GND-ra**. Ez erabili 5 V: micro:bita honda dezake.
- **Jarri pilak** plaka USB bidez konektatuta dagoenean ere. Probetan, moduluek haiekin bakarrik neurtzen zuten ondo.
- Erabili elikadura bera grabatzean eta ezagutzean.

## Zer neurtzen duen modulu bakoitzak

Errenkada bakoitzak segundo bat laburbiltzen du, 50 irakurketarekin (10 ultrasoinuetan).

| Modulua | Pinak | Zutabeak |
| --- | --- | --- |
| Joysticka (bere botoirik gabe) | 2 analogiko | Ardatz bakoitzeko: batez bestekoa, aldakuntza, minimoa eta maximoa (`joystick_x_media`...) |
| Lurraren hezetasuna, LDR argia, NTC tenperatura, giroko argia, ultramorea, ur-maila, lurruna, potentziometroa | Analogiko 1 | `_media` eta `_var`, 0tik 1023ra (`tierra_media`, `ldr_var`...) |
| Bibrazioa eta indarra | Analogiko 1 | `_media`, `_var` eta `_max`, 0tik 1023ra (`vibracion_max`, `apriete_media`...) |
| Ultrasoinuak | 2 digital | `eco_media`, `eco_min` eta `eco_max`, zentimetrotan, eta `eco_cambio`: negatiboa zerbait hurbiltzen bada. Oihartzunik gabe, 400 |
| Reed, hesia, ukimena, Hall, lerro-jarraitzailea, oztopoa, presentzia, ibiltarte-amaiera | Digital 1 | `_si`: seinalea duen segundoaren ehunekoa. `_cambios`: zenbat aldiz aldatu den |

Plakaren sentsoreek [Erregistratu micro:bitekin](microbit.md) aukeraren zutabe berak ematen dituzte.

- **Plakak ez daki modulu bat konektatuta dagoen.** Pin solte batek dantzan dabiltzan zenbakiak ematen ditu. Egiaztatu grafikoan grabatu aurretik.
- **Bai edo ez motako modulu batzuetan seinalea alderantziz doa** (100 ezer gertatzen ez denean). Ereduari berdin zaio.
- **Bai edo ez motako modulu batek, bakarrik, ez du eredurik behar:** nahikoa da «baldin... orduan» bat. Erabili beste sentsore batzuekin batera.
- **Nahita falta dira** LM35 tenperatura eta MQ-2 gasa, 3,3 V baino gehiago eskatzen baitute, sugarra, segurtasunagatik, eta kitaren mikrofonoa, plakarena hobea delako.

## Soinuak ezagutzea

**Mikrofonoa, tonuka (baxua edo altua)** plakaren beraren sentsoreen artean dago eta ez du pinik gastatzen. Segundo bakoitzean neurtzen du entzuten denaren zein zati den baxua eta zein altua. Ez du soinua grabatzen ez gordetzen: plakan eta CSVan zenbaki hauek bakarrik geratzen dira, 0tik 100era.

| Zutabeak | Zer dioten |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Soinuaren ehunekoa eremu bakoitzean. Mugak 400, 750, 1400, 2200 eta 3200 Hz inguruan daude |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Batez besteko indarra, maximoa eta aldakuntza, plakaren dezibeletan (ez dira sonometro batenak) |
| `tonos_sonando` | Segundoaren ehunekoa, maximoa bezain ozen ia entzuten dena: gutxi txalo batean, asko txistu luze batean |

Ondo ibil dadin:

- **Aukeratu elkarren artean desberdinak diren soinuak**, hala nola txaloa, txistua, ahotsa eta isiltasuna. Hitzetarako [zuen hitzak](microbit.md#zuen-hitzak) daude, beste proiektu mota bat direnak.
- **Errepikatu soinua grabazio osoan.** 10 errenkada dira, segundoko bat: jo txalo bat edo gehiago segundo bakoitzean.
- **Grabatu 30 errenkada edo gehiago klase bakoitzeko**, gertutik eta urrunetik, eta pertsona bat baino gehiagorekin.
- **Gehitu «gelako zarata» klase bat** normalean entzuten denarekin: aulkiak, pausoak eta jendea hizketan. Hura gabe, plakak zarata soinuren batekin nahasten du.
- **Erantzuna segundo bat edo bi geroago iristen da.** Oso soinu labur bat bi neurketaren artean zatituta gera daiteke.
- **MakeCode-ren simulagailuak 0 ematen du zutabe hauetan.** Probatu plakan.

## Eredua plakara eramatea

Plakak bakarrik neurtzen du, erabakitzen du eta kitaren irteerak mugitzen ditu, ordenagailurik eta internetik gabe. Bi modulu esperimental behar dira, administrazioak *Administrazioa > Moduluak* atalean instalatzen dituenak: **micro:bit kitarako zuhaitza** (`numeros_kit_microbit`) eta **micro:bit V2 kita** (`kit_microbit`).

1. **2. Sortu eredua** atalean, entrenatu **micro:bit kitarako zuhaitza** erabiliz. Fitxak plakan zenbat hartzen duen esaten du eta datuen arazoez abisatzen du. Beste algoritmoek hamartarrak erabiltzen dituzte eta ez dute deskarga honetarako balio.
2. **4. Deskargak** atalean, deskargatu **micro:bit eskola-kita** eta deskonprimitu.
3. Ireki `conexiones.html`. Utzi sentsoreak pin beretan eta gehitu nahi dituzun irteerak.
4. Inportatu `.mkcd`-a MakeCode-n, deskargatu plakara eta piztu pilak.
5. Sakatu **A** botoia: plakak irteerak banan-banan probatzen ditu.

Pantailak klasearen zenbakia erakusten du, edo «?» segurtasuna % 60 baino txikiagoa bada. Lehen hiru klaseek, gainera, semaforoaren gorria, horia eta berdea pizten dituzte.

### Irteerak

Sentsoreek libre uzten dituzten pinak erabiltzen dituzte, beraz proiektu batetik bestera aldatzen dira. `conexiones.html` orriko taulak zein diren esaten du.

| Irteera | Pinak | Korrontea (kable gorria) | Blokea |
| --- | --- | --- | --- |
| Serboa | Hedapen-plakaren S1etik S8ra bitarteko konektoreak | VIN | **mugitu servoa** gradu batzuetara |
| Semaforoa | 3 | Ez du | **semaforoa**: argi bat |
| 30 ledeko zerrenda | 1 | VIN | **zerrenda**: kolore bateko ledak piztea |
| Burrunbagailu pasiboa | 1 | 3V3 | **jo txistua**, eta MakeCode-ren musika-blokeak |

- Lehenik semaforoarentzat gordetzen da lekua, gero burrunbagailuarentzat eta azkenik zerrendarentzat. Bat sartzen ez bada, haren blokea ez da agertzen: erabili sentsore gutxiago.
- **jo txistua** plakaren bozgorailuan ere entzuten da, burrunbagailurik ez badago ere.
- Ereduak mikrofonoa erabiltzen badu, plakak bere txistuak eta serboaren zarata entzuten ditu.

### Ereduaren blokeak

**Nire eredua** taldean hauek daude: klase bat **hastean** eta **amaitzean**, **detektatzen da**, **ezagututako klasea**, **botoak**, zutabe baten **neurria**, **gutxieneko segurtasuna** eta **aldatu klasea 2 neurketa berdinen ondoren**. Adibidez, ate bat irekitzeko: «gertu» **hastean**, **mugitu** S8 **servoa** 90 gradura.

### Plataformak bezala erantzuten duela egiaztatzea

![Plakak ezagutzen duena erakusten duen orria](../img/guia/eu/65-placa-reconoce.webp)

1. Itxi MakeCode-ren fitxa, ireki deskarga horretako `lector.html` eta konektatu plaka. Klasea, ehunekoak eta neurketak ikusiko dituzu.
2. Aldatu sentsoreek neurtzen dutena minutu batez eta gorde CSVa. Plakak aukeratu duen klasea dakar.
3. Igo **3. Probak** atalean: guztira % 100 izan behar du. Ehuneko horrek bi kalkuluak berdinak direla esaten du, ez ereduak asmatzen duela.

## Zerbaitek huts egiten badu

| Zer gertatzen den | Zer egin |
| --- | --- |
| Plakak ez du erantzuten | Egiaztatu proiektuaren programa kargatu duzula eta haren ataka aukeratu duzula |
| Ezin da ataka ireki, edo lerro asko falta dira | Itxi MakeCode-ren fitxa eta irakurgailua duten beste fitxak |
| Modulu bat ez da grafikoan aldatzen | Begiratu hedapen-plakaren pilak eta moduluaren hiru kableak |
| Pantailak buruhezur bat erakusten du | Memoria beteta dago: gorde CSVa eta ezabatu plaka |
| Lerroak falta dira | Sakatu **Irakurri berriro** |
| Serboak edo zerrendak ez dute ezer egiten A botoiarekin | Haien kable gorria VINera doa, eta pilek piztuta egon behar dute |
| Plakak beti gauza bera erantzuten du | Egiaztatu grafikoan neurketak aldatzen direla eta sentsore bakoitza bere pinean dagoela |

## Zer probatu den

Datuen erregistroa, eredua duen programa eta irteerak benetako micro:bit batean balioztatuta daude. Han ondo neurtu zuten lurraren hezetasunak, LDRak, bibrazioak, indarrak, ultrasoinuek eta joystickak. Aurreko proba-programarekin, Reed sentsoreak ez zuen seinalerik eman eta NTCa apenas aldatu zen: ez dago baieztatuta orain dabiltzanik. Gainerako moduluak ez dira banan-banan probatu.

Mikrofonoa tonuka ere benetako micro:bit batean balioztatuta dago. Ordenagailuan, ereduak entzun gabeko interneteko grabazioekin, batez beste 10etik 9 aldiz inguru asmatu zuen lau soinuren artean (kolpeak edo txaloak, alarma edo sirena, barreak eta isiltasuna).
