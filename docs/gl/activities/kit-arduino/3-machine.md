# Kit de Arduino 3. Está ben a máquina?

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-arduino/3-maquina.md), vale o orixinal.

**Nivel:** 4º de ESO e Bacharelato · **Duración:** 3 sesións de 50 minutos · **Grupos:** de 3 · **Sensores:** acelerómetro e son por tons

Nas fábricas péganse sensores aos motores para saber se algo vai mal antes de que rompan. Aquí faise o mesmo cun motor pequeno.

Le antes os [pasos comúns](README.md#pasos-comúns) e [Recoñecer sons](../../arduino-kit.md#recoñecer-sons).

## Material e seguridade

Un motor de xoguete de 3 a 5 V coas súas pilas, un disco de cartón duns 6 cm, plastilina e unha táboa.

- Fixa o motor á táboa e pega o acelerómetro ao lado. O módulo de son, a un palmo.
- **Para o motor antes de tocar o disco** e pon só unha bóla de plastilina do tamaño dun chícharo, ben apertada.
- Usade lentes de protección e non vos poñades no plano do disco. Non o fagades cun ventilador nin con outra máquina de verdade.
- O motor leva as súas propias pilas: non o conectes á placa.

## Clases e gravación

| Clase | Como gravala |
| --- | --- |
| **Parada** | Motor apagado. Unha quenda en silencio, outra con xente falando e outra dando golpiños na mesa |
| **Normal** | Disco sen plastilina. Quita e volve poñer o disco entre unha quenda e outra |
| **Desequilibrada** | Plastilina no bordo. Unha quenda con menos cantidade, outra con máis e outra á metade do raio |

As pilas gastadas cambian a velocidade. Alterna as clases en vez de gravar primeiro todo o normal: se non, o modelo pode aprender o gasto das pilas.

## Programa

```cpp
int seguidas = 0;                 // segundos seguidos en que vai mal

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguidas = clase == CLASE_DESEQUILIBRADA ? seguidas + 1 : 0;
  led(seguidas >= 3);
}
```

O led agarda tres segundos seguidos. Así un golpe na mesa non fai saltar a alarma.

## Comprobación

Unha persoa prepara o motor sen que o grupo o vexa e tápao cunha caixa. O grupo di como está mirando só a placa. Repetídeo 12 veces e apuntade os acertos.

Contade por separado os dous erros: avisar cando vai ben e calar cando vai mal.

## Modelo ou regra?

Buscade na gráfica un límite para `eje_total_var` que separe «Normal» de «Desequilibrada». Acerta tanto como o modelo? Segue valendo se se move a táboa?

## Para pensar

- Cal dos dous erros é peor nun ascensor? E nunha impresora?
- O modelo só coñece unha avaría. Que dirá co disco roto?

## Para ir máis alá

- Cambia os tres segundos por un e por dez. Que se gaña e que se perde?
- Adestra un modelo só co movemento e outro só co son. Cal aguanta mellor o ruído da clase?
