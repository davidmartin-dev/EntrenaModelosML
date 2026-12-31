# 1. jarduera. Ulertzen duen laguntzaile bat

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../actividades/01-asistente-texto.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 1 eta 2 · **Iraupena:** 50 minutuko 2 saio · **Taldekatzea:** binaka · **Proiektu mota:** testuak

Ikasleek esaldi baten asmoa ezagutzen duen eredu bat entrenatzen dute (agurtu, despeditu, laguntza eskatu edo eskerrak eman). Gero, idazten zaionaren arabera erantzuten duen pertsonaia bat programatzen dute TurboWarp-en.

## Helburuak

- Eredu batek adibideetatik ikasten duela eta ikusi ez duenarekin huts egiten duela ulertzea.
- Eredu bat entrenatzea, probatzea eta erabiltzea bereiztea.
- Eredu baten konfiantza programa batean erabakitzeko erabiltzea.

## Prestaketa

- Testuen proiektu bat bikote bakoitzeko. Sortu zuk edo banatu taldearen kodea.
- Nabigatzailea duten ordenagailuak eta [TurboWarp](https://turbowarp.org)-erako sarbidea (mahaigaineko bertsioak ere balio du, konexiorik gabe).
- Aukeran: `ejemplos/texto_asistente` multzoa (klase bakoitzeko 30 esaldi gaztelaniaz), amaieran «kanpoko» multzo batekin alderatzeko.

Proiekturako jarraibideak (kopiatu eta itsatsi):

```markdown
## Erronka: ulertzen duen laguntzaile bat

Sortu lau klase: **agurtu**, **despeditu**, **laguntza_eskatu** eta **eskerrak_eman**.

1. Idatzi gutxienez **15 esaldi desberdin** klase bakoitzean. Asmatu: formalak, lagunartekoak, laburrak, luzeak, akatsekin...
2. Entrenatu *Hitzen zenbaketa* erabiliz eta probatu esaldi berriekin **3. Probak** atalean.
3. Idatzi huts egiten duen hiru esaldi.
4. Deskargatu **TurboWarp**erako eta egin zure pertsonaiak erantzun dezan.
```

## 1. saioa: datuak, entrenamendua eta probak

1. **(10 min) Hasiera.** Galdetu gelari nola jakingo lukeen ordenagailu batek «aupa, zer moduz!» agur bat dela. Bildu ideiak: hitz-zerrenda bat? Eta «iepa» idazten badut? Aurkeztu adibideetatik ikastearen ideia.
2. **(20 min) Datuak.** Bikote bakoitza bere proiektuan sartzen da, lau klaseak sortzen ditu eta esaldiak idazten ditu. Azpimarratu aniztasuna.
3. **(10 min) Entrenatu.** **2. Sortu eredua** atalean, *Hitz-zenbaketa (Naive Bayes)* erabiliz. Segundo batzuk behar ditu. Ireki fitxa: zein da asmatze-ehunekoa? Zein klase nahasten ditu?
4. **(10 min) Probatu.** **3. Probak** atalean, «probatu idatzi ahala» aktibatuta. Bikote bakoitzak eredua engainatzen duten esaldiak bilatzen eta apuntatzen ditu.

## 2. saioa: hobetu eta erabili

1. **(10 min) Hobetu.** Gehitu huts egiten zuten esaldien antzeko adibideak eta entrenatu berriro. Alderatu eredu berria aurrekoarekin **Probak** atalean (*Alderatu beste eredu batekin*).
2. **(25 min) TurboWarp.** **4. Deskargak → TurboWarp** atalean, deskargatu .zip-a eta jarraitu **Jarraibideak**: ireki adibide-proiektua (`Fitxategia → Kargatu zure ordenagailutik`, luzapena **sandbox gabe** onartuz) edo kargatu luzapena zeuen proiektu batean (luzapenen botoia → **Luzapen pertsonalizatua** → **Fitxategia** fitxa). Erronkak:
   - Pertsonaiak «galdetu eta itxaron» blokearekin galdetzen du, `erantzuna` ezagutzen du `ezagutu [erantzuna] testua` blokearekin eta gauza desberdina esaten du `ezagututako klasea`ren arabera.
   - `[ezagututako klasea]-ren konfiantza` 60 baino txikiagoa bada, «Ez dizut ulertu» esaten du.
3. **(15 min) Bateratze-lana.** Galderak:
   - Zein esaldik engainatzen zuten eredua? Zergatik uste duzue huts egiten zuela?
   - «agurtu» klaseko esaldi guztiak pertsona berak idazten baditu, beste bat ulertuko al du?
   - Zer alde dago laguntzaile honen eta «kaixo» hitza bakarrik bilatzen duen baten artean?

## Haratago joateko

- **beste_zerbait** klase bat gehitzea, lauretako batekoak ez diren esaldiekin, laguntzaileak ulertu ez duela esaten jakin dezan.
- *Hitz garrantzitsuak (erregresio logistikoa)* probatzea eta hitzen zenbaketarekin alderatzea.
- Bikoteen artean ereduak trukatzea: beste bikote baten ereduak berdin funtzionatzen al du zuen esaldiekin?

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Datuak | 4 klase, 15 esaldi askotariko edo gehiagorekin | Esaldi gutxi edo oso antzekoak |
| Probak | Ereduaren akatsak aurkitzen eta azaltzen ditu | Lehendik zeuden esaldiak bakarrik probatzen ditu |
| Hobekuntza | Adibideak asmoz gehitzen ditu eta ereduak alderatzen ditu | Berriro entrenatzen du ezer aldatu gabe |
| Programa | Pertsonaiak erantzuten du eta konfiantza erabiltzen du | Pertsonaiak beti gauza bera erantzuten du |
| Hausnarketa | Akatsak adibideekin lotzen ditu | Ez ditu akatsak azaltzen |
