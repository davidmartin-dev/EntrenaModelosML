# Kit de Arduino 4. Que soa?

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-arduino/4-que-suena.md), vale o orixinal.

**Nivel:** 3º de ESO a Bacharelato · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 3 · **Sensores:** son por tons

Unha luz que se acende e se apaga con palmadas, e que non se confunde co ruído da clase.

Le antes os [pasos comúns](README.md#pasos-comúns) e [Recoñecer sons](../../arduino-kit.md#recoñecer-sons).

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Palmada** | Palmadas seguidas, polo menos unha por segundo. Unha quenda preto, outra a dous metros e outra con outra persoa |
| **Asubío** | Soprar sen parar, con pausas curtas para respirar. Vale unha frauta |
| **Voz** | Falar normal. Unha voz distinta en cada quenda |
| **Silencio** | Sen falar, co ruído de fondo da aula |
| **Ruído de clase** | Mover cadeiras, abrir a mochila, andar e varias persoas falando lonxe |

Facede quendas con outros grupos para gravar: o micrófono oe a toda a clase.

## Programa

```cpp
bool acesa = false;

void alEmpezar(int clase) {
  if (clase == CLASE_PALMADA) acesa = !acesa;
  if (clase == CLASE_ASUBIO) acesa = false;
  led(acesa);
}

void enCadaMedida(int clase, int seguridad) {
}
```

O programa non pita: o micrófono oiríao.

## Comprobación

1. Facede 20 veces cada son, en desorde, e apuntade o que responde a placa. Agardade dous segundos entre un e outro.
2. Deixade a placa dez minutos coa clase traballando. Cantas veces se acende soa?

## Modelo ou regra?

Un interruptor de palmadas dos de sempre só mira se o son é forte. Que lle pasa cando cae un libro? Mirade na gráfica que bandas soben co asubío e coa voz.

## Para pensar

- Se quitas a clase «Ruído de clase» e volves adestrar, que responde a placa cando alguén arrastra unha cadeira?
- A placa non garda o que se di. Como llo demostrarías a alguén que non se fía?

## Para ir máis alá

- Sube `SEGURIDAD` a 80. Falla menos? Contesta menos?
- Cambia a voz por un instrumento e comproba en que banda soa.
