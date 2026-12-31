# 2. jarduera. Zein edukiontzitara doa?

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../actividades/02-reciclaje-imagenes.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 2tik 4ra · **Iraupena:** 50 minutuko 3 saio · **Taldekatzea:** 3 edo 4 laguneko taldeak · **Proiektu mota:** irudiak

Talde bakoitzak hondakin bat zein edukiontzitara doan kamerarekin ezagutzen duen eredu bat entrenatzen du. Gero web-orri batean edo mugikorreko aplikazio batean erabiltzen du. Jarduerak datuen aniztasunaz, «ezer ez» klaseaz eta nahasmen-matrizeaz hitz egiteko balio du.

## Helburuak

- Irudi-multzo askotarikoa eta orekatua biltzea.
- Klase bakoitzeko asmatzeak eta nahasmen-matrizea interpretatzea.
- Datu-multzo baten alborapenak ezagutzea (hondoa, argia, errepikatutako objektuak).

## Prestaketa

- Irudien proiektu bat talde bakoitzeko.
- Web-kamera duten ordenagailuak (edo eramangarriak). Plataformaren helbideak `https://` hasiera izan behar du kamerak funtziona dezan.
- Mota bakoitzeko hondakin garbiak: latak, brikak, plastikozko botilak, papera eta kartoia, plastikozko edo marraztutako fruta-azalak... 5 edo 6 objektu desberdin inguru klase bakoitzeko.
- Aukeran, 3. saiorako: Android mugikorrak, [MIT App Inventor](https://ai2.appinventor.mit.edu) eta MIT AI2 Companion aplikazioarekin.

Proiekturako jarraibideak (kopiatu eta itsatsi):

```markdown
## Erronka: zein edukiontzitara doa?

Klaseak: **horia** (ontziak), **urdina** (papera eta kartoia), **marroia** (organikoa) eta **ezer_ez** (mahai hutsa).

1. Egin klase bakoitzeko **30 argazki** **Kamera** erabiliz (erabili segida eta mugitu objektua).
2. Erabili **objektu desberdinak** eta aldatu hondoa eta argia noizean behin.
3. Entrenatu *Irudi-ezagutzailea (MobileNet)* erabiliz.
4. Begiratu **fitxa**: zein klase nahasten ditu?
```

## 1. saioa: irudiak bildu

1. **(10 min) Hasiera.** Erakutsi lata bat eta galdetu: nola daki pertsona batek horira doala? Koloreagatik, formagatik, materialagatik? Zer ikusi beharko luke ordenagailu batek?
2. **(30 min) Argazkiak.** Talde bakoitzak klaseak sortzen ditu eta argazkiak ateratzen ditu kamerarekin. Banatu rolak: nork eusten duen, nork ateratzen duen eta nork berrikusten duen. Azpimarratu **ezer_ez** klasea: hura gabe, ereduak beti edukiontzi bat esango du, aurrean ezer ez badago ere.
3. **(10 min) Berrikuspena.** Ezabatu mugitutako argazkiak edo objektua ikusten ez dutenak (hautapena eta **Zakarrontzia**).

## 2. saioa: entrenatu, neurtu eta hobetu

1. **(10 min) Entrenatu** MobileNet-ekin. Entrenatzen ari den bitartean, begiratu ilara zure **Panela** atalean: hainbat talde daude aldi berean.
2. **(15 min) Fitxa irakurri.**
   - Zein da ereduaren asmatze-ehunekoa eta zenbat argazkirekin neurtu da?
   - **Nahasmen-matrizean**, errenkada bakoitza benetako klasea da eta zutabe bakoitza ereduaren erantzuna. Zein klase nahasten ditu? Zentzurik al du (brik batek eta kartoizko kutxa batek elkarren antza dute)?
3. **(15 min) Ikusi ez duenarekin probatu.** **3. Probak** atalean, kamera zuzenean erabiliz, erabili argazkietan ez zeuden objektuak eta apuntatu zer gertatzen den. Gero, trukatu mahaia beste talde batekin: beste hondo bat eta beste argi bat.
4. **(10 min) Hobetu.** Gehitu huts egiten duten kasuen argazkiak, entrenatu berriro eta alderatu bi ereduak.

## 3. saioa: kanpoan erabili

Aukeratu bi aukeretako bat:

- **Web-orria (errazagoa):** **4. Deskargak → Web-orria (HTML)** atalean, deskargatu orria eta ireki klik bikoitzarekin. Konexiorik gabe dabil, ordenagailuaren kamerarekin. Erronka: inprimatu edukiontzien kartelak eta egiaztatu orriak asmatzen duen etxetik ekarritako hondakinekin.
- **App Inventor (osatuagoa):** **4. Deskargak → App Inventor** atalean, inportatu `.aia` adibide-aplikazioa, probatu Companion-ekin eta aldatu, klasearen arabera pantailaren kolorea alda dezan eta edukiontzia ozen esan dezan (`TextToSpeech`).

**(15 min) Bateratze-lana:**

- Zein taldek lortu du objektu berriekin hobekien dabilen eredua? Zer egin zuen desberdin?
- «horia» klaseko argazki guztiak lata gorriak badira, zer ikasi du benetan ereduak?
- Erabiliko zenukete eredu hau benetako birziklatze-planta batean? Zer beharko litzateke?

## Haratago joateko

- *MobileNet 96 px* erabiliz entrenatzea eta kameradun ESP32-S3 plaka batera eramatea (adibidez, XIAO ESP32S3 Sense). **Deskargak** ataleko jarraibideek ordenagailuan nola konpilatu azaltzen dute.
- *Adibideen antzekoa (k auzokide)* probatzea, MobileNet-ekin entrenatu ondoren ia berehalakoa dena, eta zergatik den eztabaidatzea.

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Datu-multzoa | Klase orekatuak, objektu eta hondo askotarikoak, «ezer ez» klasea | Argazki gutxi, objektu bakarra klase bakoitzeko edo «ezer ez» gabe |
| Interpretazioa | Nahasmen-matrizea adibideekin azaltzen du | Ehuneko osoa bakarrik begiratzen du |
| Hobekuntza | Alborapen bat antzematen du eta datu berriekin zuzentzen du | Entrenamendua aldaketarik gabe errepikatzen du |
| Erabilera | Orriak edo aplikazioak hondakin berriekin funtzionatzen dute | Argazkietako objektuekin bakarrik funtzionatzen du |
| Talde-lana | Rolak banatuta eta txandakatuta | Pertsona batek egiten du dena |
