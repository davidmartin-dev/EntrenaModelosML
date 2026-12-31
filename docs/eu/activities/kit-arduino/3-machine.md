# Arduino kita 3. Ondo dago makina?

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-arduino/3-maquina.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 4 eta Batxilergoa · **Iraupena:** 50 minutuko 3 saio · **Taldeak:** 3koak · **Sentsoreak:** azelerometroa eta soinua tonuka

Lantegietan sentsoreak itsasten zaizkie motorrei, hautsi aurretik zerbait gaizki doan jakiteko. Hemen gauza bera egiten da motor txiki batekin.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak) eta [Soinuak ezagutu](../../arduino-kit.md#soinuak-ezagutzea).

## Materiala eta segurtasuna

3 eta 5 V arteko jostailuzko motor bat bere pilekin, 6 cm inguruko kartoizko disko bat, plastilina eta ohol bat.

- Finkatu motorra oholean eta itsatsi azelerometroa alboan. Soinu-modulua, arra batera.
- **Gelditu motorra diskoa ukitu aurretik** eta jarri ilar baten tamainako plastilina-bola bat bakarrik, ondo estututa.
- Erabili babes-betaurrekoak eta ez jarri diskoaren planoan. Ez egin haizagailu batekin ezta benetako beste makina batekin ere.
- Motorrak bere pilak ditu: ez konektatu plakara.

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Geldituta** | Motorra itzalita. Txanda bat isilik, beste bat jendea hizketan eta beste bat mahaian kolpetxoak emanez |
| **Normala** | Diskoa plastilinarik gabe. Kendu eta jarri berriro diskoa txanda batetik bestera |
| **Desorekatuta** | Plastilina ertzean. Txanda bat kantitate gutxiagorekin, beste bat gehiagorekin eta beste bat erradioaren erdian |

Pila gastatuek abiadura aldatzen dute. Txandakatu klaseak normal guztia lehenengo grabatu beharrean: bestela, ereduak pilen higadura ikas dezake.

## Programa

```cpp
int jarraian = 0;                 // gaizki doan jarraian segundoak

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  jarraian = clase == CLASE_DESOREKATUTA ? jarraian + 1 : 0;
  led(jarraian >= 3);
}
```

Ledak hiru segundo itxaroten du jarraian. Horrela mahaiko kolpe batek ez du alarma jotzen.

## Egiaztapena

Pertsona batek motorra prestatzen du taldeak ikusi gabe eta kutxa batekin estaltzen du. Taldeak nola dagoen esaten du plaka bakarrik begiratuta. Errepikatu 12 aldiz eta apuntatu asmatutakoak.

Zenbatu bereizita bi hutsegiteak: ondo doanean abisatzea eta gaizki doanean isiltzea.

## Eredua ala araua?

Bilatu grafikoan `eje_total_var` zutaberako muga bat, «Normala» eta «Desorekatuta» bereiziko dituena. Ereduak adina asmatzen du? Balio du oraindik ohola mugitzen bada?

## Pentsatzeko

- Bi hutsegiteetatik zein da okerragoa igogailu batean? Eta inprimagailu batean?
- Ereduak matxura bat bakarrik ezagutzen du. Zer esango du diskoa hautsita dagoela?

## Haratago joateko

- Aldatu hiru segundoak batera eta hamarrera. Zer irabazten da eta zer galtzen da?
- Entrenatu eredu bat mugimenduarekin bakarrik eta beste bat soinuarekin bakarrik. Zeinek jasaten du hobeto gelako zarata?
