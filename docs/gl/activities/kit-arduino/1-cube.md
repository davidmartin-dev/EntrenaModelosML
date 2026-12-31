# Kit de Arduino 1. O cubo que se recoñece

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-arduino/1-cubo.md), vale o orixinal.

**Nivel:** 1º-3º de ESO · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

Un cubo que sabe que cara ten arriba e pita tantas veces como o seu número. Tamén nota se o axitan. Continúa a situación 6 do kit, *El cubo inteligente*: serve o mesmo cubo impreso, ou unha caixa de cartón.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

Numera as caras do 1 ao 6 e pega o acelerómetro dentro, sen que se mova. A placa pode ir fóra, co cable longo.

| Clase | Como gravala |
| --- | --- |
| **Cara 1** | Co 1 arriba. Unha quenda na mesa, outra na man e outra un pouco inclinado |
| **Cara 2** | Igual, co 2 arriba |
| **Cara 3** | Igual, co 3 arriba |
| **Cara 4** | Igual, co 4 arriba |
| **Cara 5** | Igual, co 5 arriba |
| **Cara 6** | Igual, co 6 arriba |
| **Axitar** | Axitalo sen parar durante os 10 segundos, en todas as direccións |

Co cubo quieto na mesa moitas filas son iguais e descártanse. Por iso fan falta as quendas na man. Na memoria da placa caben 272 filas.

Crea as clases nesta orde: así o número da matriz é o da cara.

## Programa

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_AXITAR);
  if (clase >= CLASE_CARA_1 && clase <= CLASE_CARA_6) pitar(clase - CLASE_CARA_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Comprobación

Escribe unha lista desordenada con 3 veces cada cara e 3 veces «axitar». Unha persoa lea, outra coloca o cubo e outra apunta o que responde. Repítea con alguén que non gravase.

## Modelo ou regra?

Unha cara recoñécese cunha regra: o eixe que mira cara a arriba marca uns 9,8 m/s². Escribide en papel as seis regras e comparádeas coas preguntas da árbore. Cales son máis curtas? Agora intentádeo con «Axitar».

## Para pensar

- Que responde o cubo apoiado nunha esquina? Gravárades iso?
- Se xiras o acelerómetro dentro do cubo, segue funcionando? Por que?

## Para ir máis alá

- Engade a clase «Golpear» e mira con cal se confunde.
- Fai un dado: que só pite cando pasa de «Axitar» a unha cara.
