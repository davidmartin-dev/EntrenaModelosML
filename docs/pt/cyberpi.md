# CyberPi (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../cyberpi.md).

Uma CyberPi da Makeblock pode medir com os seus sensores e criar as linhas de um projeto de **Números (sensores)**. Serve com a placa sozinha ou com qualquer combinação de módulos: escolhes os que tiveres. A plataforma prepara o programa e tu carrega-lo com o [mBlock](https://ide.mblock.cc). Não é preciso programar. Depois, [levas o modelo treinado para a placa](#levar-o-modelo-para-a-placa).

![Janela «Registar com CyberPi»](../img/guia/pt/23-cyberpi.webp)

Precisas do Chrome ou do Edge num computador e do cabo USB, que tem de estar ligado enquanto gravas.

Há [quatro atividades preparadas](activities/cyberpi/README.md): uma só com a placa, duas com sensores dos kits e uma com a Smart Camera.

## Registar os dados

1. Cria as classes do projeto. O programa leva-as dentro: se depois as mudares, volta a transferi-lo.
2. Carrega no ícone da placa, **Registar com CyberPi**, marca os teus sensores e escreve quantos tens de cada um.
3. Transfere o **programa** (`.mblock`) e o **leitor** (`lector.html`). O leitor serve para todos os projetos.
4. Em ide.mblock.cc, abre o `.mblock` a partir do computador e envia-o para a placa no modo **Carregar**.
5. No mBlock, desliga a placa ou fecha o separador, sem tirar o cabo.
6. **Antes de gravar**, abre `lector.html` com duplo clique, carrega em **Ligar** e escolhe a porta. A placa pode reiniciar ao ligar, e então perde as linhas que tivesse.
7. Na placa:

   | Controlo | O que faz |
   | --- | --- |
   | **A** | Passa de página no ecrã de sensores e vai para o de gravar. Daí, volta aos sensores |
   | **Joystick**, para cima ou para baixo | Muda de classe |
   | **B** | Grava 10 linhas, uma por segundo. Mantém-no carregado para parar |
   | **Joystick**, para a direita | Envia outra vez todas as linhas, caso o leitor avise de que falta alguma |

8. No leitor, carrega em **Guardar CSV**. No projeto, carrega em **Importar** e escolhe esse ficheiro. Cada linha vai para a sua classe.

**Verifica os sensores antes de gravar.** Um sensor que não está ligado marca 0, tal como um que mede 0, e a placa não os consegue distinguir. Toca-lhes ou tapa-os e vê se o valor muda. Se aparecer `FALLA`, essa placa não consegue ler o sensor: transfere o programa sem ele.

**As linhas repetidas são descartadas ao importar.** Com sensores que quase não mudam (temperatura, humidade) podem ficar poucas. Varia um pouco a situação enquanto gravas.

## O que mede cada sensor

Cada linha resume um segundo. Os sensores rápidos são lidos 50 vezes, e os outros repartem o tempo que resta.

| Sensor | Colunas |
| --- | --- |
| Acelerómetro | Por cada eixo: média, variação, mínimo e máximo (`acel_x_media`, `acel_x_var`...), em m/s². E a força total: `acel_fuerza_media` e `acel_fuerza_var` |
| Giroscópio | Por cada eixo: `giro_x_media` e `giro_x_var`... |
| Inclinação | `cabeceo` e `balanceo`, em graus |
| Luz e volume da placa | `luz_placa`, `volumen_media` e `volumen_max` (de 0 a 100) |
| Distância, ultrassons, luz, temperatura, humidade do solo, chama, cursor deslizante | Uma coluna com a média |
| Humiture | `aire_temp` y `aire_humedad` |
| Gás (MQ2), íman, presença, botão, tátil | 1 se aconteceu alguma coisa durante esse segundo |
| Som | `sonido_media` y `sonido_max` |
| Joystick, ângulo, cor, linha, movimento e sensor de ciências | Uma coluna por dado |
| Smart Camera | Se vê a cor aprendida (`cam_visto`), onde (`cam_x`, `cam_y`) e o seu tamanho (`cam_ancho`, `cam_alto`). Não guarda fotografias |
| mBot2 | Velocidade de cada roda |

Com dois módulos iguais, as colunas do segundo acabam em `_2`. O máximo são 60 colunas.

Com a Smart Camera, no ecrã de sensores põe à frente um objeto de cor viva e carrega em **B** para que a aprenda.

## Levar o modelo para a placa

A placa mede com os seus sensores e responde sozinha, sem computador nem internet. É preciso o módulo experimental **CyberPi (mBlock)** (`cyberpi_mblock`), que a administração instala em *Administração > Módulos*.

1. Treina com qualquer algoritmo de números. **Árvore de decisão** e **Floresta aleatória** são os que menos ocupam.
2. Em **4. Transferências**, procura **CyberPi (mBlock)**, escolhe **Python** e transfere o `.mblock`. Para programar com blocos, vai a [Com blocos](#com-blocos).
3. Abre-o em ide.mblock.cc e envia-o para a placa no modo **Carregar**. Os sensores têm de ser os mesmos que ao gravar.
4. A cada segundo, o ecrã mostra a classe e as percentagens, e as luzes mudam de cor com a classe. Se a percentagem não chegar aos 60 %, aparece `NO LO SE`.

Mantém carregado **A** para ver os sensores em direto, e carrega em **A** outra vez para continuar. Com a Smart Camera, ensina-lhe aí a cor com **B**.

### Mudar o que faz

No início do programa está a parte que os alunos podem mudar:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] é o que se acabou de medir
```

`al_empezar` executa-se ao mudar de classe, e `en_cada_medida`, a cada segundo. `"?"` é «não sei». Se houver um erro nessa parte, o ecrã mostra-o e o programa recomeça ao fim de cinco segundos.

### Com blocos

Escolhe **Blocos** ao transferir. O `.zip` traz a extensão (`emml_modelo.mext`), o modelo como texto (`modelo.txt`), um programa de exemplo e um LEEME com os nomes das classes e das colunas.

1. **Uma vez por conta da Makeblock:** em [ext.mblock.cc](https://ext.mblock.cc), carrega em **Import data**, escolhe `emml_modelo.mext` e carrega em **Preview**. A extensão é a mesma para todos os modelos.
2. Escolhe a CyberPi e o modo **Carregar**. No início, põe **usar o modelo** e cola lá dentro todo o texto de `modelo.txt`. O bloco fica muito largo: é normal.
3. Num **para sempre**, põe **medir e decidir** e **mostrar a resposta no ecrã**. Envia-o para a placa.

| Bloco | Para que serve |
| --- | --- |
| **usar o modelo** | Lê o modelo e espera que os seus sensores respondam |
| **medir e decidir** | Mede um segundo e escolhe a classe |
| **classe reconhecida**, **a classe é…?** | A resposta. `?` é «não sei» |
| **acabou de começar…?** | Verdadeiro só na medida em que a classe muda |
| **segurança**, **percentagem de…** | De 0 a 100 |
| **valor medido de…** | O que essa coluna mediu |
| **segurança mínima** | Com menos, a resposta é «não sei». Começa em 60 |
| **mostrar a resposta**, **enviar a medida pelo cabo** | No ecrã, ou para `lector.html` |

Se voltares a treinar, cola o texto novo: o resto do programa serve na mesma. Enquanto a extensão não estiver publicada, é preciso carregá-la em cada projeto e não funciona sem a conta em que foi instalada. `exemplo.mblock` abre-se bem na janela de **Preview**. O texto pode ocupar no máximo 24 KB. Uma árvore ocupa menos de 1 KB.

### Verificar que responde igual à plataforma

Abre `lector.html`, liga a placa e deixa-a medir. O CSV traz a classe que a placa escolheu, sem ter em conta a segurança mínima. Com blocos, é preciso **enviar a medida pelo cabo**. Envia-o em **3. Testes**: o modelo tem de acertar 100 % das linhas, porque a «clase» é a resposta da placa.

### Limites

- O programa inteiro ocupa no máximo 60 KB. Se não couber, a transferência avisa. Uma floresta de 50 árvores com 450 linhas muito misturadas ocupa uns 50 KB. **Vizinhos mais próximos** guarda todas as linhas e é o que se enche mais depressa.
- Se mudares os nomes ou a ordem das colunas, não se pode transferir.
- Responde entre um e dois segundos depois do que acontece.

## O que se testou numa placa real

Com o firmware 44.01.016: o cabo, e os módulos de distância, luz, temperatura, Humiture, humidade do solo, chama, íman, joystick, cursor deslizante e MQ2. Os outros são lidos como indica a documentação da Makeblock, mas estão por testar. O programa de Python com o modelo também está testado na placa. Os blocos também, no mBlock na web.
