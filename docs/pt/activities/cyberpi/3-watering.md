# CyberPi 3. Rego a planta?

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/cyberpi/3-riego.md).

**Nível:** 8.º-10.º ano · **Duração:** 2 ou 3 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** humidade do solo e luz

A placa observa a terra e a luz e aconselha se deves regar. Se a terra está seca mas apanha muito sol, é melhor esperar que baixe, porque parte da água evapora-se.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

Prepara dois vasos, um com terra seca e outro acabado de regar, e um candeeiro que faça de sol. Espeta só as pontas do sensor na terra: a parte eletrónica não se pode molhar.

| Classe | Como gravá-la |
| --- | --- |
| **Regar** | Terra seca e pouca luz. Uma série em cada zona do vaso |
| **Esperar** | Terra seca e o candeeiro perto do sensor de luz, a várias distâncias |
| **Não regar** | Terra húmida, umas séries com o candeeiro e outras sem ele |

Tira o sensor e volta a espetá-lo entre uma série e outra. Para teres valores intermédios, deita um pouco de água no vaso seco e grava outra série: o grupo decide se ainda é preciso regar.

## Programa com blocos

```text
quando o CyberPi iniciar
usar o modelo [texto de modelo.txt]
segurança mínima [70] %
para sempre
    medir e decidir (1 segundo)
    mostrar a resposta no ecrã
    se <a classe é [Regar]?> então
        acender as luzes a azul
    senão
        apagar as luzes
```

## Programa em Python

Muda também `SEGURIDAD = 60` para `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Regar":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Esperar":
        cyberpi.led.on(120, 90, 0)
    elif clase == "Nao regar":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Solo: %d" % valores["suelo"])
```

## Verificação

Testa com um vaso que não tenhas usado ao gravar. Antes de olhar para a placa, cada pessoa do grupo diz se o regaria. Concordam entre vocês? E com a placa?

## Para pensar

- Desenha a árvore do modelo. Pergunta primeiro pela terra ou pela luz? Porquê?
- O modelo aprendeu o vosso critério. O que aconteceria se tivesse sido gravado por alguém que não percebe de plantas?
- Um cato e um feto não precisam do mesmo. Serve o mesmo modelo?

## Para ir mais longe

- Acrescenta o sensor de temperatura e do ar (Humiture) e grava em dias diferentes.
- Deixa a placa com uma bateria e aponta durante uma semana o que aconselha.
