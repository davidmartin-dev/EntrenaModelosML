# Arduino UNO R4 WiFi kita (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../kit-arduino.md) bat ez badator, jatorrizkoa da baliozkoa.

Arduino UNO R4 WiFi-k, hedapen-plakarekin eta eskolako kitaren moduluekin, neur dezake eta **Zenbakiak (sentsoreak)** motako proiektu baten errenkadak sor ditzake. Ez da programatu behar. Errenkadak plakan gordetzen dira, beraz ordenagailutik urrun neur daiteke.

![«Erregistratu Arduino kitarekin» leihoa](../img/guia/eu/24-kit-arduino.webp)

[Arduinoren IDEa](https://www.arduino.cc/en/software) duen ordenagailu bat, Chrome edo Edge eta datuetarako USB kable bat behar dituzu.

DBHrako eta Batxilergorako [prestatutako lau jarduera](activities/kit-arduino/README.md) daude.

## Datuak erregistratzea

1. Sortu proiektuaren klaseak. Programak barruan daramatza: gero aldatzen badituzu, deskargatu berriro.
2. Sakatu «+kit» duen plakaren ikonoa, **Erregistratu Arduino kitarekin**, markatu dituzun sentsoreak eta deskargatu `.zip`-a. Deskonprimitu.
3. Ireki `conexiones.html` eta konektatu modulu bakoitza bere atakan, plaka korronterik gabe dagoela. Inprima daiteke.
4. Instalatu zerrendako liburutegiak, ireki `datos_kit_arduino.ino` eta igo plakara. Itxi serieko monitorea.
5. Ireki `lector.html` klik bikoitzarekin eta sakatu **Konektatu**. Ukitu edo estali sentsore bakoitza eta begiratu grafikoan aldatzen den.
6. Aukeratu klasea eta grabatu. Grabazio bakoitza 10 errenkada da, segundoko bat. Orritik edo plakan egin daiteke:

   | Modulua | Zer egiten duen |
   | --- | --- |
   | **Potentziometroa** (A1) | Klasea aukeratzen du |
   | **Sakagailua** (D2) | 10 errenkada grabatzen ditu. Berriro sakatzen baduzu, gelditu egiten da |
   | **OLED pantaila** (I2C) | Klasea, gordetako errenkadak eta neurketak erakusten ditu |
   | **Leda** (D3) eta **burrunbagailua** (D5) | Hastean eta amaitzean abisatzen dute |

7. Sakatu **Gorde CSVa**. Proiektuan, sakatu **Inportatu** eta aukeratu fitxategi hori. Errenkada bakoitza bere klasera doa.

Taulako moduluak aukerakoak dira. Potentziometroa edo pultsadorea ez baduzu, **kendu marka** deskargatzean: konektatu gabeko pultsadore batek sakaldi faltsuak eman ditzake. Plakaren beraren matrizeak klasearen zenbakia erakusten du, eta gurutze bat sentsoreren bat falta bada.

![Plakaren datuen irakurgailua](../img/guia/eu/25-lector-placa.webp)

## Ordenagailutik urrun neurtzea

Elikatu plaka USB bateria batekin eta grabatu potentziometroarekin eta pultsadorearekin. Itzultzean, konektatu kablea eta ireki `lector.html`: errenkadak berez agertzen dira. CSVa gorde ondoren, sakatu **Ezabatu plaka** lekua egiteko.

- Errenkadak plakan geratzen dira itzali edo kablea kendu arren.
- Azelerometroarekin 272 sartzen dira. Bost sentsoreekin, 177. Deskarga-leihoak aukeratzen dituzunekin zenbat sartzen diren esaten du.
- Beste sentsore edo klase batzuk dituen programa bat igotzen baduzu, aurreko errenkadak ezabatu egiten dira grabatzen hastean. Gorde lehenago.

## Zer neurtzen duen sentsore bakoitzak

Errenkada bakoitzak segundo bat laburbiltzen du, 50 irakurketarekin.

| Sentsorea | Ataka | Zutabeak |
| --- | --- | --- |
| Azelerometroa | I2C | Ardatz bakoitzeko: batez bestekoa, aldakuntza, minimoa eta maximoa (`eje_x_media`, `eje_x_var`...), m/s²-tan. Eta indar osoa: `eje_total_media` eta `eje_total_var` |
| Soinua | A2 | `ruido_media`, `ruido_var` eta `ruido_max`, 0tik 1023ra: seinalea zenbat igotzen eta jaisten den 20 milisegundotik behin |
| Soinua tonuka | A2 | `bandas_` hamar zutabe, [beherago](#soinuak-ezagutzea) azalduta |
| Argia | A0 | `brillo_media` eta `brillo_var`, 0tik 1023ra |
| Tenperatura eta hezetasuna | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Presioa | I2C | `presion_aire` (hPa) |

- **Soinua (zarata) maila bakarrik da.** Isiltasuna edo iskanbila dagoen esaten du. Zer entzuten den jakiteko, erabili soinua tonuka.
- **Azelerometroak, presioak edo tenperaturak erantzuten ez badu,** plakak esaten du eta ez du grabatzen. Argiarekin eta soinuarekin ezin du jakin: egiaztatu grafikoan.
- **Errepikatutako errenkadak baztertu egiten dira inportatzean.** Tenperatura, hezetasuna eta presioa poliki aldatzen dira: erabili beste sentsore batzuekin batera.

## Soinuak ezagutzea

**Soinua tonuka (baxua edo altua)** aukerak soinu-modulu bera erabiltzen du, A2n. Segundo bakoitzean neurtzen du entzuten denaren zein zati den baxua eta zein altua. Ez du soinua grabatzen ez gordetzen: plakan eta CSVan zenbaki hauek bakarrik geratzen dira.

| Zutabeak | Zer dioten |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Soinuaren ehunekoa eremu bakoitzean. 100 batzen dute. Mugak 400, 750, 1400, 2300 eta 3300 Hz inguruan daude |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Batez besteko indarra, maximoa eta aldakuntza, plakaren dezibeletan (ez dira sonometro batenak) |
| `bandas_sonando` | Segundoaren ehunekoa, maximoa bezain ozen ia entzuten dena: gutxi txalo batean, asko txistu luze batean |

Ondo ibil dadin:

- **Aukeratu elkarren artean desberdinak diren soinuak**, hala nola txaloa, txistua, ahotsa eta isiltasuna. Bi hitz ez dira bereizten.
- **Errepikatu soinua grabazio osoan.** 10 errenkada dira, segundoko bat: jo txalo bat edo gehiago segundo bakoitzean.
- **Grabatu 30 errenkada edo gehiago klase bakoitzeko**, gertutik eta urrunetik, eta pertsona bat baino gehiagorekin.
- **Gehitu «gelako zarata» klase bat** normalean entzuten denarekin: aulkiak, pausoak eta jendea hizketan. Hura gabe, plakak zarata soinuren batekin nahasten du.
- **Erantzuna segundo bat edo bi geroago iristen da.** Oso soinu labur bat bi neurketaren artean zatituta gera daiteke.

Sentsore honekin ereduaren programak ez du txistua jotzen klasez aldatzean, bere burua entzungo lukeelako. Erabili leda.

## Eredua plakara eramatea

Plakak bakarrik neurtzen eta erantzuten du, ordenagailurik eta internetik gabe. Bi modulu esperimental behar dira, administrazioak *Administrazioa > Moduluak* atalean instalatzen dituenak: **Arduino kitarako zuhaitza** (`numeros_kit_arduino`) eta **Arduino UNO R4 WiFi kita** (`kit_arduino`).

1. **2. Sortu eredua** atalean, entrenatu **Arduino kitarako zuhaitza** erabiliz. Fitxak plakan zenbat hartzen duen esaten du eta datuen arazoez abisatzen du. Zenbakien beste algoritmoek ere balio dute.
2. **4. Deskargak** atalean, deskargatu **Arduino UNO R4 WiFi kita** eta deskonprimitu.
3. Modulu berak konektatuta, igo plakara `kit_….ino` programa. Erregistratzeko erabilitako liburutegi berak erabiltzen ditu.

Segundo bakoitzean, matrizeak klasearen zenbakia erakusten du, edo galdera-ikur bat segurtasuna % 60 baino txikiagoa bada. Pantailak izena eta ehunekoak erakusten ditu. Klasea aldatzean, leda piztu egiten da eta burrunbagailuak jo egiten du.

### Egiten duena aldatzea

Programaren hasieran **zure zatia** dago:

| Zer | Zertarako |
| --- | --- |
| `SEGURIDAD` | Ehuneko horren azpitik, erantzuna «ez dakit» da |
| `alEmpezar(clase)` | Behin exekutatzen da klasea aldatzean. Klase bakoitzak bere lekua du: `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | Segundo bakoitzean exekutatzen da. `valorDe("brillo_media")` funtzioak sentsore batek neurtu duena ematen du |

### Plataformak bezala erantzuten duela egiaztatzea

![Plakak ezagutzen duena erakusten duen orria](../img/guia/eu/65-placa-reconoce.webp)

1. Ireki deskarga horretako `lector.html` eta konektatu plaka. Klasea, ehunekoak eta neurketak ikusiko dituzu.
2. Mugitu plaka edo aldatu neurtzen duena minutu batez eta gorde CSVa. Plakak aukeratu duen klasea dakar.
3. Igo **3. Probak** atalean: guztira % 100 izan behar du. Ehuneko horrek bi kalkuluak berdinak direla esaten du, ez ereduak asmatzen duela.

## Zerbaitek huts egiten badu

| Zer gertatzen den | Zer egin |
| --- | --- |
| Plakak ez du erantzuten | Egiaztatu proiektuaren programa igo duzula eta haren ataka aukeratu duzula |
| Ezin da ataka ireki | Itxi serieko monitorea eta irakurgailua duten beste fitxak |
| Liburutegi bat falta da programa igotzean | Instalatu *Tresnak > Kudeatu liburutegiak* menutik, bere mendekotasunekin |
| Matrizeak gurutze bat erakusten du | Sentsore batek ez du erantzuten. Pantailak eta irakurgailuak zein den esaten dute |
| Plakak beti gauza bera erantzuten du | Egiaztatu grafikoan neurketak aldatzen direla eta modulu bakoitza bere atakan dagoela |
| Lerroak falta dira | Sakatu **Irakurri berriro** |

## Zer probatu den

Datuen erregistroa eta eredua duen programa benetako Arduino batean balioztatuta daude. Simulatutako plaka batean, ereduak plataformaren erantzun berak ematen ditu bost algoritmoekin. Plakan argiak, soinuak, potentziometroak, pultsadoreak, azelerometroak eta pantailak erantzuten dute, eta memoria gorde egiten da. Tenperatura eta hezetasuna eta presioa probatu gabe daude.

Soinua tonuka benetako Arduino batean balioztatuta dago, eta simulatuan plataformak ezagutzen duen gauza bera ezagutzen du. Ordenagailuan, ereduak entzun gabeko interneteko grabazioekin eta mikrofonoa imitatuta, batez beste 10etik 9 aldiz inguru asmatu zuen lau soinuren artean (kolpeak edo txaloak, alarma edo sirena, barreak eta isiltasuna).
