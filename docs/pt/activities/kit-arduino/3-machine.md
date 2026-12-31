# Kit Arduino 3. A máquina está bem?

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-arduino/3-maquina.md).

**Nível:** 10.º ano e secundário · **Duração:** 3 sessões de 50 minutos · **Grupos:** de 3 · **Sensores:** acelerómetro e som por tons

Nas fábricas colam-se sensores aos motores para saber se algo vai mal antes de se partirem. Aqui faz-se o mesmo com um motor pequeno.

Lê antes os [passos comuns](README.md#passos-comuns) e [Reconhecer sons](../../arduino-kit.md#reconhecer-sons).

## Material e segurança

Um motor de brinquedo de 3 a 5 V com as suas pilhas, um disco de cartão de uns 6 cm, plasticina e uma tábua.

- Fixa o motor à tábua e cola o acelerómetro ao lado. O módulo de som, a um palmo.
- **Para o motor antes de tocar no disco** e põe só uma bola de plasticina do tamanho de uma ervilha, bem apertada.
- Usem óculos de proteção e não se ponham no plano do disco. Não façam isto com uma ventoinha nem com outra máquina a sério.
- O motor tem as suas próprias pilhas: não o ligues à placa.

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Parada** | Motor desligado. Uma série em silêncio, outra com gente a falar e outra a dar pancadinhas na mesa |
| **Normal** | Disco sem plasticina. Tira e volta a pôr o disco entre uma série e outra |
| **Desequilibrada** | Plasticina na borda. Uma série com menos quantidade, outra com mais e outra a meio do raio |

As pilhas gastas mudam a velocidade. Alterna as classes em vez de gravar primeiro tudo o que é normal: senão, o modelo pode aprender o desgaste das pilhas.

## Programa

```cpp
int seguidos = 0;                 // segundos seguidos em que vai mal

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguidos = clase == CLASE_DESEQUILIBRADA ? seguidos + 1 : 0;
  led(seguidos >= 3);
}
```

O led espera três segundos seguidos. Assim uma pancada na mesa não faz disparar o alarme.

## Verificação

Uma pessoa prepara o motor sem que o grupo veja e tapa-o com uma caixa. O grupo diz como está olhando só para a placa. Repitam 12 vezes e apontem os acertos.

Contem em separado os dois erros: avisar quando está bem e calar quando está mal.

## Modelo ou regra?

Procurem no gráfico um limite para `eje_total_var` que separe «Normal» de «Desequilibrada». Acerta tanto como o modelo? Continua a valer se se mexer a tábua?

## Para pensar

- Qual dos dois erros é pior num elevador? E numa impressora?
- O modelo só conhece uma avaria. O que dirá com o disco partido?

## Para ir mais longe

- Muda os três segundos para um e para dez. O que se ganha e o que se perde?
- Treina um modelo só com o movimento e outro só com o som. Qual aguenta melhor o ruído da turma?
