# Kit de micro:bit 5. Sons da aula

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-microbit/5-sonidos.md), vale o orixinal.

**Nivel:** 3º de ESO a Bacharelato · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 3 · **Sensores:** micrófono da placa, por tons · **Saída:** tira de ledes (opcional)

Unha lámpada que se acende e se apaga con palmadas, e que non se confunde co ruído da clase.

Le antes os [pasos comúns](README.md#pasos-comúns) e [Recoñecer sons](../../microbit-kit.md#recoñecer-sons).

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

```javascript
let acesa = false
function lampara() {
    if (acesa) {
        salidasML.encenderTira(30, ColorML.Blanco)
        basic.showIcon(IconNames.Diamond)
    } else {
        salidasML.encenderTira(0, ColorML.Blanco)
        basic.clearScreen()
    }
}
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Palmada, function () {
    acesa = !(acesa)
    lampara()
})
miModelo.alEmpezar(ClaseML.Asubio, function () {
    acesa = false
    lampara()
})
```

O programa non pita nin move o servo: o micrófono oiríaos.

## Comprobación

1. Facede 20 veces cada son, en desorde, e mirade no lector o que responde a placa. Agardade dous segundos entre un e outro.
2. Deixade a placa dez minutos coa clase traballando. Cantas veces se acende soa?

## Modelo ou regra?

Un interruptor de palmadas dos de sempre só mira se o son é forte. Que lle pasa cando cae un libro? Mirade na gráfica que bandas soben co asubío e coa voz.

## Para pensar

- Se quitas a clase «Ruído de clase» e volves adestrar, que responde a placa cando alguén arrastra unha cadeira?
- A placa non garda o que se di. Como llo demostrarías a alguén que non se fía?

## Para ir máis alá

- Sube a seguridade mínima a 80. Falla menos? Contesta menos?
- Compara estas palmadas coas do [interruptor de luz](../microbit/4-light-switch.md), que usa o acelerómetro no pulso.
