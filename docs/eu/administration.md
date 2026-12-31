# Administrazio-panela

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../administracion.md) bat ez badator, jatorrizkoa da baliozkoa.

Administratzaile rola duten kontuek bakarrik ikusten dute, *Administrazioa* atalean. Fitxatan banatuta dago. Ikastetxe bakoitzeko zuzendaritzak bere ikuspegia du, *Nire ikastetxea* (ikus beherago). Pantaila guztiak [gida bisualean](visual-guide.md#5-administrazioa) ere badaude.

Taula guztiak zutabe baten izenburua sakatuta ordenatzen dira; berriro sakatuz gero, ordena alderantzikatzen da. Ordena, bilaketa eta orria saioa itxi arte gogoratzen dira.

## Kontuak eta proiektuak

Irakasleak, zuzendariak eta administratzaileak beren baliabideekin (testuak, irudiak, audioak, lekua), kontuak sortzea, pasahitzak berrezartzea, aktibatzea eta desaktibatzea, eta proiektu guztien zerrenda. Ikastetxe bat baino gehiagorekin *Ikastetxea* zutabea eta, kontu bat sortzean, ikastetxe-hautatzailea agertzen dira. *Aldatu rola edo ikastetxea* botoiak zuzendariak izendatzen ditu edo kontu bat beste ikastetxe batera eramaten du (talderik ez badu bakarrik).

![Kontuak eta proiektuak](../img/guia/eu/92-admin-cuentas.webp)

## Ikastetxeak

Instalazio batek hainbat ikastetxeri eman diezaieke zerbitzua (ADR 0015). Ikastetxe bakoitzak bere kontuak, taldeak eta proiektuak ditu eta ez du besteen ezer ikusten. Instalatzean ikastetxe bakarra dago, «Centro por defecto» (aldatu izena), eta denak 1.0 bertsioan bezala funtzionatzen du: ikastetxe bakarra dagoen bitartean ez da hautatzailerik agertzen.

![Ikastetxeak](../img/guia/eu/93-admin-centros.webp)

- Ikastetxeak **sortu, izena aldatu, aktibatu edo desaktibatu eta ezabatu**. Ikastetxe bat desaktibatzeak haren irakasleei, zuzendaritzari eta ikasleei sartzea eragozten die, ezer ezabatu gabe. Ikastetxe hutsak bakarrik ezabatzen dira.
- **Kuotak** (diskoaren ikonoa): ikastetxearen leku osoa (0 = mugarik gabe) eta haren proiektuen kuota lehenetsia (hutsik = zerbitzariarena). Ikastetxearen lekua betetzean, adibide berriak baztertu egiten dira «Ikastetxearen lekua bete da» oharrarekin.
- **Kudeatu** (eraikinaren ikonoa) ikastetxearen ikuspegia irekitzen du, haren zuzendaritzak ikusten duen bera.
- **Panela** orrian, *Ikastetxea* hautatzaileak instalazio osoa edo ikastetxe bat erakusten du.

### Zer den ikastetxe bakoitzarena eta zer instalazio osoarena

| Instalazio osoarena (administrazioa) | Ikastetxe bakoitzarena |
| --- | --- |
| Moduluak eta esportatzaileak instalatzea eta kentzea, eta haien mendekotasunak | Ikastetxean gaitzea edo desgaitzea (zuzendaritza) |
| Langileak, baliabide-profila, gehieneko epokak | Ikastetxearen kuotak (administrazioak finkatzen ditu) |
| Iraungitze lehenetsia | Ikastetxearen iraungitze propioa (zuzendaritza) |
| Denaren eguneroko kopiak, berrezartzea, datu-basea migratzea | Ikastetxearen kopiak, deskargatzeko (zuzendaritza) |

## Nire ikastetxea (zuzendaritza)

*Zuzendaria* rola duten kontuek *Nire ikastetxea* ikusten dute menuan, bost fitxarekin:

- **Kontuak eta proiektuak**: ikastetxeko irakasleak (sortu, pasahitza berrezarri, aktibatu eta desaktibatu) eta ikastetxeko proiektu guztiak. Zuzendaritzak ez du administratzailerik ez beste zuzendaririk izendatzen.
- **Moduluak eta esportatzaileak**: administrazioak zerbitzarian gaituta dituenak. Hemen desgaitzen direnak *Sortu eredua* urratsetik edo *Deskargak* urratsetik desagertzen dira ikastetxeko proiektuetan. Administrazioak gaituta ez duena ezin da hemen gaitu.
- **Iraungitzea eta kuotak**: erabiltzen ez diren proiektuak artxibatzeko eta ezabatzeko egun propioak (bestela, zerbitzariarenek balio dute), eragindako proiektuen zerrendarekin; eta erabilitako lekua kuotaren aldean.
- **Ikastetxearen kopiak**: ikastetxeko kontuak, taldeak, proiektuak, adibideak eta ereduak bakarrik dituen kopia bat. Azken 5ak gordetzen dira. Gainerako kopien komando berarekin berrezartzen da, instalazio huts batean (adibidez, ikastetxea bere zerbitzarira eramateko); gero administratzaile bat sortzen da `entrenamodelosml crear-admin` komandoarekin. Ez du administratzaileen pasahitzik.
- **Auditoretza**: bere ikastetxeko jarduera, administrazioaren iragazki berekin (ikus [Auditoretza](#auditoretza)).

Zuzendaritzaren **Panela** orriak bere ikastetxea laburbiltzen du: kontuak, taldeak, proiektuak, erabilitako lekua eta bere proiektuen entrenamendu-ilara. Zuzendaritzak bere ikastetxeko irakasle guztien taldeak eta proiektuak ere ikusten eta kudeatzen ditu.

![Ikastetxearen moduluak eta esportatzaileak](../img/guia/eu/82-centro-modulos.webp)

## Moduluak

![Moduluak instalatzea eta algoritmoen zerrenda](../img/guia/eu/95-admin-modulos.webp)

- **Instalatu modulu bat edo esportatzaile bat**: igo moduluaren karpeta (edo haren fitxategiak erroan) duen .zip bat. `modulo.py` badu, algoritmo bat da; `exportador.py` badu, esportatzaile bat. Kopiatu aurretik egiaztatzen da: bere karpetatik kanpo ezer ez, 50 MB eta 2000 fitxategi gehienez, baliozko manifestua eta integratuetatik desberdina den `id` bat. Instalatutako bertsio bat ordezteko, markatu *Ordeztu instalatuta badago*.
- **Algoritmo** bat desgaituta geratzen da eta haren proba ilaran jartzen da mota bakoitzeko datu sintetikoekin (entrenatzen du, iragartzen du eta, helmugak baditu, eredu eramangarria egiaztatzen du). Gainditzen badu, bere kabuz gaitzen da (`habilitar_al_instalar = false` denean izan ezik); huts egiten badu, desgaituta geratzen da arrazoiarekin.
- Python paketeak falta bazaizkio, errenkadak `pip` bidez zerbitzariaren ingurunean (langileen bera) instalatzeko aukera ematen du eta gero probatzen du. Bertsioa duten pakete-izenak bakarrik onartzen dira (`scikit-learn>=1.3`); pip-en aukeretatik, CUDArik gabeko PyTorch-en indizea (`pip_indice`) eta `--ignore-requires-python` (`pip_ignorar_version_python`) bakarrik. Honela desaktiba daiteke: `[modulos] instalar_dependencias = false`. Manifestuak `paquetes_pip` adieraz dezake pip-erako izena inportaziokoarekin bat ez datorrenean (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- Algoritmo bat **desgaitzeak** ikasleen zerrendatik kentzen du. **Ezabatzeak** (instalatutakoak bakarrik) haren karpeta ezabatzen du; entrenatutako ereduak gorde egiten dira, baina ezin dira probatu ez deskargatu berriro instalatu arte.
- **Esportatzaileak**: desgaitu daitezke (helmuga beste esportatzaile batek hartzen du edo *Deskargak* urratsetik desagertzen da) eta instalatutakoak ezabatu. Bati Python paketeak falta bazaizkio, haren helmugak ez dira agertzen bere errenkadako botoiarekin instalatu arte (elkarrizketa-koadroak zenbat disko hartuko duten esaten du).
- **Modulu esperimentalak** (2.0): «Esaldiak ulertzen ditu», «Plaketarako soinu-detektagailua», ESP-NN eta ESP-DL ez datoz plataformarekin. Deskargatu haien .zip-a biltegiko *releases* ataletik (edo sortu `python modulos-experimentales/empaquetar.py` komandoarekin) eta igo hemen. «Esperimentala» etiketa daramate panelean, algoritmoa aukeratzean eta deskargetan. ESP-DLk PyTorch behar du (CUDArik gabeko bertsioa, 1,2 GB inguru); «Esaldiak ulertzen ditu» moduluak bere esaldi-eredua (433 MB) erabiltzen den lehen aldian deskargatzen du. Ikus `modulos-experimentales/README.md`.
- `ejemplos/modulos/texto_centroide` adibide-modulua `python ejemplos/modulos/empaquetar.py` komandoarekin paketatzen da eta hau guztia probatzeko balio du.

Modulu bat zerbitzariak exekutatzen duen kodea da: instalatu konfiantzazko moduluak bakarrik.

## Zerbitzaria

![Zerbitzariaren egoera eta baliabideen profila](../img/guia/eu/97-admin-servidor.webp)

Prozesadorea, memoria, datuen diskoa, ilara eta bizirik dauden langileak (langile bakoitzak seinale bat ematen du 10 segundotik behin; minutu bat seinalerik gabe igarotzen bada ez da gehiago zenbatzen). 5 segundotik behin eguneratzen da.

**Baliabideen profila**: txikia, ertaina edo handia, nukleoen eta memoriaren arabera gomendatutakoarekin.

| Profila | Gehieneko epokak | Kuota proiektu bakoitzeko | Sarrerak proba bakoitzeko |
|---|---|---|---|
| Txikia (8 GB edo 4 hari baino gutxiago) | 100 | 200 MB | 10 |
| Ertaina | 200 | 500 MB | 20 |
| Handia (32 GB eta 12 hari edo gehiago) | mugarik gabe | 1000 MB | 30 |

Gomendatutako langileak harien erdiak dira, 4 GB langile bakoitzeko eta 8 gehienez. Balio guztiak eskuz alda daitezke (*Pertsonalizatua* profila). Gehieneko epokek algoritmo bakoitzaren epoka-parametroa mugatzen dute (manifestuko `coste.parametro_epocas`). Langile kopurua zerbitzua berrabiaraztean aplikatzen da; gainerakoa, berehala.

**Mugak entrenamendu bakoitzeko**: `config.toml` fitxategiko `[cola]` atalean, `max_minutos` eta `max_memoria_mb` balioek denbora- eta memoria-muga jartzen diote entrenamendu bakoitzari (0, hasierako balioa, mugarik gabe da). Gainditzen duena gelditu egiten da eta huts egindako gisa geratzen da, arrazoia bistan dela. Pausak ez dira kontatzen. Sare batek 1000 MB inguru behar ditu, beraz ez jarri 2000 baino gutxiago. Langileen zerbitzua berrabiaraztean aplikatzen dira.

Paneleko ezarpenak datu-basean gordetzen dira (`ajustes` taula) eta **config.toml fitxategiaren gainetik agintzen dute**. config.toml fitxategian hasierako balioak geratzen dira.

**Bertsio berria:** egunean behin zerbitzariak GitHub-i galdetzen dio zein den argitaratutako azken bertsioa. Instalatutakoa baino berriagoa bada, irakasleen sarrera-orriak esaten du, aldaketak ikusteko esteka batekin. Proba-bertsioek ez dute balio eta ez da daturik bidaltzen. Internetera irteerarik gabe ez dago oharrik. Kentzeko, jarri `avisar_versiones = false`, config.toml fitxategiko `[general]` atalean, eta berrabiarazi zerbitzua.

## Iraungitzea

![Proiektuen iraungitzea](../img/guia/eu/98-admin-caducidad.webp)

Datuen babesagatik (DBEO): proiektuak artxibatzea N egun inor sartu gabe igaro ondoren eta behin betiko ezabatzea M egun artxibatuta egon ondoren. 0 balioak urrats bakoitza desaktibatzen du; desaktibatuta dator. *Ikusi zein proiekturi eragiten dion* aukerak zerrenda erakusten du gorde aurretik. Orduro berrikusten da zerbitzaria martxan dagoen bitartean; *Aplikatu orain* aukerak unean bertan egiten du. Entrenamendu bat martxan edo ilaran duten proiektuak ez dira ukitzen. Kontsolatik: `entrenamodelosml caducidad --revisar` eta `entrenamodelosml caducidad`. Fitxa honetako egunak zerbitzariarenak dira: *Nire ikastetxea* atalean beren egunak finkatzen dituzten ikastetxeek bereak erabiltzen dituzte.

## Babeskopiak

![Babeskopiak](../img/guia/eu/99-admin-copias.webp)

Kopia bat `<datos>/copias/` karpetako .zip bat da, datu-basearekin (kopia logiko bat, taulaz taula, SQLite eta MySQLrako balio duena) eta proiektuen eta instalatutako modulu eta esportatzaileen fitxategiekin. Ez ditu cacheak, aurrez entrenatutako sareak, erregistroak (auditoriakoak ere ez) ez aldi baterakoak barne hartzen.

- Paneletik: sortu (aurrerapen-barrarekin), deskargatu eta ezabatu. Aukerako eguneroko kopia hautatutako orduan, azken N kopiak gordez.
- Kontsolatik: `entrenamodelosml copia crear`, `copia listar`.
- **Leheneratu** kontsolatik bakarrik, zerbitzua geldirik dela: `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Instalazio huts bat izan behar du (edo `--forzar`, dagoena ezabatzen duena). Aurreko bertsio bateko kopia instalazio berri batean berrezartzen da: eskema errenkadak kargatu aurretik eguneratzen da.

## Datu-basea

![MySQL edo MariaDB-ra migratzea](../img/guia/eu/100-admin-bd.webp)

SQLiterekin, panelak MySQLra edo MariaDBra migratzeko aukera ematen du:

1. Sortu datu-base huts bat eta erabiltzaile bat:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. *Datu-basea* atalean, idatzi datuak eta sakatu *Probatu konexioa* eta gero *Migratu*. Eskema sortzen da, taula guztiak kopiatzen dira eta errenkadarik falta ez dela egiaztatzen da. SQLite ez da ukitzen. Datu-basea beste aplikazio batzuekin partekatzen bada, idatzi taulentzako aurrizki bat (adibidez, `ml_`): ikus [MySQL root gabe](installation-existing-server.md#4-kasua-mysql-root-gabe-dagoeneko-sortutako-datu-base-batekin).
3. Jarri panelak erakusten dituen lerroak config.toml fitxategiko `[base_datos]` atalean eta berrabiarazi zerbitzua.

Egin eskolarik ez dagoenean: kopian zehar aldatzen dena ez da MySQLra pasatzen. Kontsolatik: `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (`--prefijo ml_` aukerarekin, behar bada).

## Auditoretza

![Instalazio osoaren auditoretza](../img/guia/eu/101-admin-auditoria.webp)

Erabiltzaile bakoitzak zer egin duen, noiz eta zein IP helbidetatik. Administrazioak instalazio osoa ikusten du; zuzendaritzak, *Nire ikastetxea → Auditoretza* atalean, bere ikastetxekoa bakarrik.

### Bilatu

Iragazki **guztiak** betetzen dituzten erregistro berrienak erakusten dira. Iragazkirik gabe, azkenak.

| Iragazkia | Zer bilatzen duen |
| --- | --- |
| Profila | Administrazioa, zuzendaritza, irakaslea, ikasleak, sistema (ataza automatikoak eta kontsola) edo ezezaguna (sartzera iritsi ez zen norbait) |
| Erabiltzailea | Erabiltzaile-izenaren zati bat, maiuskulak eta azentuak bereizi gabe. Ikasleek ez dute konturik: haien «erabiltzailea» proiektuaren izena da |
| Ikastetxea | Bat, edo *Bat ere ez (zerbitzari osoa)* inongo ikastetxerena ez denerako. Administrazioan bakarrik |
| Taldea | Taldearen izenaren zati bat |
| Modulua | Algoritmoaren edo esportatzailearen izenaren edo `id`-aren zati bat |
| Jarduera | Gertaera jakin bat (*Eredua ezabatuta*) edo kategoria oso bat (*Entrenamenduak eta ereduak (dena)*) |
| Egun honetatik, egun honetara | Bi egunak barne, zure ordenagailuko orduan |
| Gehieneko erregistroak | 10, 20, 50, 100, 200, 500 edo 1000. Gehiago badaude, taularen gainean esaten du |

Zutabeen izenburuek erakutsitako erregistroak ordenatzen dituzte. Iragazkiak saioa itxi arte gogoratzen dira. Saiatu eta egin ez zena gorriz agertzen da, *Ez da egin* gisa, arrazoiarekin.

### Zer erregistratzen den

| Kategoria | Gertaerak |
| --- | --- |
| Sarbideak | Sarrerak, huts egindako sarrerak, irteerak, pasahitz- eta profil-aldaketak, baimenik gabeko sarbideak |
| Kontuak, ikastetxeak eta taldeak | Sortu, aldatu eta ezabatu |
| Proiektuak | Sortu, ireki (irakasleak, zuzendaritza eta administrazioa), aldatu, artxibatu, berrezarri, ezabatu eta esportatu |
| Klaseak eta adibideak | Klaseak sortu, aldatu eta ezabatu; adibideak gehitu, mugitu, zakarrontzira bota, berrezarri eta ezabatu, adibide kopuruarekin |
| Entrenamenduak eta ereduak | Entrenamendu bakoitza eskatzea, pausatzea, berrabiaraztea, bertan behera uztea eta nola amaitzen den; ereduak aldatzea, ezabatzea, probatzea eta deskargatzea |
| Moduluak eta esportatzaileak | Instalatu, ezabatu, gaitu, desgaitu eta egiaztatu; haien paketeak instalatu |
| Zerbitzaria eta kopiak | Ezarpenak, iraungitzea, kopiak eta datu-basearen migrazioa |

- **Ez dira gordetzen** pasahitzak, ez adibideen edukia, ez probatzen dena. Aldaketa batetik zein eremu aldatu den apuntatzen da, ez balioa.
- Zerrendak eta fitxak kontsultatzea ez da erregistratzen. Eredu beraren jarraiko probak elkartu egiten dira (minutuko bat), eta proiektu bat irekitzen den aldiak ere bai (10 minutuko bat).
- Zuzendaritzak, gainera, administrazioak bere ikastetxean egiten duena ikusten du. Hainbat ikastetxetan dagoen proiektu-izen batekin huts egindako sarrera bat ezin zaio inongo ikastetxeri egotzi: administrazioak bakarrik ikusten du.
- Erregistro batek orduko izenak gordetzen ditu, kontua edo taldea jada existitzen ez bada ere.

### Fitxategiak

Erregistroak `<datos>/registros/` karpetako testu-fitxategiak dira, hileko bat: `auditoria-AAAA-MM.log`. Lerro bakoitza JSON formatuko gertaera bat da, ordua UTCn duela, beraz edozein tresnarekin irakur daitezke:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

Paneletik ezin dira aldatu ez ezabatu. 12 hilabete oso gordetzen dira oraingoaz gain; `config.toml` fitxategian aldatzen da eta berrabiaraztean aplikatzen da:

```toml
[auditoria]
conservar_meses = 12   # 0 = beti
```

Erabiltzaile-izenak eta IP helbideak dituzte, datu pertsonalak direnak: ez gorde behar baino denbora gehiagoz eta azaldu *Baldintzak eta pribatutasuna* orrian (atal bat badu dagoeneko; epea aldatzen baduzu, aldatu han ere). Segurtasun-kopiek ez dituzte barne hartzen: aparte gordetzeko, kopiatu fitxategiak. Auditoretza 2.0 bertsioa instalatzean hasten da (2.0.0rc3, proba-bertsioak erabili bazenituen); ez dago lehenagoko erregistrorik.
