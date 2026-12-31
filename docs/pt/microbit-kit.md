# Kit de micro:bit V2 (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../kit-microbit.md).

A micro:bit V2, com a sua placa de expansão e os módulos do kit escolar, pode medir e criar as linhas de um projeto de **Números (sensores)**. Não é preciso programar. Podem-se misturar os módulos do kit com os sensores que a placa já tem.

![Janela «Registar com o kit micro:bit»](../img/guia/pt/26-kit-microbit.webp)

Precisas de um computador com Chrome ou Edge, um cabo USB de dados e as pilhas da placa de expansão. Se só vais usar os sensores da própria placa, também serve [Registar com micro:bit](microbit.md).

Há [cinco atividades preparadas](activities/kit-microbit/README.md) para o 3.º ciclo e o ensino secundário.

## Registar os dados

1. Cria as classes do projeto. O programa leva-as dentro: se depois as mudares, volta a transferi-lo.
2. Carrega no ícone da placa com «+kit», **Registar com o kit micro:bit**, marca os módulos e os sensores, e transfere o `.zip`. Descomprime-o.
3. Abre `conexiones.html` e liga cada módulo como diz a tabela, com a placa de expansão desligada e sem o cabo USB. Pode-se imprimir.
4. Liga a placa de expansão com as suas pilhas.
5. Em [makecode.microbit.org](https://makecode.microbit.org), carrega em **Importar > Importar ficheiro**, escolhe o `.mkcd` e transfere-o para a placa. Depois **fecha esse separador**: se ficar aberto, fica com os dados do cabo.
6. Abre `lector.html` com duplo clique e carrega em **Ligar**. Usa cada sensor e vê se muda no gráfico.
7. Escolhe a classe e grava. Cada gravação são 10 linhas, uma por segundo. Pode-se fazer na página ou com os botões:

   | Botão | O que faz |
   | --- | --- |
   | **B** | Muda de classe. O ecrã mostra o seu número |
   | **A** | Grava 10 linhas. Se carregares outra vez, para |
   | **A+B**, duas vezes seguidas | Apaga o que está guardado na placa |

8. Carrega em **Guardar CSV**. No projeto, carrega em **Importar** e escolhe esse ficheiro. Cada linha vai para a sua classe.

## Medir longe do computador

Bastam as pilhas. As linhas guardam-se na placa e continuam lá mesmo que se desligue. Ao voltar, liga o cabo e abre `lector.html`: aparecem sozinhas. Também estão no ficheiro `MY_DATA.HTM` da unidade MICROBIT.

- A janela de transferência diz quantas linhas cabem, mais ou menos: umas 1900 com nove colunas.
- **Carregar outro programa na placa apaga as linhas.** Guarda-as antes.

## Onde vai cada módulo

Com o ecrã aceso, a micro:bit deixa livres três pinos analógicos (P0, P1 e P2) e cinco digitais (P16, P15, P14, P13 e P8). O programa distribui-os por ordem. Se não couberem todos, a janela avisa.

- O sinal vai para o pino da tabela, **VCC a 3V3** e **GND a GND**. Não uses 5 V: pode estragar a micro:bit.
- **Põe as pilhas** também quando a placa estiver ligada por USB. Nos testes, os módulos só mediam bem com elas.
- Usa a mesma alimentação ao gravar e ao reconhecer.

## O que mede cada módulo

Cada linha resume um segundo, com 50 leituras (10 nos ultrassons).

| Módulo | Pinos | Colunas |
| --- | --- | --- |
| Joystick (sem o seu botão) | 2 analógicos | Por cada eixo: média, variação, mínimo e máximo (`joystick_x_media`...) |
| Humidade da terra, luz LDR, temperatura NTC, luz ambiente, ultravioleta, nível de água, vapor, potenciómetro | 1 analógico | `_media` e `_var`, de 0 a 1023 (`tierra_media`, `ldr_var`...) |
| Vibração e força | 1 analógico | `_media`, `_var` e `_max`, de 0 a 1023 (`vibracion_max`, `apriete_media`...) |
| Ultrassons | 2 digitais | `eco_media`, `eco_min` e `eco_max`, em centímetros, e `eco_cambio`: negativo se algo se aproxima. Sem eco, 400 |
| Reed, barreira, tátil, Hall, segue-linhas, obstáculo, presença, fim de curso | 1 digital | `_si`: percentagem do segundo com sinal. `_cambios`: quantas vezes mudou |

Os sensores da placa dão as mesmas colunas que em [Registar com micro:bit](microbit.md).

- **A placa não sabe se um módulo está ligado.** Um pino solto dá números que dançam. Verifica-os no gráfico antes de gravar.
- **Em alguns módulos de sim ou não o sinal é ao contrário** (100 quando não acontece nada). Ao modelo tanto lhe faz.
- **Um módulo de sim ou não, sozinho, não precisa de um modelo:** basta um «se... então». Usa-o com outros sensores.
- **Faltam de propósito** a temperatura LM35 e o gás MQ-2, que pedem mais de 3,3 V, a chama, por segurança, e o microfone do kit, porque o da placa é melhor.

## Reconhecer sons

**Microfone, por tons (grave ou agudo)** está entre os sensores da própria placa e não gasta pinos. A cada segundo mede que parte do que soa é grave e que parte é aguda. Não grava nem guarda o som: na placa e no CSV ficam só estes números, de 0 a 100.

| Colunas | O que dizem |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Percentagem do som em cada zona. Os cortes estão perto de 400, 750, 1400, 2200 e 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Força média, máxima e variação, em decibéis da placa (não são os de um sonómetro) |
| `tonos_sonando` | Percentagem do segundo que soa quase tão forte como o máximo: pouco numa palma, muito num apito longo |

Para funcionar bem:

- **Escolhe sons diferentes entre si**, como palma, apito, voz e silêncio. Para palavras há [as palavras próprias](microbit.md#as-vossas-próprias-palavras), que são outro tipo de projeto.
- **Repete o som durante toda a gravação.** São 10 linhas, uma por segundo: bate uma ou mais palmas em cada segundo.
- **Grava 30 ou mais linhas por classe**, perto e longe, e com mais de uma pessoa.
- **Acrescenta uma classe «ruído da aula»** com o que se ouve normalmente: cadeiras, passos e gente a falar. Sem ela, a placa confunde o ruído com algum dos sons.
- **A resposta chega entre um e dois segundos depois.** Um som muito curto pode ficar partido entre duas medidas.
- **O simulador do MakeCode dá 0 nestas colunas.** Testa-o na placa.

## Levar o modelo para a placa

A placa mede, decide e move as saídas do kit sozinha, sem computador nem internet. São precisos dois módulos experimentais, que a administração instala em *Administração > Módulos*: **Árvore para o kit micro:bit** (`numeros_kit_microbit`) e **Kit de micro:bit V2** (`kit_microbit`).

1. Em **2. Gerar modelo**, treina com **Árvore para o kit micro:bit**. A ficha diz quanto ocupa na placa e avisa dos problemas dos dados. Os outros algoritmos usam decimais e não servem para esta transferência.
2. Em **4. Transferências**, transfere **Kit escolar de micro:bit** e descomprime-o.
3. Abre `conexiones.html`. Deixa os sensores nos mesmos pinos e acrescenta as saídas que quiseres.
4. Importa o `.mkcd` no MakeCode, transfere-o para a placa e liga as pilhas.
5. Carrega no botão **A**: a placa testa as saídas uma a uma.

O ecrã mostra o número da classe, ou «?» se a segurança for menor que 60 %. As três primeiras classes acendem ainda o vermelho, o amarelo e o verde do semáforo.

### As saídas

Usam os pinos que os sensores deixam livres, por isso mudam de um projeto para outro. A tabela de `conexiones.html` diz quais são.

| Saída | Pinos | Corrente (fio vermelho) | Bloco |
| --- | --- | --- | --- |
| Servo | Conectores S1 a S8 da placa de expansão | VIN | **mover servo** para uns graus |
| Semáforo | 3 | Não leva | **semáforo**: uma luz |
| Fita de 30 leds | 1 | VIN | **fita**: acender leds de uma cor |
| Buzzer passivo | 1 | 3V3 | **apitar**, e os blocos de música do MakeCode |

- Primeiro reserva-se lugar para o semáforo, depois para o buzzer e no fim para a fita. Se uma não couber, o seu bloco não aparece: usa menos sensores.
- **apitar** soa também no altifalante da placa, mesmo sem buzzer.
- Se o modelo usa o microfone, a placa ouve os seus próprios apitos e o ruído do servo.

### Os blocos do modelo

Em **O meu modelo** estão **ao começar** e **ao terminar** uma classe, **deteta-se**, **classe reconhecida**, **votos**, **medida de** uma coluna, **segurança mínima** e **mudar de classe após 2 medidas iguais**. Por exemplo, para abrir uma porta: **ao começar** «perto», **mover servo** S8 para 90 graus.

### Verificar que responde igual à plataforma

![Página que mostra o que a placa reconhece](../img/guia/pt/65-placa-reconoce.webp)

1. Fecha o separador do MakeCode, abre o `lector.html` dessa transferência e liga a placa. Verás a classe, as percentagens e as medidas.
2. Muda o que os sensores medem durante um minuto e guarda o CSV. Traz a classe que a placa escolheu.
3. Envia-o em **3. Testes**: o total tem de ser 100 %. Essa percentagem diz que as duas contas são iguais, não que o modelo acerte.

## Se alguma coisa falhar

| O que acontece | O que fazer |
| --- | --- |
| A placa não responde | Verifica se carregaste o programa do projeto e se escolheste a sua porta |
| Não se consegue abrir a porta, ou faltam muitas linhas | Fecha o separador do MakeCode e os outros separadores com o leitor |
| Um módulo não muda no gráfico | Vê as pilhas da placa de expansão e os três fios do módulo |
| O ecrã mostra uma caveira | A memória está cheia: guarda o CSV e apaga a placa |
| Faltam linhas | Carrega em **Ler outra vez** |
| O servo ou a fita não fazem nada com o botão A | O seu fio vermelho vai para VIN, e as pilhas têm de estar ligadas |
| A placa responde sempre o mesmo | Verifica no gráfico se as medidas mudam e se cada sensor está no seu pino |

## O que se testou

O registo de dados, o programa com o modelo e as saídas estão validados numa micro:bit real. Nela mediram bem a humidade da terra, a LDR, a vibração, a força, os ultrassons e o joystick. Com o programa de teste anterior, o Reed não deu sinal e a NTC quase não mudou: não está confirmado que agora funcionem. Os outros módulos não foram testados um a um.

O microfone por tons também está validado numa micro:bit real. No computador, com gravações da internet que o modelo não tinha ouvido, acertou em média umas 9 em cada 10 vezes entre quatro sons (pancadas ou palmas, alarme ou sirene, risos e silêncio).
