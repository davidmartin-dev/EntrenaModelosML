# Kit d'Arduino 2. Com està l'aula?

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-arduino/2-aula.md), val l'original.

**Nivell:** 2n-4t d'ESO · **Durada:** 2 o 3 sessions de 50 minuts, i gravar en diversos moments del dia · **Grups:** de 3 o 4 · **Sensors:** llum i so per tons

La placa reconeix què s'està fent a l'aula i encén el led si el xivarri dura massa. Amplia la situació 2 del kit, *Medidor de luz del aula*, que classifica la llum amb llindars.

Llegeix abans els [passos comuns](README.md#passos-comuns) i [Reconèixer sons](../../arduino-kit.md#reconèixer-sons).

## Abans de començar

La placa no grava el so: només desa quant n'hi ha de greu i d'agut, i amb quina força. Tot i així, aviseu qui sigui a l'aula que s'està mesurant i per a què.

## Classes i gravació

Deixa la placa sempre al mateix lloc, lluny de qui parla més i sense que li toqui el sol.

| Classe | Com gravar-la |
| --- | --- |
| **Buida** | Sense ningú. Una tanda amb els llums encesos, una altra apagats i una altra amb la persiana abaixada |
| **En silenci** | La classe llegint o en un examen |
| **En grups** | Treball en grups, amb conversa normal |
| **Esbarjo** | Entrada, sortida o canvi de classe, amb cadires i veus altes |

Grava cada classe en dos dies o a dues hores diferents. Si «Esbarjo» es grava sempre al matí i «Buida» a la tarda, el model pot aprendre la llum del sol i no el soroll.

## Programa

```cpp
int seguits = 0;                 // segons de xivarri sense parar

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguits = clase == CLASE_ESBARJO ? seguits + 1 : 0;
  led(seguits >= 10);
}
```

## Comprovació

Deixeu la placa funcionant 20 minuts. Cada minut, una persona apunta el que passa a l'aula i una altra el que diu la placa. En quants coincideixen?

## Model o regla?

Proveu aquesta regla: «si `bandas_fuerza` passa d'un número, hi ha xivarri». Busqueu el millor número al gràfic del lector. Distingeix els quatre casos? I «Buida» d'«En silenci»?

## Per pensar

- La fitxa del model pot avisar que depèn del lloc. Funcionaria en una altra aula?
- És just fer servir aquesta placa per posar una amonestació? Qui decideix què és massa soroll?

## Per anar més enllà

- Entrena un altre projecte només amb el so i compara els encerts.
- Afegeix la temperatura i la humitat. Aquest mòdul està sense provar en una placa real i canvia a poc a poc.
