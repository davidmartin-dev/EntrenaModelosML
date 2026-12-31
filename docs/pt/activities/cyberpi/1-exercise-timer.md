# CyberPi 1. Temporizador de exercício

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/cyberpi/1-temporizador-ejercicio.md).

**Nível:** 7.º-8.º ano · **Duração:** 2 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro (na placa)

A placa vai na mão ou presa ao braço, sabe se te estás a mexer e conta os segundos de exercício.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

| Classe | Como gravá-la |
| --- | --- |
| **Exercício** | Correr no lugar, dar saltos abertos e andar depressa: uma série de cada coisa |
| **Descanso** | Em pé, numa cadeira e mexendo a mão devagar: uma série de cada coisa |

O cabo tem de estar ligado enquanto gravas. Deixa folga, mexe-te perto do computador e pede a outra pessoa que o segure.

## Programa com blocos

```text
quando o CyberPi iniciar
usar o modelo [texto de modelo.txt]
pôr a variável «exercicio» a 0
para sempre
    medir e decidir (1 segundo)
    mostrar a resposta no ecrã
    se <a classe é [Exercício]?> então
        somar 1 à variável «exercicio»
    mostrar «exercicio» no ecrã
```

## Programa em Python

```python
exercicio = 0


def al_empezar(clase):
    if clase == "Exercicio":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    global exercicio
    if clase == "Exercicio":
        exercicio += 1
    cyberpi.console.println("Total: %d s" % exercicio)
```

Cada medida dura um segundo, por isso contar medidas é contar segundos, com um pequeno atraso. A conta começa em 0 ao ligar a placa.

## Verificação

Liga a placa, faz exercício 30 segundos com um cronómetro e fica parado. Aponta o total e repete três vezes. Quanto se afasta de 30?

## Para pensar

- Na ficha do modelo, que pergunta faz primeiro a árvore? Conseguirias escrever essa regra sem aprendizagem automática?
- Passa a placa a outra pessoa. Continua a funcionar?
- O que acontece se fizeres agachamentos e não os tiveres gravado?

## Para ir mais longe

- Separa «Andar» e «Saltar» em duas classes e conta cada uma.
- Acende as luzes a vermelho ao passar dos 60 segundos.
