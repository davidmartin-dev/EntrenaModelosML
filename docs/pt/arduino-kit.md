# Kit de Arduino UNO R4 WiFi (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../kit-arduino.md).

A Arduino UNO R4 WiFi, com a placa de expansão e os módulos do kit escolar, pode medir e criar as linhas de um projeto de **Números (sensores)**. Não é preciso programar. As linhas guardam-se na placa, por isso pode-se medir longe do computador.

![Janela «Registar com o kit Arduino»](../img/guia/pt/24-kit-arduino.webp)

Precisas de um computador com o [IDE do Arduino](https://www.arduino.cc/en/software), Chrome ou Edge e um cabo USB de dados.

Há [quatro atividades preparadas](activities/kit-arduino/README.md) para o 3.º ciclo e o ensino secundário.

## Registar os dados

1. Cria as classes do projeto. O programa leva-as dentro: se depois as mudares, volta a transferi-lo.
2. Carrega no ícone da placa com «+kit», **Registar com o kit Arduino**, marca os sensores que tiveres e transfere o `.zip`. Descomprime-o.
3. Abre `conexiones.html` e liga cada módulo à sua porta, com a placa sem corrente. Pode-se imprimir.
4. Instala as bibliotecas da lista, abre `datos_kit_arduino.ino` e envia-o para a placa. Fecha o Monitor Série.
5. Abre `lector.html` com duplo clique e carrega em **Ligar**. Toca ou tapa cada sensor e vê se muda no gráfico.
6. Escolhe a classe e grava. Cada gravação são 10 linhas, uma por segundo. Pode-se fazer na página ou na placa:

   | Módulo | O que faz |
   | --- | --- |
   | **Potenciómetro** (A1) | Escolhe a classe |
   | **Botão de pressão** (D2) | Grava 10 linhas. Se carregares outra vez, para |
   | **Ecrã OLED** (I2C) | Mostra a classe, as linhas guardadas e as medidas |
   | **Led** (D3) e **buzzer** (D5) | Avisam ao começar e ao terminar |

7. Carrega em **Guardar CSV**. No projeto, carrega em **Importar** e escolhe esse ficheiro. Cada linha vai para a sua classe.

Os módulos da tabela são opcionais. Se não tens o potenciómetro ou o botão de pressão, **desmarca-os** ao transferir: um botão desligado pode dar toques falsos. A matriz da própria placa mostra o número da classe, e uma cruz se faltar um sensor.

![Leitor de dados da placa](../img/guia/pt/25-lector-placa.webp)

## Medir longe do computador

Alimenta a placa com uma bateria USB e grava com o potenciómetro e o botão de pressão. Ao voltar, liga o cabo e abre `lector.html`: as linhas aparecem sozinhas. Depois de guardar o CSV, carrega em **Apagar a placa** para ganhar espaço.

- As linhas continuam na placa mesmo que se desligue ou se tire o cabo.
- Com o acelerómetro cabem 272. Com os cinco sensores, 177. A janela de transferência diz quantas cabem com os que escolheres.
- Se enviares um programa com outros sensores ou outras classes, as linhas anteriores apagam-se ao começar a gravar. Guarda-as antes.

## O que mede cada sensor

Cada linha resume um segundo, com 50 leituras.

| Sensor | Porta | Colunas |
| --- | --- | --- |
| Acelerómetro | I2C | Por cada eixo: média, variação, mínimo e máximo (`eje_x_media`, `eje_x_var`...), em m/s². E a força total: `eje_total_media` e `eje_total_var` |
| Som | A2 | `ruido_media`, `ruido_var` e `ruido_max`, de 0 a 1023: quanto sobe e desce o sinal a cada 20 milésimos de segundo |
| Som por tons | A2 | Dez colunas `bandas_`, explicadas [mais abaixo](#reconhecer-sons) |
| Luz | A0 | `brillo_media` e `brillo_var`, de 0 a 1023 |
| Temperatura e humidade | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Pressão | I2C | `presion_aire` (hPa) |

- **O som (ruído) é só o nível.** Diz se há silêncio ou barulho. Para saber o que soa, usa o som por tons.
- **Se o acelerómetro, a pressão ou a temperatura não responderem,** a placa avisa e não grava. Com a luz e o som não consegue saber: verifica-os no gráfico.
- **As linhas repetidas são descartadas ao importar.** A temperatura, a humidade e a pressão mudam devagar: usa-as com outros sensores.

## Reconhecer sons

**Som por tons (grave ou agudo)** usa o mesmo módulo de som, em A2. A cada segundo mede que parte do que soa é grave e que parte é aguda. Não grava nem guarda o som: na placa e no CSV ficam só estes números.

| Colunas | O que dizem |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Percentagem do som em cada zona. Somam 100. Os cortes estão perto de 400, 750, 1400, 2300 e 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Força média, máxima e variação, em decibéis da placa (não são os de um sonómetro) |
| `bandas_sonando` | Percentagem do segundo que soa quase tão forte como o máximo: pouco numa palma, muito num apito longo |

Para funcionar bem:

- **Escolhe sons diferentes entre si**, como palma, apito, voz e silêncio. Duas palavras não se distinguem.
- **Repete o som durante toda a gravação.** São 10 linhas, uma por segundo: bate uma ou mais palmas em cada segundo.
- **Grava 30 ou mais linhas por classe**, perto e longe, e com mais de uma pessoa.
- **Acrescenta uma classe «ruído da aula»** com o que se ouve normalmente: cadeiras, passos e gente a falar. Sem ela, a placa confunde o ruído com algum dos sons.
- **A resposta chega entre um e dois segundos depois.** Um som muito curto pode ficar partido entre duas medidas.

Com este sensor o programa do modelo não apita ao mudar de classe, porque se ouviria a si próprio. Usa o led.

## Levar o modelo para a placa

A placa mede e responde sozinha, sem computador nem internet. São precisos dois módulos experimentais, que a administração instala em *Administração > Módulos*: **Árvore para o kit Arduino** (`numeros_kit_arduino`) e **Kit de Arduino UNO R4 WiFi** (`kit_arduino`).

1. Em **2. Gerar modelo**, treina com **Árvore para o kit Arduino**. A ficha diz quanto ocupa na placa e avisa dos problemas dos dados. Também servem os outros algoritmos de números.
2. Em **4. Transferências**, transfere **Kit de Arduino UNO R4 WiFi** e descomprime-o.
3. Com os mesmos módulos ligados, envia para a placa o programa `kit_….ino`. Usa as mesmas bibliotecas que para registar.

A cada segundo, a matriz mostra o número da classe, ou um ponto de interrogação se a segurança for menor que 60 %. O ecrã mostra o nome e as percentagens. Quando a classe muda, o led acende-se e o buzzer apita.

### Mudar o que faz

No início do programa está **a tua parte**:

| O quê | Para quê |
| --- | --- |
| `SEGURIDAD` | Percentagem abaixo da qual a resposta é «não sei» |
| `alEmpezar(clase)` | Executa-se uma vez quando a classe muda. Cada classe tem o seu lugar: `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | Executa-se a cada segundo. `valorDe("brillo_media")` dá o que mediu um sensor |

### Verificar que responde igual à plataforma

![Página que mostra o que a placa reconhece](../img/guia/pt/65-placa-reconoce.webp)

1. Abre o `lector.html` dessa transferência e liga a placa. Verás a classe, as percentagens e as medidas.
2. Mexe a placa ou muda o que mede durante um minuto e guarda o CSV. Traz a classe que a placa escolheu.
3. Envia-o em **3. Testes**: o total tem de ser 100 %. Essa percentagem diz que as duas contas são iguais, não que o modelo acerte.

## Se alguma coisa falhar

| O que acontece | O que fazer |
| --- | --- |
| A placa não responde | Verifica se enviaste o programa do projeto e se escolheste a sua porta |
| Não se consegue abrir a porta | Fecha o Monitor Série e os outros separadores com o leitor |
| Falta uma biblioteca ao enviar o programa | Instala-a em *Ferramentas > Gerir bibliotecas*, com as suas dependências |
| A matriz mostra uma cruz | Um sensor não responde. O ecrã e o leitor dizem qual |
| A placa responde sempre o mesmo | Verifica no gráfico se as medidas mudam e se cada módulo está na sua porta |
| Faltam linhas | Carrega em **Ler outra vez** |

## O que se testou

O registo de dados e o programa com o modelo estão validados numa Arduino real. Numa placa simulada, o modelo dá as mesmas respostas que a plataforma com os cinco algoritmos. Na placa respondem a luz, o som, o potenciómetro, o botão de pressão, o acelerómetro e o ecrã, e a memória conserva-se. A temperatura e humidade e a pressão estão por testar.

O som por tons está validado numa Arduino real, e na simulada reconhece o mesmo que a plataforma. No computador, com gravações da internet que o modelo não tinha ouvido e o microfone imitado, acertou em média umas 9 em cada 10 vezes entre quatro sons (pancadas ou palmas, alarme ou sirene, risos e silêncio).
