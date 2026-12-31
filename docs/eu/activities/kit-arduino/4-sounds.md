# Arduino kita 4. Zer da soinu hori?

> AAk egindako itzulpena. [Gaztelaniazko jatorrizkoarekin](../../../actividades/kit-arduino/4-que-suena.md) bat ez badator, jatorrizkoa da baliozkoa.

**Maila:** DBH 3tik Batxilergora · **Iraupena:** 50 minutuko 2 edo 3 saio · **Taldeak:** 3koak · **Sentsoreak:** soinua tonuka

Txaloekin pizten eta itzaltzen den argi bat, gelako zaratarekin nahasten ez dena.

Irakurri aurretik [urrats komunak](README.md#urrats-komunak) eta [Soinuak ezagutu](../../arduino-kit.md#soinuak-ezagutzea).

## Klaseak eta grabazioa

| Klasea | Nola grabatu |
| --- | --- |
| **Txaloa** | Txaloak jarraian, segundoko bat gutxienez. Txanda bat hurbil, beste bat bi metrora eta beste bat beste pertsona batekin |
| **Txistua** | Putz egin gelditu gabe, arnasa hartzeko etenaldi laburrekin. Flauta batek balio du |
| **Ahotsa** | Normal hitz egin. Ahots desberdin bat txanda bakoitzean |
| **Isiltasuna** | Hitz egin gabe, gelako hondo-zaratarekin |
| **Gelako zarata** | Aulkiak mugitu, motxila ireki, ibili eta hainbat pertsona urrun hizketan |

Txandakatu beste taldeekin grabatzeko: mikrofonoak gela osoa entzuten du.

## Programa

```cpp
bool piztuta = false;

void alEmpezar(int clase) {
  if (clase == CLASE_TXALOA) piztuta = !piztuta;
  if (clase == CLASE_TXISTUA) piztuta = false;
  led(piztuta);
}

void enCadaMedida(int clase, int seguridad) {
}
```

Programak ez du txisturik egiten: mikrofonoak entzungo luke.

## Egiaztapena

1. Egin 20 aldiz soinu bakoitza, nahasian, eta apuntatu plakak erantzuten duena. Itxaron bi segundo batetik bestera.
2. Utzi plaka hamar minutuz gela lanean dagoela. Zenbat aldiz pizten da bere kabuz?

## Eredua ala araua?

Betiko txalo-etengailu batek soinua indartsua den bakarrik begiratzen du. Zer gertatzen zaio liburu bat erortzean? Begiratu grafikoan zein banda igotzen diren txistuarekin eta ahotsarekin.

## Pentsatzeko

- «Gelako zarata» klasea kentzen baduzu eta berriro entrenatzen baduzu, zer erantzuten du plakak norbaitek aulki bat arrastatzean?
- Plakak ez du esaten dena gordetzen. Nola erakutsiko zenioke fidatzen ez den norbaiti?

## Haratago joateko

- Igo `SEGURIDAD` 80ra. Gutxiago huts egiten du? Gutxiago erantzuten du?
- Aldatu ahotsa instrumentu batekin eta egiaztatu zein bandatan jotzen duen.
