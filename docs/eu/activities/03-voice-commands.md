# 3. jarduera. Ahotsari obeditzen dion robota

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../actividades/03-ordenes-voz.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 4, Batxilergoa edo LH · **Iraupena:** 50 minutuko 3 edo 4 saio · **Taldekatzea:** 3 laguneko taldeak · **Proiektu mota:** soinuak

Talde bakoitzak lau ahots-agindu eta isiltasuna ezagutzen dituen eredu bat entrenatzen du, eta TurboWarp-eko pertsonaia bat mugitzeko erabiltzen du edo, denbora gehiagorekin, mikrofonodun ESP32-S3 plaka bat. Lehen hiruretatik zorrotzena da: soinuak asko aldatzen dira (ahotsak, distantzia, zarata) eta «hondoa» klasea ezinbestekoa da.

## Helburuak

- Audio-datu adierazgarriak biltzea: hainbat ahots, distantzia eta hondoko zarata.
- Algoritmoak alderatzea (MFCC hatz-marka eta espektrogramadun sarea) asmatzeetan, tamainan eta abiaduran.
- Eredua jarduten duen sistema batean erabiltzea: konfiantza-atalasea eta ezagutza jarraitua.

## Prestaketa

- Soinuen proiektu bat talde bakoitzeko.
- Mikrofonoa duten ordenagailuak (edo mikrofonodun entzungailuak). Helbideak `https://` hasiera izan behar du.
- Plakadun aukerarako: mikrofonodun ESP32-S3 bat (adibidez, XIAO ESP32S3 Sense) eta Arduinoren IDEa, ESP32 nukleoa instalatuta duela. **Deskargak** ataleko jarraibideek zer behar den esaten dute.
- Aukeran: `ejemplos/` *audio_ordenes* multzoa (Speech Commands-en ingelesezko 240 grabazio), multzo handi batekin alderatzeko.

Proiekturako jarraibideak (kopiatu eta itsatsi):

```markdown
## Erronka: ahots-aginduak

Klaseak: **aurrera**, **atzera**, **ezkerra**, **eskuina** eta **hondoa**.

1. Grabatu agindu bakoitza **20 aldiz** edo gehiago **Mikrofonoa** erabiliz: segundo bakoitza adibide bat da, beraz esan agindua segundoko behin.
2. Grabatu dezatela **taldeko pertsona guztiek**, distantzia desberdinetatik.
3. **hondoa** klasean, grabatu 30 segundo isiltasun, gelako zarata eta beste gauza batzuez hitz egiten ari den jendea.
4. Entrenatu *Soinuaren hatz-marka* eta *Soinu-ezagutzailea (espektrograma)* erabiliz, eta alderatu.
```

## 1. saioa: grabatu

1. **(10 min) Hasiera.** Entzun hiru pertsonak esandako hitz bera. Berdin entzuten al da? Zer aldatzen da? Azaldu ereduak ez duela hitza jasotzen, soinu-segundo bat baizik, plataformak soinuaren irudi moduko bat bihurtzen duena (espektrograma).
2. **(30 min) Grabazioa.** Txandaka, txoko lasai batean eta gero ohiko gelan. Grabatutako segundo bakoitza adibide bat da: komeni da agindua segundo bakoitzaren erdian esatea. Entzun adibide batzuk eta bidali zakarrontzira moztuta daudenak.
3. **(10 min) Hondoa.** Grabatu **hondoa** klasea. Hura gabe, robota edozein zaratarekin mugituko da.

## 2. saioa: entrenatu eta alderatu

1. **(15 min) Bi eredu.** Entrenatu *Soinuaren aztarna (MFCC + zuhaitzak)* eta *Soinu-ezagutzailea (espektrograma)*. Begiratu fitxetan asmatzeak, tamaina eta entrenamendu-denbora.
2. **(20 min) Probak.** **3. Probak** atalean, *Alderatu beste eredu batekin* eta mikrofonoa etengabe. Proba dezala beste talde bateko norbaitek: ulertzen al du haren ahotsa?
3. **(15 min) Hobetu.** Grabatu huts egiten duena (beste ahots bat, urrunago, zarata gehiago) eta entrenatu berriro.

## 3. saioa (eta 4.a): obeditzen duen robota

**A aukera, TurboWarp.** **4. Deskargak → TurboWarp** atalean, kargatu luzapena eta programatu:

- `entzun etengabe [piztu]` bandera berdea sakatzean;
- `[ezkerra] ezagutzen denean` → biratu eta mugitu; gauza bera beste aginduekin;
- ez ikusi egin `[ezagututako klasea]-ren konfiantza` 70 baino txikiagoa duten aginduei, zaratak pertsonaia mugi ez dezan.

**B aukera, ESP32-S3 plaka.** **4. Deskargak → ESP32-S3** atalean, aukeratu zuen plaka eta *Plakaren mikrofonoa*. Ireki proiektua Arduinoren IDEan `LEEME.md` jarraituz (plakaren doikuntzak, PSRAM eta partizioak) eta kargatu. Serieko monitoreak ezagututako agindua eta haren konfiantza erakusten ditu. Erronka: agindu bakoitzeko LED desberdin bat piztea, edo bi serbo edo auto-robot bat mugitzea.

**(15 min) Bateratze-lana:**

- Zein algoritmok funtzionatu zuen hobeto ahots berriekin? Eta plakan, zein sartzen da eta zeinek erantzuten du lehenago?
- Zer gertatzen zen «hondoa» klase on bat izan aurretik?
- Zer arrisku ditu beti entzuten ari den ahots-laguntzaile batek? Non daude plataforma honetako grabazioak? (Ikastetxeko zerbitzarian, ez interneten.)

## Haratago joateko

- *YAMNet* erabiltzea (zehatzagoa, baina ez da plakan sartzen) eta zehaztasunaren eta tamainaren arteko oreka eztabaidatzea.
- Plakan neurtzea zenbat irauten duen ezagutza bakoitzak.
- Aktibazio-hitz bat («robot») klase bereizi gisa gehitzea, eta robotak hura entzun ondoren bakarrik obeditzea.

## Ebaluazioa

| Irizpidea | Lortuta | Bidean |
| --- | --- | --- |
| Audio-datuak | Hainbat ahots eta distantzia, «hondoa» klase osoa | Ahots bakarra edo «hondoa» gabe |
| Alderaketa | Bi algoritmo datuekin alderatzen ditu (asmatzeak, tamaina, denbora) | Alderatu gabe aukeratzen du |
| Beste pertsona batzuekin probatzea | Besteen ahotsekin probatzen du eta hobetzen du | Bere ahotsarekin bakarrik probatzen du |
| Sistema | Konfiantza-atalasea erabiltzen du eta ondo erantzuten du gelan | Edozein zaratarekin aktibatzen da |
| Hausnarketa | Pribatutasunaz eta ereduaren mugez hitz egiten du | Ez du benetako erabilerekin lotzen |
