# 2.0 eta 2.1 bertsioetara eguneratzea

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../actualizar-2.0.md) bat ez badator, jatorrizkoa da baliozkoa.

Dagoeneko 2.1.1 baduzu, joan zuzenean hona: [2.1.1etik 2.1.2ra](#211etik-212ra). 2.1.0 baduzu, hona: [2.1.0tik 2.1.2ra](#210tik-212ra). 2.0 baduzu, hona: [2.0tik 2.1era](#20tik-21era). Gidaren gainerakoa 1.0tik datorrenarentzat da, 2.1era aldi bakarrean pasa daitekeena.

2.0 bertsioa 1.0aren gainean instalatzen da ezer galdu gabe: kontuak, pasahitzak, taldeak, proiektuak, adibideak, ereduak eta deskargak berdin jarraitzen dute. Datu-basea bere kabuz eguneratzen da. Gida honek zer aldatzen den, nola eguneratu eta behar izanez gero nola atzera egin esaten du.

## Zer dakarren 2.0 bertsioak

- **Zenbakien proiektuak** (sentsoreak), lau algoritmo berrirekin: erabaki-zuhaitza, ausazko basoa, auzokide hurbilenak eta neurona-sare txikia. Gaituta datoz.
- **Deskarga berriak:** MicroPython (ESP32 eta Raspberry Pi Pico) eta plaketarako neurrira egindako C kodea, txikiagoa eta azkarragoa.
- **Hainbat ikastetxe** zerbitzari berean, **zuzendaria** rolarekin. Ikastetxe bakarrarekin dena 1.0an bezala doa (ikus [multicentro.md](multi-school.md)).
- **Bederatzi hizkuntza** interfazean eta deskargetan: alemana, frantsesa, italiera eta portugesa iritsi dira. Eskuliburuak, gaztelaniaz eta ingelesez.
- **Auditoretza:** erabiltzaileen jardueraren erregistro bat, iragazkiekin, administrazioarentzat eta zuzendaritzarentzat (ikus [administracion.md](administration.md#auditoretza)).
- **Dagoeneko erabiltzen diren zerbitzariak:** instalatzaileak Apacheren beste webak errespetatzen ditu eta taulentzako aurrizki bat onartzen du (ikus [instalacion-servidor-existente.md](installation-existing-server.md)).
- Aukerako **modulu esperimentalak** («Esaldiak ulertzen ditu», «Plaketarako soinu-detektagailua», ESP-NN eta ESP-DL). Ez dira bere kabuz instalatzen: ikus [administracion.md](administration.md#moduluak).

Zerrenda osoa [CHANGELOG](../../CHANGELOG.md) fitxategian dago.

Eskakizunak ez dira aldatzen: sistema bera, memoria bera eta Python mendekotasun berak.

## Eguneratu aurretik

1. Abisatu irakasleei: plataforma minutu bat edo bi gelditzen da. Hobe eskola-ordutegitik kanpo eta entrenamendurik martxan gabe (*Panela → Ilara*).
2. Egin segurtasun-kopia bat eta gorde zerbitzaritik kanpo. `actualizar.sh` scriptak beste bat egiten du bere kabuz, baina komeni da bat eskura izatea:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # instalazio klasikoa
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Eguneratu

**Instalazio klasikoa** (kodea deskargatu zenuen karpetatik):

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker:**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

Abiaraztean, datu-basea bi migraziotatik igarotzen da:

- 0007 migrazioak zenbakien proiektuen zutabeak gehitzen ditu;
- 0008 migrazioak ikastetxeen taula sortzen du eta kontu, talde eta proiektu guztiak **«Centro por defecto»** izeneko ikastetxe batera eramaten ditu.

Sartu administratzaile gisa eta egiaztatu bertsioa *Administrazioa → Zerbitzaria* atalean (2.1.2).

## 2.1.1etik 2.1.2ra

Kodearen karpetatik:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalazio klasikoa
docker compose up -d --build              # Docker, docker/ karpetatik
```

Ez dago datu-basearen migraziorik, `config.toml` fitxategiak balio du oraindik eta entrenatutako ereduek ere bai. Gero:

1. Birkargatu orria nabigatzaile bakoitzean Ktrl + F5 sakatuta. Bestela, baliteke ikonoak falta izatea edo «recursos.numeros_n» bezalako testuren bat ikustea nabigatzaileak fitxategiak berritu arte.
2. **ESP-DL erabiltzen baduzu bakarrik**, igo `espdl-0.2.1.zip` *Administrazioa → Moduluak* atalean *Ordeztu instalatuta badago* markatuta, eta sakatu haren paketeak instalatzeko botoia 0.2.0 bertsioarekin ezin izan bazenuen egin. Gainerako moduluak ez dira aldatzen.

2.1.1era itzultzeko: `git checkout v2.1.1` eta eguneratzeko komando bera. Datu-basea bera da.

## 2.1.0tik 2.1.2ra

**Aurretik, berrikusi ikastetxe bakoitzaren iraungitzea** *Nire ikastetxea → Iraungitzea eta kuotak* atalean (zuzendaritzak ikusten du). 2.1.0 bertsiora arte ez zen aplikatzen instalazioarena desaktibatuta bazegoen, hasieran hala baitago. 2.1.1etik aurrera bai, eta eguneratu ondorengo lehen minutuan erabiltzen ez diren proiektuak artxibatzen dira eta **finkatutako egunak baino gehiago artxibatuta zeramatenak erabat ezabatzen dira**. Zerrenda aurretik ikusteko, ezer aldatu gabe:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # instalazio klasikoa
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, docker/ karpetatik
```

Ezer ezabatzerik nahi ez baduzu, jarri 0 ikastetxearen ezabatze-egunetan.

Gero, kodearen karpetatik:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalazio klasikoa
docker compose up -d --build              # Docker, docker/ karpetatik
```

Ez dago datu-basearen migraziorik, `config.toml` fitxategiak balio du oraindik eta modulu bat bakarrik instalatu behar da berriro, ESP-DL, erabiltzen baduzu (ikus aurreko atala). `actualizar.sh` scriptak FastAPIren bertsio berriago bat instala dezake, beraz zerbitzariak internet behar du. Birkargatu orria nabigatzaile bakoitzean Ktrl + F5 sakatuta.

2.1.0ra itzultzeko: `git checkout v2.1.0` eta eguneratzeko komando bera. Datu-basea bera da, baina iraungitzeak ezabatutako proiektuak aurreko kopiarekin bakarrik itzultzen dira.

## 2.0tik 2.1era

Berrikusi aurretik ikastetxeen iraungitzea, aurreko atalean azaltzen den bezala.

Komandoa bera da, kodearen karpetatik:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalazio klasikoa
docker compose up -d --build              # Docker, docker/ karpetatik
```

Ez dago datu-basearen migraziorik ez aldaketarik `config.toml` fitxategian, eta entrenatutako ereduek balio dute oraindik. Gero:

1. Birkargatu orria nabigatzaile bakoitzean Ktrl + F5 sakatuta botoi berriak ikusten ez badituzu.
2. Ereduak plaketara eramateko, instalatu *Administrazioa → Moduluak* atalean bertsioaren .zip-ak, deskonprimitu gabe (ikus [modulu esperimentalak](../../modulos-experimentales/README.md)). Plakekin datuak erregistratzeko ez da bat ere behar. Instalatu erabiliko dituzunak bakarrik:

| Plaka | Moduluak |
| --- | --- |
| micro:bit V2, kitik gabe | `numeros_microbit` y `microbit_makecode` |
| micro:bit V2, zuen hitzak | `audio_palabras` (TensorFlow behar du) eta `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Arduino UNO R4 WiFi kita | `numeros_kit_arduino` y `kit_arduino` |
| micro:bit V2 kita | `numeros_kit_microbit` y `kit_microbit` |

Azken bertsioa baino lehen baten bat probatu bazenuen, instalatu gainean 2.1.2 bertsioko .zip-a.

2.0ra itzultzeko: `git checkout v2.0.1` eta `sudo ./instalacion/actualizar.sh`. Datu-basea bera da. Ezabatu aurretik taulako instalatutako moduluak, 2.1 behar dutelako.

## Proba-bertsio batetik

2.0.0rc1, rc2 edo rc3 bertsiotik 2.1.2ra pasatzeko, kodearen karpetatik:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # instalazio klasikoa
docker compose up -d --build              # Docker, docker/ karpetatik
```

`git pull` komandoak ez du balio kodea etiketa batean badago («You are not currently on a branch»). Datuak eta `config.toml` gorde egiten dira. Ez dago migrazio berririk.

`actualizar.sh` scriptak ez du Apache ukitzen. rc1 instalatzean zerbitzariko beste web bat ikusteari utzi bazion, jarraitu honako honen arazo-taula: [instalacion-servidor-existente.md](installation-existing-server.md#ohiko-arazoak).

## Eguneratu ondoren

1. **Jarri izena ikastetxeari:** *Administrazioa → Ikastetxeak*, arkatza «Centro por defecto» lerroan. Izena administrazioak eta zuzendaritzak bakarrik ikusten dute.
2. Zerbitzariak **beste ikastetxe batzuei** zerbitzua emango badie, sortu eta eman zuzendaritza-kontu bat (ikus [multicentro.md](multi-school.md)). Bestela, ez da ezer gehiago egin behar: ikastetxe bakarrak 1.0an bezala funtzionatzen du.
3. Berrikusi *Administrazioa → Moduluak* atalean zenbakien algoritmoak gaituta daudela (hala datoz) eta, nahi baduzu, instalatu modulu esperimentalak.
4. 2.0 bertsioak **erabiltzaileen jarduera erregistratzen du** beren IP helbidearekin (ikus [Auditoretza](administration.md#auditoretza)). Urtebetez gordetzen da; beste epe baterako, gehitu `config.toml` fitxategian `[auditoria]` eta `conservar_meses`. *Baldintzak eta pribatutasuna* orria aldatu bazenuen (`locales/paginas/terminos.*.md`), gehitu «Registro de actividad» atala.
5. Aukeran: *Nire profila* atalean, irakasle bakoitzak hizkuntza berrietako bat aukera dezake.

1.0 bertsioarekin entrenatutako ereduak probatzen eta deskargatzen dira oraindik, hizkuntza berrietan ere bai. Ez da berriro entrenatu behar.

## 1.0 bertsioko kopiak

1.0 bertsioarekin egindako kopia bat 2.0 huts batean leheneratu daiteke (`copia.sh restaurar`, edo `entrenamodelosml copia restaurar` Dockerren). Dakarren guztia «Centro por defecto» ikastetxera pasatzen da. Alderantziz ez: 2.0ko kopia bat ez da 1.0an leheneratzen.

## 1.0 bertsiora itzultzea

Zerbait gaizki joango balitz, 1.0ra itzultzen da eguneratu aurreko kopiarekin. `actualizar.sh` scriptak `/var/lib/entrenamodelosml/copias` karpetan gordetzen du eguneratzearen data eta orduarekin. 2.0ko datu-baseak ez du 1.0rako balio, beraz datu-base huts batekin hasi behar da:

1. Itzuli 1.0ko kodera: `git checkout v1.0.0`.
2. Baztertu 2.0ko datu-basea:
   - SQLite: gelditu zerbitzuak eta aldatu `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` fitxategiaren izena (eta `-wal` eta `-shm` fitxategiena, baldin badaude);
   - MySQL edo MariaDB: sortu datu-base berri huts bat eta aldatu `config.toml` fitxategian.
3. Instalatu 1.0 gainean (`sudo ./instalacion/actualizar.sh --sin-copia`) eta leheneratu aurreko kopia: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-AAAAMMDD-HHMMSS.zip`.

Eguneratu ondoren 2.0 bertsioarekin egin zena (zenbakien proiektuak, beste ikastetxeak) galdu egiten da itzultzean.

## Nola probatu den

Datuak zituen 1.0.0 instalazio batekin (administrazioa, irakasle bat, talde bat, entrenatutako eredu bat duen testuen proiektu bat), SQLiterekin 2.0ra eguneratuta:

- administrazioa, irakaslea eta ikasleak 1.0ko beren pasahitzekin sartzen dira;
- dena «Centro por defecto» ikastetxean geratzen da eta algoritmo berriak gaituta agertzen dira;
- 1.0ko eredua probatzen da eta TurboWarp, HTML, Python eta MicroPython-erako deskargatzen da (alemanez);
- zenbakien proiektuak sortzen dira eta berriro entrenatzen da;
- 1.0ko kopia bat 2.0 huts batean leheneratzen da, eta aurreko kopiarekin 1.0ra itzultzeak funtzionatzen du.

MySQL 8.0 eta MariaDB 10.11rekin 1.0.0ko datu-basea 2.0.0ra pasatzea probatu da datu berekin: pasahitzak, «Centro por defecto», 1.0ko eredua, entrenamenduak eta zenbakien proiektuak.

2.0.1etik 2.1.0ra, SQLiterekin eta `actualizar.sh` scriptak egiten dituen urrats berekin: 2.0ko testuen eta zenbakien ereduek erantzun berak ematen dituzte eta berdin deskargatzen dira, moduluen .zip-ak instalatzen dira eta, 2.0.1era itzultzean, denak funtzionatzen jarraitzen du.

2.1.0tik 2.1.1era eta itzulera, `actualizar.sh` eta MariaDBrekin Ubuntu 26.04 batean eta Docker eta SQLiterekin, bi kasuetan TensorFlow gabe: testuen eredu batek erantzun berak ematen ditu, bertsio bakoitzean berriro entrenatzen da eta ikastetxe baten iraungitzeak `caducidad --revisar` komandoak zioena hain zuzen artxibatzen eta ezabatzen du.

2.1.1etik 2.1.2ra eta itzulera, MariaDBrekin: `actualizar.sh` scriptarekin Ubuntu 26.04 batean eta Docker irudiekin, bi kasuetan TensorFlow gabe. Testuen ereduak erantzun berak ematen ditu eta bertsio bakoitzean berriro entrenatzen da.

Probatu gabe: GPUarekin eguneratzea, eta Docker eta MySQLrekin.
