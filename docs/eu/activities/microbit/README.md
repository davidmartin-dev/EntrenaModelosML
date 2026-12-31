# micro:bit V2 plakako jarduerak (esperimentala)

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/microbit/README.md) bat ez badator, jatorrizkoa da baliozkoa.

Bost jarduera, Micro:bit Fundazioaren [CreateAI proiektuetatik](https://microbit.org/projects/make-it-code-it/) egokituak. Plakak datuak biltzen ditu, plataformak eredua entrenatzen du eta plakak bakarrik erabiltzen du, ordenagailurik eta internetik gabe.

| Jarduera | Sentsoreak | Klaseak | Maila | Saioak |
| --- | --- | --- | --- | --- |
| [1. Ariketa-tenporizadorea](1-exercise-timer.md) | Azelerometroa | Ariketa, Ariketarik gabe | DBH 1-2 | 2 |
| [2. Jarduera-tenporizadorea](2-activity-timer.md) | Azelerometroa | Oinez, Saltoka, Geldirik | DBH 1-3 | 2 |
| [3. Lagun ipuin-kontalaria](3-storytelling-friend.md) | Azelerometroa | Saltoka, Itzulipurdika, Lotan | DBH 1-2 | 2-3 |
| [4. Argi-etengailua](4-light-switch.md) | Azelerometroa eta mikrofonoa | Txaloa, Agurra, Geldirik | DBH 2-4 | 2-3 |
| [5. Kirol-erregistroa](5-sports-logger.md) | Azelerometroa | Geldirik, Oinez, Korrika | DBH 3tik Batxilergora | 3 |

Hasi 1.arekin: bi klase bakarrik ditu eta kronometro batekin egiaztatzen da. 4.a da zailena, keinuak laburrak direlako.

**Behar da:** taldeko, micro:bit V2 bat USB kablearekin, pila-kutxa eta uhal bat edo goma bat, eta internet duen ordenagailu bat MakeCode irekitzeko. Administratzaileak «micro:bit V2rako zuhaitza» eta «micro:bit V2 (MakeCode)» moduluak instalatuta izan behar ditu (ikus [micro:biten gida](../../microbit.md)).

## Urrats komunak

1. **Sortu proiektua**, **Zenbakiak (sentsoreak)** motakoa, eta klaseak, fitxako izen zehatzekin. Programak erabiltzen ditu.
2. **Deskargatu erregistro-programa** **Erregistratu micro:bitekin** botoiarekin: plaka bat eta fitxako sentsoreak bakarrik. Inportatu MakeCoden eta kargatu plakan.
3. **Grabatu.** Jarri plaka, aukeratu klasea **B** botoiarekin eta sakatu **A**: 10 errenkada grabatzen ditu, bat segundoko. Egin gutxienez **3 txanda klase bakoitzeko**. Hasi mugimendua A sakatu aurretik, edo eskatu beste pertsona bati sakatzeko.
4. **Pasatu errenkadak.** Konektatu plaka, deskargatu **MY_DATA.HTM** fitxategiko CSVa eta inportatu proiektuan. Gorde fitxategia.
5. **Grabatu probako errenkadak.** Ezabatu gordetakoa (**A+B** bi aldiz) eta grabatu **beste txanda 1 klase bakoitzeko**, hobe beste pertsona batekin. Deskargatu bigarren CSV hau, baina **ez inportatu**.
6. **Entrenatu** **micro:bit V2rako zuhaitza** algoritmoarekin, behin zuhaitz batekin eta behin baso txikiarekin. Irakurri fitxako **Egiaztapenak**.
7. **Neurtu asmatutakoak.** **3. Probak** atalean, aukeratu eredua, markatu **Alderatu beste eredu batekin** eta igo bigarren CSVa **Probatu .csv fitxategi bat** aukerarekin. Klase bakoitzaren asmatutakoen taula bat agertzen da eta, azpian, huts egiten dituen errenkadak.
8. **Eraman plakara.** **4. Deskargak** atalean, deskargatu **micro:bit V2 (MakeCode)** eta inportatu MakeCoden.
9. **Jarri programa.** MakeCoden, sakatu **JavaScript**, ezabatu `main.ts` fitxategiko guztia, itsatsi fitxako programa eta itzuli **Blokeak** fitxara. Sakatu **Deskargatu** plakan kargatzeko.

MakeCodek `ClaseML.Saltoka` bezalako izen bat gorriz markatzen badu, proiektuaren klaseak beste izen bat du. Idatzi `ClaseML.` eta aukeratu zerrendako izen zuzena. Espazioak desagertu egiten dira: «Ariketarik gabe» `ClaseML.AriketarikGabe` da.

**Ereduak huts egiten badu,** begiratu zein klase nahasten dituen, ezabatu gaizki grabatutako errenkadak eta grabatu klase horietako gehiago. Gero, entrenatu, deskargatu eta itsatsi programa berriro.

## CreateAIrekin alderatu

[micro:bit CreateAI](https://createai.microbit.org) tresnak gauza bera egiten du neurona-sare batekin eta azelerometroarekin bakarrik. Bi tresnak alderatzea amaitzeko jarduera ona da, eta plataforma hau hobetzen laguntzen du.

CreateAIk Chrome edo Edge behar du, eta [Bluetooth duen plaka bat edo hura gabeko bi plaka](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Erabili klase berak, pertsona bera, plakaren kokapen bera eta grabatutako segundo kopuru bera bietan.
2. Entrenatu bietan eta kargatu eredu bakoitza plakan, bata bestearen ondoren.
3. Idatzi zerrenda nahasi bat klase bakoitzaren 10 errepikapenekin. Pertsona batek irakurtzen du, beste batek mugimendua egiten du 3 segundoz eta beste batek plakak erantzuten duena apuntatzen du.
4. Errepikatu zerrenda bera beste ereduarekin.

| Klasea | Asmatutakoak EntrenaModelosMLrekin | «Ez dakit» | Asmatutakoak CreateAIrekin | Erantzunik gabe |
| --- | --- | --- | --- | --- |
| | 10etik | | 10etik | |
| | 10etik | | 10etik | |
| | 10etik | | 10etik | |

10 errepikapenekin, asmatutako baten edo biren aldea kasualitatea izan daiteke.

Bateratze-lanerako: zeinek erantzuten du lehenago? Zeinek azaltzen du zergatik erabakitzen duen? Non geratzen dira datuak bakoitzean?

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Datuak | 30 errenkada edo gehiago klaseko, askotarikoak eta plaka beti berdin jarrita | Errenkada gutxi edo guztiak berdinak |
| Proba | Ereduak ikusi ez dituen errenkadekin neurtzen du eta hutsak azaltzen ditu | Fitxako ehunekoa bakarrik begiratzen du |
| Programa | Plakan funtzionatzen du eta aldaketa propio bat du | Programa aldaketarik gabe erabiltzen du |
| Hausnarketa | Ereduak zer ezin duen ezagutu eta zergatik azaltzen du | Huts egiten duela dio, zergatik azaldu gabe |
