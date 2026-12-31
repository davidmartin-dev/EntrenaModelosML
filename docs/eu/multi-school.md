# Hainbat ikastetxe zerbitzari batean

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../multicentro.md) bat ez badator, jatorrizkoa da baliozkoa.

Instalazio bakar batetik **hainbat ikastetxeri** zerbitzua eman nahi dien administrazioarentzako (adibidez, eskualde bateko ikastetxeek partekatutako zerbitzari bat) eta ikastetxe bakoitzeko zuzendaritzarentzako gida. Pantaila bakoitzaren xehetasuna [administrazio-panelean](administration.md#ikastetxeak) dago.

Ikastetxe bakarrarekin ez da honelakorik behar: plataformak 1.0 bertsioan bezala funtzionatzen du eta ez da ikastetxe-hautatzailerik agertzen.

## Nola funtzionatzen duen

- Ikastetxe bakoitzak bere **kontuak, taldeak eta proiektuak** ditu. Ikastetxe bateko inork ez du beste baten ezer ikusten: ez panelean, ez zerrendetan, ez APIan.
- **Ikasleak** beti bezala sartzen dira, proiektuaren izenarekin eta haren pasahitzarekin. Bi ikastetxek izen bereko proiektu bat izan dezakete; pasahitz hori duenean sartzen da.
- **Administrazioak** instalazio osoa kudeatzen du: ikastetxeak, haien kuotak, instalatutako moduluak eta esportatzaileak, zerbitzaria eta kopia osoak.
- **Zuzendaritzak** (*Zuzendaria* rola) bere ikastetxea kudeatzen du: bere irakasleak, bere taldeak eta proiektuak, zein algoritmo eta deskarga erabiltzen diren bertan, iraungitzea eta kopiak. Ez du ezer instalatzen ez kuotarik aldatzen.

| Nor | Zer ikusten duen eta zer egiten duen |
| --- | --- |
| Administrazioa | Dena: ikastetxeak, kuotak, moduluak eta esportatzaileak, zerbitzaria, kopia osoak, datu-basearen migrazioa, ikastetxe guztien auditoretza |
| Zuzendaritza | Bere ikastetxea: irakasleak, taldeak eta proiektuak, ikastetxearen moduluak eta esportatzaileak, iraungitzea, ikastetxearen kopiak, ikastetxearen auditoretza |
| Irakaslea | Bere taldeak eta proiektuak |
| Ikasleak | Bere proiektua |

![Ikastetxeak](../img/guia/eu/93-admin-centros.webp)

## Hasi aurretik

- **Zerbitzariaren arduradun bat.** Administrazioak ikastetxe guztien datuetarako sarbidea du. Adostu idatziz nor den, zein datu gordetzen diren eta zenbat denboraz, eta berrikusi *Baldintzak eta pribatutasuna* orria (`locales/paginas/terminos.es.md` fitxategian), tratamenduaren arduraduna nor den esan dezan.
- **Baliabideak.** Entrenamenduen ilara **bakarra da ikastetxe guztientzat**, iritsiera-ordenan. GPUrik gabeko 16 GB-ko zerbitzari batek ondo erantzuten die aldi berean entrenatzen ari diren talde bati edo biri. Hainbat ikastetxek ordu-tarte berean erabiliko badute, igo langileak eta memoria (*Administrazioa → Zerbitzaria*, baliabideen profila) eta finkatu kuotak.
- **Diskoko lekua.** Kalkulatu ikastetxe bakoitzaren lekua: irudiek eta soinuek testuek edo zenbakiek baino askoz gehiago hartzen dute. Ikastetxe bakoitzeko kuotek batek guztien diskoa betetzea eragozten dute.

## Urratsez urrats (administrazioa)

1. **Aldatu dagoeneko existitzen den ikastetxearen izena.** *Administrazioa → Ikastetxeak*: «Centro por defecto» zurea da (edo plataforma erabili zuen lehena).
2. **Sortu gainerako ikastetxeak** fitxa berean.
3. **Finkatu ikastetxe bakoitzaren kuotak** (diskoaren ikonoa): leku osoa eta haren proiektuen kuota lehenetsia.
4. **Sortu zuzendaritza-kontu bat ikastetxe bakoitzeko.** *Administrazioa → Kontuak eta proiektuak*, *Zuzendaria* rolarekin eta bere ikastetxearekin. Bidali zuzendari bakoitzari bere erabiltzailea eta behin-behineko pasahitza bide seguru batetik, eta eskatu sartzean aldatzeko.
5. **Gaitu denek erabiliko dituzten moduluak eta esportatzaileak** (*Administrazioa → Moduluak*). Zuzendaritza bakoitzak bere ikastetxean nahi ez dituenak desgaitu ahal izango ditu.
6. **Aktibatu eguneroko kopia osoa** (*Administrazioa → Kopiak*). Zuzendaritzaren kopiak bere ikastetxearenak bakarrik dira eta ez dute hau ordezten.

## Urratsez urrats (zuzendaritza)

![Ikastetxearen kontuak eta proiektuak](../img/guia/eu/81-centro-cuentas.webp)

1. Sartu zure kontuarekin eta aldatu pasahitza (*Nire profila*).
2. **Eman alta zure irakasleei** *Nire ikastetxea → Kontuak eta proiektuak* atalean.
3. **Aukeratu ikastetxeko algoritmoak eta deskargak** *Nire ikastetxea → Moduluak eta esportatzaileak* atalean. Adibidez, desgaitu plaketarako deskargak ikastetxeak ez badu plakarik.
4. **Erabaki iraungitzea** *Nire ikastetxea → Iraungitzea eta kuotak* atalean: erabili gabeko zenbat egun igaro behar diren proiektuak artxibatu eta ezabatu aurretik. Ezer finkatzen ez baduzu, zerbitzariaren egunek balio dute.
5. **Deskargatu ikastetxearen kopia bat** hiruhileko bakoitzaren amaieran (*Nire ikastetxea → Ikastetxearen kopiak*) eta gorde zerbitzaritik kanpo.
6. **Kontsultatu nork zer egin duen** *Nire ikastetxea → Auditoretza* atalean: zure ikastetxeko sarrerak, aldaketak, entrenamenduak eta deskargak, pertsonaren, taldearen, jardueraren eta daten araberako iragazkiekin (ikus [Auditoretza](administration.md#auditoretza)).

## Ohiko egoerak

| Egoera | Zer egin |
| --- | --- |
| Irakasle bat ikastetxez aldatzen da | Administrazioak *Aldatu rola edo ikastetxea* botoiarekin mugitzen du. Talderik ez badu bakarrik egin daiteke: aurretik, ikastetxeko beste irakasle bat haiekin geratu behar da edo artxibatu egin behar dira |
| Ikastetxe batek denboraldi batez plataforma erabiltzeari uzten dio | Ikastetxea *desaktibatu*: hango inor ezin da sartu eta ez da ezer ezabatzen. Bere pasahitzarekin saiatzen denak ikastetxea desgaituta dagoela irakurtzen du |
| Ikastetxe bat bere zerbitzarira doa | Zuzendaritzak ikastetxearen kopia bat deskargatzen du; zerbitzari berrian, hutsik dagoela, `entrenamodelosml copia restaurar` komandoarekin leheneratzen da eta administratzaile bat sortzen da `entrenamodelosml crear-admin` komandoarekin. Gero, administrazioak ikastetxea zerbitzari partekatutik ezabatzen du |
| Ikastetxe bat lekurik gabe geratzen da | Adibide berriak baztertu egiten dira «Ikastetxearen lekua bete da» oharrarekin. Administrazioak kuota igotzen du, edo zuzendaritzak proiektu zaharrak ezabatzen ditu |
| Zuzendaritzako pertsona badoa | Administrazioak beste kontu bat izendatzen du *Zuzendaria* eta aurrekoa desaktibatzen du |
| Ikasle bat ezin da sartu beste ikastetxe batean dagoen proiektu-izen batekin | Normala da pasahitza bat ez badator: ikastetxe bakoitzak bere proiektuak ditu. Egiaztatu izena eta pasahitza bere irakaslearekin |
