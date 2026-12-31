# Kit de Arduino 2. Como está a aula?

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-arduino/2-aula.md), vale o orixinal.

**Nivel:** 2º-4º de ESO · **Duración:** 2 ou 3 sesións de 50 minutos, e gravar en varios momentos do día · **Grupos:** de 3 ou 4 · **Sensores:** luz e son por tons

A placa recoñece que se está facendo na aula e acende o led se o barullo dura demasiado. Amplía a situación 2 do kit, *Medidor de luz del aula*, que clasifica a luz con limiares.

Le antes os [pasos comúns](README.md#pasos-comúns) e [Recoñecer sons](../../arduino-kit.md#recoñecer-sons).

## Antes de empezar

A placa non grava o son: só garda canto hai de grave e de agudo, e con que forza. Aínda así, avisade a quen estea na aula de que se está medindo e para que.

## Clases e gravación

Deixa a placa sempre no mesmo sitio, lonxe de quen fala máis e sen que lle dea o sol.

| Clase | Como gravala |
| --- | --- |
| **Baleira** | Sen ninguén. Unha quenda coas luces acesas, outra apagadas e outra coa persiana baixada |
| **En silencio** | A clase lendo ou nun exame |
| **En grupos** | Traballo en grupos, con conversa normal |
| **Recreo** | Entrada, saída ou cambio de clase, con cadeiras e voces altas |

Grava cada clase en dous días ou a dúas horas distintas. Se «Recreo» se grava sempre pola mañá e «Baleira» pola tarde, o modelo pode aprender a luz do sol e non o ruído.

## Programa

```cpp
int seguidas = 0;                 // segundos de barullo sen parar

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguidas = clase == CLASE_RECREO ? seguidas + 1 : 0;
  led(seguidas >= 10);
}
```

## Comprobación

Deixade a placa funcionando 20 minutos. Cada minuto, unha persoa apunta o que pasa na aula e outra o que di a placa. En cantos coinciden?

## Modelo ou regra?

Probade esta regra: «se `bandas_fuerza` pasa dun número, hai barullo». Buscade o mellor número na gráfica do lector. Distingue os catro casos? E «Baleira» de «En silencio»?

## Para pensar

- A ficha do modelo pode avisar de que depende do sitio. Funcionaría noutra aula?
- É xusto usar esta placa para poñer un parte? Quen decide que é demasiado ruído?

## Para ir máis alá

- Adestra outro proxecto só co son e compara os acertos.
- Engade a temperatura e a humidade. Ese módulo está sen probar nunha placa real e cambia amodo.
