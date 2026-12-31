# micro:bit V2 kitaren jarduerak (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-microbit/README.md) bat ez badator, jatorrizkoa da baliozkoa.

Bost jarduera eskolako kiterako. Plakak kitaren moduluekin eta bere sentsoreekin neurtzen du, plataformak eredua entrenatzen du eta plakak kitaren irteerak bakarrik mugitzen ditu, ordenagailurik eta internetik gabe.

| Jarduera | Sentsoreak | Klaseak | Maila | Saioak | Kitaren egoera |
| --- | --- | --- | --- | --- | --- |
| [1. Abisatzen duen loreontzia](1-plant-pot.md) | Lurraren hezetasuna eta LDR argia | Ondo, Ura behar du, Eguzki gehiegi | DBH 1-3 | 2-3 | 6, La maceta inteligente |
| [2. Nork ukitzen duen nabaritzen duen kutxa](2-box.md) | Azelerometroa, bibrazioa eta LDR argia | Atsedenean, Mugitzen dute, Kolpatzen dute, Irekita | DBH 1-3 | 2-3 | 5, Alarma para una caja secreta |
| [3. Hobeto aparkatu](3-parking.md) | Ultrasoinuak | Geldirik, Poliki dator, Azkar dator, Badoa | DBH 2-4 | 2 | 9, Aparcar con el oído |
| [4. Keinuak joystickarekin](4-joystick.md) | Joysticka | Geldirik, Zirkulua, Sigi-saga, Astindua | DBH 1-4 | 2 | 10, Atrapa la moneda |
| [5. Gelako soinuak](5-sounds.md) | Plakaren mikrofonoa, tonuka | Txaloa, Txistua, Ahotsa, Isiltasuna, Gelako zarata | DBH 3tik Batxilergora | 2-3 | Berria |

Hasi 4.arekin, modulu bat bakarrik behar baitu eta minutu gutxitan grabatzen baita. 5.erako nahikoa da plaka, nahiz eta led-zerrendak ikusgarriagoa egiten duen.

Kitaren egoerak [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html) orrikoak dira, gaztelaniaz eta Lehen Hezkuntzako 6. mailarako pentsatuak. Han ikasleek arauak idazten dituzte; hemen eredu batek ikasten ditu, eta horregatik fitxa hauek DBHrako eta Batxilergorako dira. Bi soluzioak alderatzea fitxa bakoitzaren galderarik onena da.

**Behar da:** taldeko, kita hedapen-plakaren pilekin, datuetarako USB kable bat eta Chrome edo Edge eta internet dituen ordenagailu bat MakeCode irekitzeko. Administrazioak «micro:bit kitarako zuhaitza» eta «micro:bit V2 kita» moduluak instalatuta izan behar ditu (ikus [kitaren gida](../../microbit-kit.md)).

## Urrats komunak

1. **Sortu proiektua**, **Zenbakiak (sentsoreak)** motakoa, eta klaseak, fitxako izen zehatzekin. Programak erabiltzen ditu.
2. **Deskargatu erregistroa** **Erregistratu micro:bit kitarekin** botoiarekin: markatu fitxako sentsoreak bakarrik.
3. **Konektatu** modulu bakoitza `conexiones.html` orriak dioen bezala, hedapen-plaka itzalita eta USB kablerik gabe. Gero, piztu pilak, inportatu `.mkcd` fitxategia MakeCoden, deskargatu plakara eta itxi fitxa hori.
4. **Egiaztatu sentsoreak** `lector.html` orriko grafikoan: bat erabiltzen baduzu, aldatu egin behar du.
5. **Grabatu.** Aukeratu klasea **B** botoiarekin eta sakatu **A**, edo egin irakurgailutik: 10 errenkada grabatzen ditu, bat segundoko. Egin gutxienez **3 txanda klase bakoitzeko** eta aldatu zerbait bakoitzean.
6. **Inportatu.** Gorde CSVa irakurgailuan eta inportatu proiektuan. Errepikatutako errenkadak baztertu egiten dira.
7. **Grabatu probako errenkadak.** Sakatu **Ezabatu plaka** eta grabatu **beste txanda 1 klase bakoitzeko**, hobe beste pertsona batekin. Gorde bigarren CSV hau, baina **ez inportatu**.
8. **Entrenatu** **micro:bit kitarako zuhaitza** algoritmoarekin, behin zuhaitz batekin eta behin basoarekin.
9. **Neurtu asmatutakoak.** **3. Probak** atalean, aukeratu eredu bat, markatu **Alderatu beste eredu batekin** eta igo bigarren CSVa. Klase bakoitzaren asmatutakoen taula bat agertzen da.
10. **Begiratu nola erabakitzen duen** ereduaren fitxan: zein neurriri buruz galdetzen du lehenengo?
11. **Eraman plakara.** **4. Deskargak** atalean, deskargatu **Eskolako micro:bit kita (V2, MakeCode)** eta inportatu bere `.mkcd` fitxategia. Haren `conexiones.html` orriak irteera bakoitza non doan esaten du. Sakatu **A** plakan probatzeko.
12. **Jarri programa.** MakeCoden, sakatu **JavaScript**, ezabatu `main.ts` fitxategiko guztia, itsatsi fitxako programa eta itzuli **Blokeak** fitxara. Sakatu **Deskargatu** plakan kargatzeko.

MakeCodek `ClaseML.Geldirik` bezalako izen bat gorriz markatzen badu, proiektuaren klaseak beste izen bat du. Idatzi `ClaseML.` eta aukeratu zerrendako izen zuzena. Espazioak desagertu egiten dira: «Ura behar du» `ClaseML.UraBeharDu` da.

**Ereduak huts egiten badu,** begiratu zein klase nahasten dituen eta grabatu horietako errenkada gehiago. Gero, entrenatu, deskargatu eta itsatsi programa berriro.

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Datuak | 25 errenkada desberdin edo gehiago klaseko, askotariko egoerekin | Errenkada gutxi edo ia berdinak |
| Proba | Ereduak ikusi ez dituen errenkadekin neurtzen du eta hutsak azaltzen ditu | Fitxako ehunekoa bakarrik begiratzen du |
| Programa | Plakan funtzionatzen du eta aldaketa propio bat du | Programa aldaketarik gabe erabiltzen du |
| Hausnarketa | Eredua «baldin... orduan» arau batekin alderatzen du eta bakoitza noiz komeni den esaten du | Huts egiten duela dio, zergatik azaldu gabe |
