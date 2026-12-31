# CyberPi 2. A caixa vigiada

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/cyberpi/2-caja-vigilada.md).

**Nível:** 7.º-9.º ano · **Duração:** 2 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** distância e luz

Os sensores vão dentro de uma caixa com tampa e a placa, fora. Sabe se a caixa está fechada, aberta ou se alguém meteu a mão, e conta quantas vezes a abriram.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

Cola os dois sensores no fundo da caixa, virados para a tampa, e tira o cabo por um buraco.

| Classe | Como gravá-la |
| --- | --- |
| **Fechada** | Tampa posta. Uma série com a luz da sala acesa, outra apagada e outra com um objeto pequeno dentro |
| **Aberta** | Sem tampa. Uma série junto à janela, outra longe e outra com o estore descido |
| **Mão dentro** | A mão a entrar e a mexer-se a várias alturas, sem tocar nos sensores |

Com a tampa posta os valores quase não mudam e muitas linhas serão iguais. Mexe um pouco a tampa ou a caixa entre uma linha e outra.

## Programa com blocos

```text
quando o CyberPi iniciar
usar o modelo [texto de modelo.txt]
pôr a variável «vezes» a 0
para sempre
    medir e decidir (1 segundo)
    mostrar a resposta no ecrã
    se <acabou de começar [Mão dentro]?> então
        acender as luzes a vermelho
        somar 1 à variável «vezes»
    se <a classe é [Fechada]?> então
        apagar as luzes
    mostrar «vezes» no ecrã
```

## Programa em Python

```python
vezes = 0


def al_empezar(clase):
    global vezes
    if clase == "Mao dentro":
        vezes += 1
        cyberpi.led.on(150, 0, 0)
    elif clase == "Aberta":
        cyberpi.led.on(120, 90, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Maos: %d" % vezes)
```

`al_empezar` e **acabou de começar …?** só atuam ao mudar de classe. Por isso uma mão que está dez segundos dentro conta uma vez.

## Verificação

Escreve uma lista desordenada com 5 vezes cada situação. Uma pessoa lê-a, outra fá-la e outra aponta o que diz a placa. Depois, muda a caixa de sítio e repete.

## Para pensar

- Bastaria um só sensor? Treina outro projeto só com a luz e compara os acertos.
- O que acontece de noite, com a luz apagada? Tinhas gravado isso?
- Em que casos seria injusto vigiar alguém assim, sem avisar?

## Para ir mais longe

- Acrescenta a classe «Caixa vazia» para avisar se levaram o objeto.
- Mostra no ecrã a distância medida: `valores["distancia"]` ou **valor medido de [distância]**.
