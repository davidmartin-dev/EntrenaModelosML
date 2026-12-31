# Kit Arduino 2. Como está a sala?

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-arduino/2-aula.md).

**Nível:** 8.º-10.º ano · **Duração:** 2 ou 3 sessões de 50 minutos, e gravar em vários momentos do dia · **Grupos:** de 3 ou 4 · **Sensores:** luz e som por tons

A placa reconhece o que se está a fazer na sala e acende o led se a algazarra durar demasiado. Amplia a situação 2 do kit, *Medidor de luz del aula*, que classifica a luz com limiares.

Lê antes os [passos comuns](README.md#passos-comuns) e [Reconhecer sons](../../arduino-kit.md#reconhecer-sons).

## Antes de começar

A placa não grava o som: só guarda quanto há de grave e de agudo, e com que força. Mesmo assim, avisem quem está na sala de que se está a medir e para quê.

## Classes e gravação

Deixa a placa sempre no mesmo sítio, longe de quem fala mais e sem apanhar sol.

| Classe | Como gravá-la |
| --- | --- |
| **Vazia** | Sem ninguém. Uma série com as luzes acesas, outra apagadas e outra com o estore descido |
| **Em silêncio** | A turma a ler ou num teste |
| **Em grupos** | Trabalho em grupos, com conversa normal |
| **Recreio** | Entrada, saída ou mudança de aula, com cadeiras e vozes altas |

Grava cada classe em dois dias ou a duas horas diferentes. Se «Recreio» se gravar sempre de manhã e «Vazia» à tarde, o modelo pode aprender a luz do sol e não o ruído.

## Programa

```cpp
int seguidos = 0;                 // segundos de algazarra sem parar

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguidos = clase == CLASE_RECREIO ? seguidos + 1 : 0;
  led(seguidos >= 10);
}
```

## Verificação

Deixem a placa a funcionar 20 minutos. A cada minuto, uma pessoa aponta o que se passa na sala e outra o que diz a placa. Em quantos coincidem?

## Modelo ou regra?

Testem esta regra: «se `bandas_fuerza` passar de um número, há algazarra». Procurem o melhor número no gráfico do leitor. Distingue os quatro casos? E «Vazia» de «Em silêncio»?

## Para pensar

- A ficha do modelo pode avisar de que depende do sítio. Funcionaria noutra sala?
- É justo usar esta placa para dar uma repreensão? Quem decide o que é ruído a mais?

## Para ir mais longe

- Treina outro projeto só com o som e compara os acertos.
- Acrescenta a temperatura e a humidade. Esse módulo está por testar numa placa real e muda devagar.
