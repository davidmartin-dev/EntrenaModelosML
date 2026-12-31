# CyberPi 4. Ordens com um objeto de cor

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/cyberpi/4-ordenes-color.md).

**Nível:** 9.º ano ao secundário · **Duração:** 3 sessões de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** Smart Camera

A câmara segue um objeto de cor viva e a placa percebe onde o pões: à esquerda, à direita ou perto. Serve para dar ordens sem tocar em nada.

> **Por testar com uma câmara real.** Testa-a antes de a levar para a aula.

Lê antes os [passos comuns](README.md#passos-comuns).

## Classes e gravação

A câmara não envia a imagem. Só diz se vê a cor (`cam_visto`), onde (`cam_x`, `cam_y`) e o seu tamanho (`cam_ancho`, `cam_alto`). Isso basta para esta atividade e não se guarda nenhuma foto de ninguém.

Antes de gravar, no ecrã de sensores, põe o objeto à frente da câmara e carrega em **B** para que aprenda a cor. Usa sempre o mesmo objeto e deixa a câmara fixa.

| Classe | Como gravá-la |
| --- | --- |
| **Esquerda** | O objeto à esquerda da imagem, a várias alturas e distâncias |
| **Direita** | O mesmo, à direita |
| **Perto** | O objeto no centro e muito perto da câmara |
| **Nada** | Sem objeto, e o objeto no centro mas longe |

## Programa em Python

Nesta ficha usa Python: o ecrã de sensores permite voltar a ensinar a cor. Mantém carregado **A** até aparecer, carrega em **B** com o objeto à frente e sai com **A**.

```python
def al_empezar(clase):
    if clase == "Esquerda":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Direita":
        cyberpi.led.on(0, 120, 0)
    elif clase == "Perto":
        cyberpi.led.on(150, 0, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("x %d y %d" % (valores["cam_x"], valores["cam_y"]))
```

## Verificação

Faz 5 vezes cada ordem, em desordem. Repete com outra luz e com outro fundo. O que falha primeiro, o modelo ou a câmara? Vê `cam_visto` no ecrã de sensores para o saberes.

## Para pensar

- Conseguirias escrever as regras à mão com `cam_x`? O que se ganha ao treinar um modelo?
- Se alguém tiver uma camisola da mesma cor, o que acontece?
- Esta câmara não distingue um cão de um gato. Que dados seriam precisos para isso?

## Para ir mais longe

- Com um mBot2, faz com que cada ordem mexa as rodas. Põe o robô em cima de uma caixa da primeira vez, para não cair.
- Acrescenta «Cima» e «Baixo».
