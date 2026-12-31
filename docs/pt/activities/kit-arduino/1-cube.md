# Kit Arduino 1. O cubo que se reconhece

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-arduino/1-cubo.md).

**Nível:** 7.º-9.º ano · **Duração:** 2 ou 3 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro

Um cubo que sabe que face tem em cima e apita tantas vezes como o seu número. Também nota se o agitam. Continua a situação 6 do kit, *El cubo inteligente*: serve o mesmo cubo impresso, ou uma caixa de cartão.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

Numera as faces de 1 a 6 e cola o acelerómetro dentro, sem que se mexa. A placa pode ficar fora, com o cabo comprido.

| Classe | Como gravá-la |
| --- | --- |
| **Face 1** | Com o 1 em cima. Uma série na mesa, outra na mão e outra um pouco inclinado |
| **Face 2** | Igual, com o 2 em cima |
| **Face 3** | Igual, com o 3 em cima |
| **Face 4** | Igual, com o 4 em cima |
| **Face 5** | Igual, com o 5 em cima |
| **Face 6** | Igual, com o 6 em cima |
| **Agitar** | Agitá-lo sem parar durante os 10 segundos, em todas as direções |

Com o cubo parado na mesa muitas linhas são iguais e descartam-se. Por isso são precisas as séries na mão. Na memória da placa cabem 272 linhas.

Cria as classes por esta ordem: assim o número da matriz é o da face.

## Programa

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_AGITAR);
  if (clase >= CLASE_FACE_1 && clase <= CLASE_FACE_6) pitar(clase - CLASE_FACE_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Verificação

Escreve uma lista desordenada com 3 vezes cada face e 3 vezes «agitar». Uma pessoa lê-a, outra coloca o cubo e outra aponta o que responde. Repete com alguém que não tenha gravado.

## Modelo ou regra?

Uma face reconhece-se com uma regra: o eixo virado para cima marca uns 9,8 m/s². Escrevam em papel as seis regras e comparem-nas com as perguntas da árvore. Quais são mais curtas? Agora tentem com «Agitar».

## Para pensar

- O que responde o cubo apoiado num canto? Tinham gravado isso?
- Se rodares o acelerómetro dentro do cubo, continua a funcionar? Porquê?

## Para ir mais longe

- Acrescenta a classe «Bater» e vê com qual se confunde.
- Faz um dado: que só apite quando passa de «Agitar» para uma face.
