# CyberPi plakako jarduerak (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/cyberpi/README.md) bat ez badator, jatorrizkoa da baliozkoa.

Lau jarduera Makeblocken CyberPirako. Plakak datuak biltzen ditu, plataformak eredua entrenatzen du eta plakak bakarrik erabiltzen du, ordenagailurik eta internetik gabe. Fitxa bakoitzak programa blokeekin eta Pythonen dakar: aukeratu bat.

| Jarduera | Materiala | Klaseak | Maila | Saioak |
| --- | --- | --- | --- | --- |
| [1. Ariketa-tenporizadorea](1-exercise-timer.md) | Plaka bakarrik | Ariketa, Atsedena | DBH 1-2 | 2 |
| [2. Kutxa zaindua](2-guarded-box.md) | Distantzia eta argia | Itxita, Irekita, Eskua barruan | DBH 1-3 | 2 |
| [3. Landarea ureztatu behar dut?](3-watering.md) | Lurzoruaren hezetasuna eta argia | Ureztatu, Itxaron, Ez ureztatu | DBH 2-4 | 2-3 |
| [4. Aginduak koloretako objektu batekin](4-colour-commands.md) | Smart Camera | Ezkerra, Eskuina, Hurbil, Ezer ez | DBH 3tik Batxilergora | 3 |

Hasi 1.arekin, ez baitu modulurik behar. 4.a **benetako Smart Camera batekin probatu gabe** dago: probatu zuk klasera eraman aurretik.

**Beste sentsore batzuk dituzu?** Aldatu fitxakoak. Erregistro-programa eta eredua bere kabuz egokitzen dira aukeratzen dituzunetara. Erabili klase batetik bestera argi aldatzen den bat.

**Behar da:** taldeko, CyberPi bat USB kablearekin, fitxako moduluak eta Chrome edo Edge eta internet dituen ordenagailu bat mBlock irekitzeko. Plaka kablerik gabe erabiltzeko, bateria bat. Administrazioak «CyberPi (mBlock)» modulua instalatuta izan behar du (ikus [CyberPiren gida](../../cyberpi.md)).

**Blokeekin programatzeko**, irakasleek aurretik luzapena instalatzen dute Makeblock kontu batekin (ikus [Blokeekin](../../cyberpi.md#blokeekin)). Argitaratuta ez dagoen bitartean, instalatu zuen kontuarekin bakarrik funtzionatzen du. Pythonekin ez da konturik behar proiektua irekitzeko.

## Urrats komunak

1. **Sortu proiektua**, **Zenbakiak (sentsoreak)** motakoa, eta klaseak, fitxako izen zehatzekin. Programak erabiltzen ditu.
2. **Deskargatu erregistroa** **Erregistratu CyberPirekin** botoiarekin: markatu fitxako sentsoreak bakarrik. Deskargatu `lector.html` ere bai.
3. **Igo erregistroa** ide.mblock.cc orritik, **Igo** moduan. Deskonektatu plaka mBlocken, kablea kendu gabe, eta konektatu `lector.html` orrian.
4. **Egiaztatu sentsoreak** pantailan. Konektatu gabeko sentsore batek 0 markatzen du: ukitu edo estali eta begiratu aldatzen den.
5. **Grabatu.** Aukeratu klasea joystickarekin eta sakatu **B**: 10 errenkada grabatzen ditu, bat segundoko. Egin gutxienez **3 txanda klase bakoitzeko**, eta aldatu zerbait bakoitzean. Errepikatutako errenkadak baztertu egiten dira inportatzean.
6. **Inportatu.** Gorde CSVa irakurgailuan eta inportatu proiektuan.
7. **Grabatu probako errenkadak.** Deskonektatu kablea eta konektatu berriro plaka zerotik has dadin, birkargatu irakurgailuaren orria, konektatu eta grabatu **beste txanda 1 klase bakoitzeko**, hobe beste pertsona batekin. Gorde bigarren CSV hau, baina **ez inportatu**.
8. **Entrenatu** **Erabaki-zuhaitza** eta **Ausazko basoa** algoritmoekin.
9. **Neurtu asmatutakoak.** **3. Probak** atalean, aukeratu eredu bat, markatu **Alderatu beste eredu batekin** eta igo bigarren CSVa. Klase bakoitzaren asmatutakoen taula bat agertzen da.
10. **Eraman plakara.** **4. Deskargak** atalean, bilatu **CyberPi (mBlock)** eta aukeratu **Python** edo **Blokeak**.
    - **Python:** ireki `.mblock` fitxategia eta ordeztu `al_empezar` eta `en_cada_medida` fitxakoekin. Ez ukitu gainerakoa.
    - **Blokeak:** ireki mBlock luzapenarekin, muntatu fitxako programa eta itsatsi `eredua.txt` fitxategiko testua **erabili eredua** blokean.

Plakak klasea ondo erakusten badu baina zure programak ezer egiten ez badu, begiratu nola idatzi duzun izena. Pythonen azentu eta ñ gabe doa, pantailan agertzen den bezala.

**Ereduak huts egiten badu,** begiratu zein klase nahasten dituen eta grabatu horietako errenkada gehiago. Gero, entrenatu eta eraman eredua berriro plakara.

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Datuak | 25 errenkada desberdin edo gehiago klaseko, askotariko egoerekin | Errenkada gutxi edo ia berdinak |
| Proba | Ereduak ikusi ez dituen errenkadekin neurtzen du eta hutsak azaltzen ditu | Fitxako ehunekoa bakarrik begiratzen du |
| Programa | Plakan funtzionatzen du eta aldaketa propio bat du | Programa aldaketarik gabe erabiltzen du |
| Hausnarketa | Ereduak zer ezin duen ezagutu eta zergatik azaltzen du | Huts egiten duela dio, zergatik azaldu gabe |
