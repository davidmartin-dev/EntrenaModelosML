# Irakaslearen eskuliburua

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../manual-docente.md) bat ez badator, jatorrizkoa da baliozkoa.

EntrenaModelosML-rekin zure ikasleek ordenagailu bati testuak, irudiak, soinuak edo sentsoreen zenbakiak ezagutzen irakats diezaiokete. Lau urratsetan egiten da:

1. **Klase** bakoitzaren adibideak biltzea: «katua» eta «txakurra», «agurra» eta «despedida», «bai» eta «ez»...
2. Haiekin eredu bat **entrenatzea**.
3. Adibide berriekin **probatzea**.
4. **Eramatea**: TurboWarp-era, App Inventor-era, ESP32 edo Arduino plaka batera, Python-era edo web-orri batera.

Dena ikastetxeko zerbitzarian gertatzen da: ikasleen argazkiak eta ahotsak ez dira handik ateratzen.

Eskuliburu honek irakasleak zer egin dezakeen azaltzen du. Dena begirada batean ikusteko [gida bisuala](visual-guide.md) dago, pantaila guztien irudiekin. Ikasleentzat bana dezakezun [gida labur bat](student-guide.md) dago, eta [jardueretan](activities/README.md) gelarako prest dauden hogeita bi jarduera dituzu.

## Aurkibidea

1. [Sartzea](#1-sartzea)
2. [Taldeak eta proiektuak](#2-taldeak-eta-proiektuak)
3. [Ikasleek egiten dutena](#3-ikasleek-egiten-dutena)
4. [Gelako lana jarraitzea](#4-gelako-lana-jarraitzea)
5. [Gelarako aholkuak](#5-gelarako-aholkuak)
6. [Ohiko galderak](#6-ohiko-galderak)

---

## 1. Sartzea

Ireki nabigatzailean plataforma administratzen duenak emandako helbidea, adibidez `https://aula-ml.local`. Azalean, ikasleak beren proiektuan sartzen dira. Zuk sakatu behean **Irakasleentzako sarbidea** eta sartu zure erabiltzailearekin eta pasahitzarekin: kontua plataforma administratzen duenak sortzen dizu.

![Azala](../img/guia/eu/01-portada.webp)

![Irakasleentzako sarbidea](../img/guia/eu/70-acceso-docentes.webp)

- Lehen aldian, aldatu pasahitza **Aldatu nire pasahitza** aukerarekin.
- 10 minututan 5 saiakerak huts egin ondoren, kontua blokeatu egiten da pixka batean.
- Hizkuntza (gaztelania, katalana, euskara, galiziera, ingelesa, alemana, frantsesa, italiera edo portugesa), gaia (argia, iluna edo sistemarena) eta koloreak (monokromoa edo koloretan) behean eskuinean aldatzen dira. Hor aukeratzen duzuna nabigatzaile horretan bakarrik gordetzen da.
- **Nire profila** atalean zure saioetarako eta zure taldeetako ikasleentzako lehenetsitako hizkuntza eta estiloa aukeratzen dituzu (norbaitek orri-oinean besterik aukeratzen badu, berea erabiltzen da).
- Orri-oinean daude, halaber, «EntrenaModelosML-ri buruz» eta «Erabilera-baldintzak eta pribatutasuna», gelarekin irakurtzea komeni direnak.

![«Koloretan» estiloa: proiektuaren urrats bakoitzak bere kolorea du](../img/guia/eu/06-estilo-color.webp)

## 2. Taldeak eta proiektuak

### Taldeak

Talde bat gela bat da: «DBH 2 B», «Robotika 4»... Sortu haren izena **Taldeak** atalean idatziz eta **+** sakatuz. Talde bat aukeratzean haren proiektuak eta **kodea** ikusiko dituzu.

![Taldeak eta proiektuak](../img/guia/eu/71-mis-grupos.webp)

- **Taldearen kodea** (adibidez, `WNGBBKQL`) ikasleek azaletik beren proiektuak sor ditzaten da (*Sortu proiektu berri bat*). Gelatik kanpo zabaltzen bada, sortu beste bat gezien botoiarekin: aurrekoak ez du gehiago balio.
- **Taldea ixtea**: ondoko botoiarekin kodeak ez du proiektu gehiagorik sortzen, adibidez denak daudenean. Dauden proiektuek funtzionatzen jarraitzen dute eta berriro ireki daiteke.
- Proiektu guztiak zuk sortu nahi badituzu, ez eman kodea. Plataforma administratzen duenak formulario hori azaletik ken dezake ere.

### Proiektuak

Proiektu bakoitzak **izen** bat, **mota** bat (testuak, irudiak, soinuak edo zenbakiak) eta gutxienez 8 karaktereko **pasahitz** bat ditu. Ikasleak izenarekin eta pasahitzarekin sartzen dira, kontu pertsonalik eta posta elektronikorik gabe.

- **Pertsona bakoitzeko proiektu bat**, ikasle bakoitzak berea egiten badu.
- **Talde bakoitzeko proiektu bat**, taldean lan egiten badute: denak pasahitz berarekin sartzen dira aldi berean eta besteen aldaketak ikusten dituzte.

Proiektu bat sortzeko, bete **Proiektu berria** eta sakatu sortzeko botoia. **Jarraibideak** aukerakoak dira. Markdown-en idazten dira (izenburuak `##` erabiliz, zerrendak `1.` edo `-` erabiliz, **lodia** `**` erabiliz) eta **Aurrebista** fitxak nola geratuko diren erakusten du. Ikasleek leiho batean ikusten dituzte sartzean, eta gero **Jarraibideak** botoiarekin.

![Proiektu berria jarraibideekin](../img/guia/eu/72-nuevo-proyecto.webp)

Proiektu bakoitzaren izena esteka bat da: sakatzean ireki egiten da eta ikasleek ikusten duten gauza bera ikusten duzu. Hauek dira errenkada bakoitzeko ikonoak. Sagua ikono baten gainean uztean haren izena agertzen da:

| Ikonoa | Zer egiten duen |
| --- | --- |
| Dokumentua | Jarraibideak ikusi edo idatzi |
| Arkatza | Izena aldatu |
| Giltza | Pasahitza aldatu. Irekitako saioak ixten ditu: baliagarria kanpoko norbaitek badaki |
| Diskoa | Proiektu horren leku-kuota aldatu (lehenespenez, ikastetxearen orokorra) |
| Geziadun karpeta | Proiektua beste talde batera eraman (ikastetxean bat baino gehiago badago agertzen da). Datuak, ereduak eta pasahitza gordetzen ditu |
| Kutxa | Artxibatu: proiektua irakurtzeko soilik geratzen da eta inor ezin da sartu. Berreskura daiteke |
| Zakarrontzia | Betiko ezabatu (artxibatutako proiektuetan bakarrik agertzen da) |

Zerrendan bilatzaile bat dago eta orri bakoitzean zenbat proiektu ikusi aukera daiteke.

**Inportatu proiektu bat .zip batetik** (behean, taldean) aukerak .zip baten adibideekin proiektu bat sortzen du: .zip-eko karpeta bakoitza klase bat da. Prestatutako datu-multzo bat banatzeko edo beste ikasturte batean esportatutako proiektu bat berreskuratzeko balio du. Ikasleek eta irakasleak proiektu bat .zip-era **esporta** dezakete haren datuen orritik.

![Proiektu bat .zip batetik inportatzea](../img/guia/eu/73-importar-proyecto.webp)

## 3. Ikasleek egiten dutena

Proiektu bat irekitzean zure ikasleek ikusten dutena ikusten duzu. Lau urratsak goian daude.

### 1. urratsa: Datuak

![Klaseak eta irudi-adibideak](../img/guia/eu/11-datos-imagen.webp)

- **Klaseak:** ezkerrean sortzen dira, arkatzarekin izena aldatzen zaie eta geziekin ordenatzen dira. Gutxienez bi behar dira, bakoitzak bi adibide edo gehiagorekin.
- **Irudien adibideak:** fitxategiak igotzen dira, orrira arrastatzen dira edo **Kamera** erabiliz argazkiak ateratzen dira. **Segida** botoiarekin segundoko 4 argazki egiten dira sakatuta dagoen bitartean.

  ![Kamera](../img/guia/eu/13-camara.webp)

- **Soinuen adibideak:** fitxategiak edo **Mikrofonoa**. Grabatutako segundo bakoitza adibide bat da. **Grabatu hitzak** erabiliz, edo fitxategi bat igo aurretik **Gorde grabazioko hitz bakoitza adibide gisa** markatuz, adibide bakoitza hitz oso bat da: segundo bateko isiltasuna utzi behar da baten eta bestearen artean. Komeni da «hondoa» klase bat izatea, isiltasunarekin eta gelako zaratarekin.

  ![Klaseak eta soinu-adibideak](../img/guia/eu/14-datos-sonido.webp)

- **Testuen adibideak:** esaldiak idazten edo itsasten dira, lerro bakoitzean bat, edo `.txt` fitxategiak igotzen dira.

  ![Klaseak eta testu-adibideak](../img/guia/eu/16-datos-texto.webp)

- **Zenbakien adibideak** (*Zenbakiak (sentsoreak)* motako proiektuak): adibide bakoitza neurketa-errenkada bat da, adibidez azelerometro batena. Idatzi edo itsatsi egiten dira, lerroko errenkada bat (komaz, puntu eta komaz edo zuriunez bereizita; puntu eta komarekin, koma hamartarra da), edo `.csv` fitxategiak igotzen dira. Lehen errenkadak finkatzen du zenbat zenbaki dituen errenkada bakoitzak; `.csv` fitxategiak goiburua badakar, zutabeei izena ematen die. Izenak **Zutabeak** ondoko arkatzarekin aldatzen dira.

  ![Klaseak eta zenbaki-errenkadak](../img/guia/eu/17-datos-numeros.webp)

  `.csv` fitxategiak `clase` zutabea badu, **Inportatu** botoiak errenkada bakoitza bere klasean banatzen du. micro:bit V2 plakekin, **Erregistratu micro:bitekin** botoiak (esperimentala) neurtzen duen eta fitxategi hori sortzen duen programa prestatzen du: ikus [Datuak micro:bit V2-rekin erregistratzea](microbit.md). **Erregistratu CyberPirekin** botoiak (esperimentala) gauza bera egiten du Makeblock-en plakarekin eta haren moduluekin: ikus [Datuak CyberPi-rekin erregistratzea](cyberpi.md). **Erregistratu Arduino kitarekin** (esperimentala) eskolako kitaren moduluak dituen Arduino UNO R4 WiFi-rako da: ikus [Arduino kita](arduino-kit.md). **Erregistratu micro:bit kitarekin** botoiak (esperimentala) bere kitaren moduluak plakaren sentsoreekin nahasten ditu: ikus [micro:bit kita](microbit-kit.md).

- **Eraman eta ezabatu:** adibideak markatu eta beste klase batera eramaten dira edo **Zakarrontzira** bidaltzen dira. Zakarrontzitik berreskuratu edo betiko ezaba daitezke.

  ![Proiektuaren zakarrontzia](../img/guia/eu/19-papelera.webp)

- **Bikoiztuak:** plataformak errepikatutako adibideak baztertzen ditu.
- **Pribatutasuna:** argazkiak kokapen- eta kamera-daturik gabe gordetzen dira.
- Goian proiektuak **erabilitako lekua** eta haren kuota ikusten dira.

### 2. urratsa: Sortu eredua

![Eredua sortzea](../img/guia/eu/30-generar-modelo.webp)

- Ikasleek **algoritmo** bat aukeratzen dute. *Hasteko* direnek ondo funtzionatzen dute adibide gutxirekin; *Aurreratuak* esperimentatzeko edo plaketarako dira. Bakoitzak nola ikasten duen azaltzen du **Nola ikasten du?** atalean eta **Gehiago jakin...** leihoan.

  ![Nola ikasten du?, zabalduta](../img/guia/eu/31-como-aprende.webp)

- **Erakutsi aukera aurreratuak** botoiak parametro gehiago erakusten ditu: epokak, datuen areagotzea, balidatzeko gordetako adibideak... **Balio lehenetsiak** botoiak gomendatutakora itzultzen ditu.

  ![Sare konboluzional baten aukera aurreratuak](../img/guia/eu/33-opciones-avanzadas.webp)

- Entrenatu aurretik ikusten da zenbat iraungo duen eta noiz hasiko den, zerbitzariaren ilararen arabera.
- Entrenatzen ari den bitartean aurrerapena ikusten da. **Pausatu**, **berrekin** edo **bertan behera utzi** daiteke. Zerbitzaria berrabiarazten bada, entrenamenduak berez jarraitzen du gero.

  ![Entrenatzen](../img/guia/eu/34-entrenando.webp)

- Entrenamendu bakoitzak eredu bat sortzen du **Proiektuaren ereduak** atalean. Errenkada bakoitzeko ikonoekin haren fitxa ikusi, probatu, deskargatu, izena aldatu edo ezabatu daiteke.

  ![Proiektuaren ereduak](../img/guia/eu/36-modelos.webp)

- **Fitxak** esaten du zein ondo asmatzen duen, ereduak ikastean ikusi ez zituen adibideekin neurtuta. Klase bakoitzeko asmatzeak eta **nahasmen-matrizea** ere erakusten ditu, zein klase nahasten dituen esaten duena. Abiapuntu ona da zergatik huts egiten duen gelan hitz egiteko.

  ![Ereduaren fitxa](../img/guia/eu/40-ficha-modelo.webp)

- Zenbakien proiektuetan, **erabaki-zuhaitzaren** fitxak zuhaitza marrazten du: errenkada bakoitzari klase batera iritsi arte egiten dizkion galderak. Zuhaitzek eta basoek **zutabe bakoitzaren garrantzia** ere erakusten dute, ereduak erabakitzeko zenbat erabili duen. Eredu batek nola erabakitzen duen barrutik ikusteko modurik zuzenena da (ikus [4. jarduera](activities/04-movement-sensors.md)).

  ![Erabaki-zuhaitza fitxan](../img/guia/eu/41-ficha-arbol.webp)

#### Nola erabakitzen duen ereduak

Fitxak eredua barrutik marrazten du. Zenbakien ereduetan berez agertzen da; gainerakoetan, sakatu **Marraztu eredua**.

| Marrazkia | Ereduak | Zeri begiratu |
| --- | --- | --- |
| **Zuhaitza** | Erabaki-zuhaitza | Zer galdetzen duen lehenik eta non nahasten diren klaseak |
| **Basoa** | Ausazko basoa | Zein zuhaitzetan ez dagoen adostasunik. Sakatu bat handian ikusteko |
| **Neurona-sarea** | Sare txikia | Zein neurketak pisatzen duten gehiago. Lerro etenak kendu egiten du |
| **Eremuen mapa** | Zenbakien guztiak | Zein errenkada dauden muga batetik gertu |
| **Hitzak** | Bayes eta erregresioa | Garrantzirik izan behar ez luketen hitzik dagoen |
| **Batez besteko soinua** | Soinuen guztiak | Klaseak begiz bereizten diren |
| **Nola eginda dagoen** | Guztiak | Zer sartzen den, zer bihurtzen den, nola erabakitzen duen eta zer erantzuten duen. Sare bat badago, haren geruzak |

- **Nola eginda dagoen** marrazkiak ereduaren zifrak erakusten ditu (pisuak, geruzak, gordetako adibideak). Haren fitxetako marrazkiak asmatuak dira. Eredua ezin bada irakurri, adibidez haren algoritmoa kendu delako, eredu teorikoa agertzen da, zifrarik gabe.
- **Jarraitu errenkada baten bideari** aukerak nondik pasatzen den seinalatzen du eta urrats bakoitza azaltzen du.
- **Xehetasun gehiago** aukerak ehunekoak, pisuak eta neurona baten kalkulua gehitzen ditu, Batxilergorako.
- **Deskargatu marrazkia** botoiak SVG fitxategi bat ematen du txosten edo aurkezpen baterako. Ez du kalitaterik galtzen handitzean.
- Puntuak entrenatzean lehendik zeuden proiektuko errenkadak dira. Gero ezabatzen badituzu, ez dira gehiago agertzen.

![Neurona-sarea, neurona baten kalkuluarekin](../img/guia/eu/43-red-neuronal.webp)

![Zuhaitz baten eremuen mapa](../img/guia/eu/44-mapa-zonas.webp)

![Nola eginda dagoen irudi-eredu bat](../img/guia/eu/48-como-esta-hecho.webp)

Gainerako marrazkiak [gida bisualean](visual-guide.md#nola-erabakitzen-duen-ereduak) daude.

**Probak** atalean, emaitza bakoitzeko **Zergatik?** botoiak errenkada horren bidea jarraitzen du. Testu, soinu edo argazkiekin, zein hitzek, unek edo zatik erabakitzen duen erakusten du. Tranpak aurkitzeko balio du, adibidez argazkiaren atzealdeari begiratzen dion eredu bat. Hau ez da zerbitzarian gordetzen.

![Zergatik?, argazki batekin](../img/guia/eu/56-porque-imagen.webp)

### 3. urratsa: Probak

Hemen eredua adibide berriekin egiaztatzen da: fitxategiak, kamera (argazkiz argazki edo zuzenean), mikrofonoa (segundo bat edo etengabe) edo idatzitako esaldiak, idatzi ahala ere proba daitezkeenak. Probatzen dena ez da proiektuan gordetzen.

![Probak irudi batekin](../img/guia/eu/51-pruebas-imagen.webp)

![Probak testuarekin](../img/guia/eu/50-pruebas-texto.webp)

Zenbakien proiektuetan errenkada berriak idazten dira (hainbat lerrorekin bakoitza probatzen da) edo `.csv` bat igotzen da. `.csv` fitxategiak «clase» zutabea badu, micro:bit batek gordetzen duenak bezala, klase bakoitzeko asmatzeak zenbatzen dira eta huts egiten dituen errenkadak erakusten dira.

![Probak zenbaki-errenkadekin](../img/guia/eu/57-pruebas-csv.webp)

**Alderatu beste eredu batekin** aukerarekin bi eredu sarrera berekin probatzen dira, adibidez bi algoritmo, edo bera adibideak gehitu aurretik eta ondoren.

![Bi eredu alderatzea](../img/guia/eu/54-comparar-modelos.webp)

Begiratu ehunekoari, ez bakarrik klase irabazleari. Ereduak asmatzen badu baina segurtasun gutxirekin (adibidez, % 44), galdetu gelari zergatik: ba al dago adibideen artean honen antzeko argazkirik, argi eta enkoadraketa berekin?

### 4. urratsa: Deskargak

Ereduak plataformatik kanpo eta konexiorik gabe funtzionatzen du.

![Deskargak](../img/guia/eu/60-descargas.webp)

| Helmuga | Zertarako |
| --- | --- |
| TurboWarp | Blokeak dituen luzapena («ezagututako klasea», «konfiantza»...) eta adibide-proiektu bat |
| App Inventor | `.aix` luzapena eta mugikorrerako `.aia` adibide-aplikazio bat |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Plakan kargatzeko Arduino proiektua (sartzen diren ereduak bakarrik; adibidez, MobileNet 96 irudietarako) |
| MicroPython | MicroPython duten ESP32 edo Raspberry Pi Pico-rako Python modulua, Thonny-rekin kargatzen dena (zenbakiak, eta testua *hitzen zenbaketa* edo *hitz garrantzitsuak* erabiliz) |
| micro:bit V2, CyberPi eta eskolako kitak | Esperimentalak. Plakarako programa, eredua barruan duela. Administrazioak haien modulua instalatu badu agertzen dira: ikus [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [Arduino kita](arduino-kit.md) eta [micro:bit kita](microbit-kit.md) |
| Python 3 liburutegia | Ordenagailuko edo Raspberry Pi bateko programa baterako |
| Web-orria (HTML) | Klik bikoitzarekin irekitzen den orri bat, eredua kamerarekin, mikrofonoarekin edo teklatuarekin probatzen duena |

Helmuga bakoitzak **Jarraibideak** botoia du, erabiltzeko urratsekin. Deskargek `LEEME.md` bat dute ereduaren laburpen teknikoarekin.

![TurboWarp-eko jarraibideak](../img/guia/eu/61-descargas-instrucciones.webp)

## 4. Gelako lana jarraitzea

**Panela** (goian) atalak zure taldeak laburbiltzen ditu. Berez eguneratzen da:

- zure proiektuen entrenamendu-ilara, pausatu, berrekin eta bertan behera uzteko aukerekin;
- une honetan ikasleak konektatuta dituzten proiektuak eta azken jarduera;
- 14 egunean jarduerarik gabeko proiektuak eta leku gehien hartzen dutenak.

![Jarraipen-panela](../img/guia/eu/78-panel-docente.webp)

**Nire taldeak** ataletik edozein proiektu ireki dezakezu laguntzeko edo berrikusteko. Ereduak beren fitxekin eta nork entrenatu dituen (*irakaslea* edo *ikasleak*) ikusten dituzu.

![Irakasleak irekitako proiektu bat](../img/guia/eu/79-proyecto-docente.webp)

### Ikastetxeko zuzendaria bazara

Zerbitzariak hainbat ikastetxeri zerbitzua ematen dienean, ikastetxe bakoitzak zuzendaritzako kontu bat du. Harekin **Nire ikastetxea** ere ikusten duzu menuan:

- **Kontuak eta proiektuak**: ikastetxeko irakasleen kontuak sortzen dituzu, pasahitza berrezartzen diezu edo kontua desaktibatzen diezu, eta ikastetxeko proiektu guztiak ikusten dituzu.
- **Moduluak eta esportatzaileak**: zure ikastetxean erabili nahi ez dituzuen algoritmoak edo deskargak desgai ditzakezu (adibidez, esperimentalak). Instalatzea edo kentzea zerbitzaria administratzen duenaren kontua da.
- **Iraungitzea eta kuotak**: erabili gabe zenbat egun itxaroten duten proiektuek artxibatu eta ezabatu aurretik, eta ikastetxeak zenbat leku erabiltzen duen.
- **Ikastetxearen kopiak**: ikastetxearen datuen kopia bat, deskargatzeko eta gordetzeko.
- **Auditoretza**: nork zer egin duen eta noiz zure ikastetxean.

**Panela** eta **Nire taldeak** atalak ikastetxe osoa erakusten dizute. Beste ikastetxe bateko inork ez du zurearen ezer ikusten, ezta zuk haienaren ere. Ikasleak beti bezala sartzen dira; bi ikastetxek izen bereko proiektuak izan ditzakete.

![Nire ikastetxea, zuzendaritzaren ikuspegia](../img/guia/eu/81-centro-cuentas.webp)

## 5. Gelarako aholkuak

- **Hasi testuekin.** Segundotan entrenatzen da eta berehala ulertzen da zer den adibide bat. Gero, irudiak; soinuak dira zailenak.
- **Klase gutxi eta oso desberdinak** hasieran: 2 edo 3. Gero, beste baten antzeko klase bat gehitzea esperimentu ona da.
- **Aniztasuna kopuruaren aurretik.** Hondo, argi eta angelu desberdineko hogei argazkik berdin-berdinak diren ehunek baino gehiago balio dute. Gauza bera ahots eta esaldiekin.
- **«Ezer ez» edo «hondoa» klase bat.** Kamerarako (mahai hutsa) eta mikrofonorako (isiltasuna eta gelako zarata), ereduak jakin dezan noiz ez dagoen zer ezagutu.
- **Ikusi ez denarekin probatu.** *Probak* atalean, erabili beti adibide berriak edo beste pertsona batenak. Fitxak gordetako adibideekin neurtzen du dagoeneko, baina akatsa zuzenean ikusteak gehiago irakasten du.
- **Hitz egin alborapenez.** «Katua» klaseko argazki guztiak katu beltz batenak badira, zer gertatzen da katu zuri batekin? Pertsona bakar batek grabatzen baditu ahots-aginduak, beste batekin funtzionatzen al du?
- **Ilara partekatua da.** 30 proiektu aldi berean entrenatzen, bakoitzak bere txanda itxaroten du. Denboraren estimazioak kontuan hartzen du hori. Irudi askorekin, «k bizilagunak» ia berehalakoa da aurretik MobileNet-ekin entrenatu bada.
- **Pribatutasuna.** Saihestu ikasleen aurpegien argazkiak beharrezkoak ez badira. Artxibatu edo ezabatu proiektuak ikasturtea amaitzean; plataformak berez egin dezake administratzen duenak iraungitzea aktibatzen badu.

## 6. Ohiko galderak

**Ikasleek ez dute proiektuaren pasahitza gogoratzen.** Aldatu giltzaren ikonoarekin eta eman berria.

**Kamerak edo mikrofonoak ez du funtzionatzen.** Helbideak `https://` hasiera izan behar du. Nabigatzaileak baimena eskatzen du lehen aldian: ukatu bazen, helbide-barrako giltzarrapoan aldatzen da.

**Entrenamendu batek denbora asko darama «ilaran».** Begiratu ilara **Panela** atalean: beste proiektu batzuk daude aurretik. Ezer aurreratzen ez bada, abisatu zerbitzaria administratzen duenari.

**«Entrenatzeko gutxienez 2 adibideko bi klase behar dira».** Hutsik dagoen edo adibide bakarra duen klase batek ez du balio.

**Ereduak asko asmatzen du fitxan baina huts egiten du Probak atalean.** Aniztasun falta izan ohi da: probako adibideak entrenamendukoen desberdinak dira (beste argi bat, beste hondo bat, beste ahots bat). Gehitu horrelako adibideak eta entrenatu berriro.

**Ez da plakarako deskarga agertzen.** Algoritmo hori ez da bertan sartzen, edo plaka horren modulua ez dago instalatuta. ESP32 plaketarako, entrenatu irudiak *MobileNet 96 px* edo *sare konboluzional txikia* erabiliz, eta soinuak *soinu-ezagutzailea (espektrograma)* edo *soinuaren hatz-marka* erabiliz. Arduino UNO R4-k zenbakien ereduak eta testukoak (*hitzen zenbaketa* edo *hitz garrantzitsuak*) onartzen ditu. Gelako plakek (micro:bit V2 eta kitak) beren algoritmoa dute.

**«Ez da lekurik geratzen proiektuan».** Hustu proiektuaren zakarrontzia edo ezabatu erabiltzen ez dituzun ereduak. Kuota ere igo dezakezu diskoaren ikonoarekin.

**Etxean erabil daiteke?** Zerbitzaria internetera irekita badago bakarrik. Ikastetxeak erabakitzen du (ikus [instalazioa](installation.md#plataforma-ikastetxetik-kanpo-irekitzea-nat-eta-https)).
