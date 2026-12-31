# Arduino kita 2. Nola dago gela?

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-arduino/2-aula.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 2-4 · **Iraupena:** 50 minutuko 2 edo 3 saio, eta eguneko hainbat unetan grabatzea · **Taldeak:** 3 edo 4koak · **Sentsoreak:** argia eta soinua tonuka

Plakak gelan zer egiten ari den ezagutzen du eta leda pizten du zalapartak gehiegi irauten badu. Kitaren 2. egoera zabaltzen du, *Medidor de luz del aula*, argia atalaseekin sailkatzen duena.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak) eta [Soinuak ezagutu](../../arduino-kit.md#soinuak-ezagutzea).

## Hasi aurretik

Plakak ez du soinua grabatzen: zenbat baxu eta zenbat altu dagoen, eta zer indarrekin, bakarrik gordetzen du. Hala ere, abisatu gelan dagoenari neurtzen ari dela eta zertarako.

## Klaseak eta grabazioa

Utzi plaka beti leku berean, gehien hitz egiten duenarengandik urrun eta eguzkiak jo gabe.

| Klasea | Nola grabatu |
| --- | --- |
| **Hutsik** | Inor gabe. Txanda bat argiak piztuta, beste bat itzalita eta beste bat pertsiana jaitsita |
| **Isilik** | Gela irakurtzen edo azterketa batean |
| **Taldeka** | Taldeko lana, elkarrizketa normalarekin |
| **Jolasaldia** | Sarrera, irteera edo klase-aldaketa, aulkiekin eta ahots altuekin |

Grabatu klase bakoitza bi egunetan edo bi ordu desberdinetan. «Jolasaldia» beti goizez eta «Hutsik» arratsaldez grabatzen badira, ereduak eguzkiaren argia ikas dezake eta ez zarata.

## Programa

```cpp
int jarraian = 0;                 // zalapartako segundoak gelditu gabe

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  jarraian = clase == CLASE_JOLASALDIA ? jarraian + 1 : 0;
  led(jarraian >= 10);
}
```

## Egiaztapena

Utzi plaka funtzionatzen 20 minutuz. Minutu bakoitzean, pertsona batek gelan gertatzen dena apuntatzen du eta beste batek plakak dioena. Zenbatetan datoz bat?

## Eredua ala araua?

Probatu arau hau: «`bandas_fuerza` zenbaki batetik pasatzen bada, zalaparta dago». Bilatu zenbakirik onena irakurgailuaren grafikoan. Lau kasuak bereizten ditu? Eta «Hutsik» eta «Isilik»?

## Pentsatzeko

- Ereduaren fitxak lekuaren mende dagoela abisa dezake. Funtzionatuko luke beste gela batean?
- Bidezkoa da plaka hau zigor bat jartzeko erabiltzea? Nork erabakitzen du zer den zarata gehiegi?

## Haratago joateko

- Entrenatu beste proiektu bat soinuarekin bakarrik eta alderatu asmatutakoak.
- Gehitu tenperatura eta hezetasuna. Modulu hori benetako plaka batean probatu gabe dago eta poliki aldatzen da.
