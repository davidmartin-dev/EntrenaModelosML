# Arduino UNO R4 WiFi kitaren jarduerak (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-arduino/README.md) bat ez badator, jatorrizkoa da baliozkoa.

Lau jarduera eskolako kiterako. Plakak kitaren moduluekin neurtzen du, plataformak eredua entrenatzen du eta plakak bakarrik erabiltzen du, ordenagailurik eta internetik gabe.

| Jarduera | Sentsoreak | Klaseak | Maila | Saioak | Kitaren egoera |
| --- | --- | --- | --- | --- | --- |
| [1. Bere burua ezagutzen duen kuboa](1-cube.md) | Azelerometroa | Aurpegia 1etik Aurpegia 6ra, Astindu | DBH 1-3 | 2-3 | 6, El cubo inteligente |
| [2. Nola dago gela?](2-classroom.md) | Argia eta soinua tonuka | Hutsik, Isilik, Taldeka, Jolasaldia | DBH 2-4 | 2-3 | 2, Medidor de luz del aula |
| [3. Ondo dago makina?](3-machine.md) | Azelerometroa eta soinua tonuka | Geldituta, Normala, Desorekatuta | DBH 4tik Batxilergora | 3 | Berria |
| [4. Zer da soinu hori?](4-sounds.md) | Soinua tonuka | Txaloa, Txistua, Ahotsa, Isiltasuna, Gelako zarata | DBH 3tik Batxilergora | 2-3 | Berria |

Hasi 1.arekin: sentsore bakarra erabiltzen du eta begi hutsez egiaztatzen da.

Kitaren egoerak [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html) orrikoak dira, gaztelaniaz. Han ikasleek arauak idazten dituzte; hemen eredu batek ikasten ditu. Bi soluzioak alderatzea fitxa bakoitzaren galderarik onena da.

**Behar da:** taldeko, kita, datuetarako USB kable bat eta Arduinoren IDEa eta Chrome edo Edge dituen ordenagailu bat. Plaka kablerik gabe erabiltzeko, USB bateria bat. Administrazioak «Arduino kitarako zuhaitza» eta «Arduino UNO R4 WiFi kita» moduluak instalatuta izan behar ditu (ikus [kitaren gida](../../arduino-kit.md)).

## Urrats komunak

1. **Sortu proiektua**, **Zenbakiak (sentsoreak)** motakoa, eta klaseak, fitxako izenekin eta ordenan. Programak erabiltzen ditu.
2. **Deskargatu erregistroa** **Erregistratu Arduino kitarekin** botoiarekin: markatu fitxako sentsoreak bakarrik, eta potentziometroa, sakagailua eta pantaila badituzu.
3. **Konektatu** modulu bakoitza `conexiones.html` orriak dioen bezala, plaka korronterik gabe, eta igo programa.
4. **Egiaztatu sentsoreak** `lector.html` orriko grafikoan: bat mugitzen edo estaltzen baduzu, aldatu egin behar du.
5. **Grabatu.** Aukeratu klasea eta grabatu: 10 errenkada dira, bat segundoko. Egin gutxienez **3 txanda klase bakoitzeko** eta aldatu zerbait bakoitzean.
6. **Inportatu.** Gorde CSVa irakurgailuan eta inportatu proiektuan. Errepikatutako errenkadak baztertu egiten dira.
7. **Grabatu probako errenkadak.** Sakatu **Ezabatu plaka** eta grabatu **beste txanda 1 klase bakoitzeko**, hobe beste pertsona batekin. Gorde bigarren CSV hau, baina **ez inportatu**.
8. **Entrenatu** **Arduino kitarako zuhaitza** algoritmoarekin, behin zuhaitz batekin eta behin basoarekin.
9. **Neurtu asmatutakoak.** **3. Probak** atalean, aukeratu eredu bat, markatu **Alderatu beste eredu batekin** eta igo bigarren CSVa. Klase bakoitzaren asmatutakoen taula bat agertzen da.
10. **Begiratu nola erabakitzen duen** ereduaren fitxan: zein neurriri buruz galdetzen du lehenengo?
11. **Eraman plakara.** **4. Deskargak** atalean, deskargatu **Eskolako Arduino kita (UNO R4 WiFi)**. Programaren «zure zatia» atalean, ordeztu `alEmpezar` eta `enCadaMedida` fitxakoekin. Ez ukitu gainerakoa.

IDEak `CLASE_ASTINDU` bezalako izen bat existitzen ez dela badio, proiektuaren klaseak beste izen bat du. Izen zuzenak programaren `enum` lerroan daude, azenturik eta espaziorik gabe.

**Ereduak huts egiten badu,** begiratu zein klase nahasten dituen eta grabatu horietako errenkada gehiago. Gero, entrenatu eta eraman eredua berriro plakara.

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Datuak | 25 errenkada desberdin edo gehiago klaseko, askotariko egoerekin | Errenkada gutxi edo ia berdinak |
| Proba | Ereduak ikusi ez dituen errenkadekin neurtzen du eta hutsak azaltzen ditu | Fitxako ehunekoa bakarrik begiratzen du |
| Programa | Plakan funtzionatzen du eta aldaketa propio bat du | Programa aldaketarik gabe erabiltzen du |
| Hausnarketa | Eredua «baldin... orduan» arau batekin alderatzen du eta bakoitza noiz komeni den esaten du | Huts egiten duela dio, zergatik azaldu gabe |
