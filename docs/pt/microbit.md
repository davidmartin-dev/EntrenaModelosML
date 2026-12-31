# Registar dados com micro:bit V2 (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../microbit.md).

Uma micro:bit V2 pode medir com os seus sensores e criar as linhas de um projeto de **Números (sensores)**. A plataforma prepara o programa da placa e tu carrega-lo com o [MakeCode](https://makecode.microbit.org). Não é preciso programar.

![Janela «Registar com micro:bit»](../img/guia/pt/21-microbit-una-placa.webp)

## Com uma placa

1. Cria as classes do projeto (por exemplo, *Parado*, *Andar* e *Saltar*). O programa leva-as dentro: se depois as mudares, volta a transferi-lo.
2. Carrega no ícone da placa, **Registar com micro:bit**, escolhe os sensores e carrega em **Transferir programa**.
3. Em makecode.microbit.org, carrega em **Importar**, **Importar ficheiro** e escolhe o ficheiro `.mkcd`. Depois carrega o programa na placa com **Transferir**.
4. Na placa:

   | Botão | O que faz |
   | --- | --- |
   | **B** | Muda de classe. O ecrã mostra o seu número |
   | **A** | Grava 10 linhas, uma por segundo. Se já estiver a gravar, para |
   | **A+B**, duas vezes seguidas | Apaga tudo o que está guardado. Da primeira vez mostra «?» |

   O LED do canto pisca com cada linha. O visto indica que terminou, e a caveira, que a memória está cheia.
5. Desliga a placa e volta a ligá-la. Na unidade **MICROBIT**, abre **MY_DATA.HTM** e transfere o CSV.
6. No projeto, carrega em **Importar** e escolhe o CSV. Cada linha vai para a sua classe.

**Transfere o CSV antes de carregar outro programa:** ao carregar um programa apagam-se os dados guardados.

## Com duas placas

Uma placa mede e a outra, ligada ao computador, guarda. A que mede pode ir na roupa ou num objeto, e os seus botões ficam livres para usar como sensores.

1. Escolhe **Duas placas** e um grupo de rádio diferente para cada par da turma.
2. Transfere os dois programas e carrega cada um na sua placa.
3. Grava com os botões da placa que guarda. Uma cruz no seu ecrã indica que não chega nada da outra.
4. Transfere o CSV da placa que guarda, como no caso anterior. As linhas também saem por USB: no MakeCode, **Mostrar dados do dispositivo** e o botão de guardar o texto em bruto. Esse ficheiro `.txt` também se pode importar.

![Registar com duas micro:bit por rádio](../img/guia/pt/22-microbit-dos-placas.webp)

## O que mede cada sensor

Cada linha resume um segundo com 50 leituras, em números inteiros.

| Sensor | Colunas |
| --- | --- |
| Acelerómetro | Por cada eixo: média, variação, mínimo e máximo (`media_x`, `var_x`, `min_x`, `max_x`...). E a força total: `fuerza_media` e `fuerza_var`. Em milésimas de g: a placa parada marca uns 1000 de força |
| Microfone | `sonido_media` e `sonido_max` (volume, de 0 a 255) e `golpes` (vezes que o volume sobe de repente). Não reconhece palavras: para isso há a [palavra de ativação](#a-palavra-de-ativação) |
| Luz | `luz` (de 0 a 255), medida com o ecrã. Só nota a luz forte: com a luz normal de um quarto pode marcar 0 |
| Temperatura | `temperatura` do processador, em °C. Costuma ser um pouco maior do que a do ar |
| Bússola | `campo_x`, `campo_y` e `campo_z` (campo magnético, em µT). A placa pode pedir que a calibres: inclina-a até encher o ecrã |
| Botões | `boton_a` e `boton_b`: 1 se foram premidos durante esse segundo |
| Logótipo | `logo`: 1 se foi tocado durante esse segundo |

## Treinar um modelo para a placa

O algoritmo **Árvore para micro:bit V2** é um módulo experimental à parte: o administrador instala-o com o seu `.zip` em *Administração > Módulos*. Depois aparece em **2. Gerar modelo** dos projetos de números.

- **Uma árvore** desenha-se na ficha e pode-se ler. **Uma floresta pequena** junta 10 árvores que votam e costuma acertar mais com gestos.
- O modelo usa números inteiros, como a placa, para as duas responderem o mesmo.

Antes de aprender verifica as linhas, e na ficha do modelo deixa escrito o resultado, em **Verificações**:

| O que vê | Avisa | Não continua |
| --- | --- | --- |
| Tamanho | Mais de 45 KB | Mais de 100 KB (o programa vazio deixa livres uns 173 KB) |
| Linhas por classe | Menos de 20, ou uma classe com mais do triplo de outra | Menos de 5 |
| Colunas | Mais de 18, ou alguma que nunca muda | Se não são as de uma micro:bit |
| Valores | | Com decimais ou impossíveis para o sensor |
| Lugar | Se o modelo se apoia na luz, na temperatura ou na bússola e há outros sensores | |

O tamanho é uma estimativa, ajustada com o compilador oficial. O modelo pode-se usar em **Testes** e transferir também para TurboWarp, App Inventor, Python e HTML.

## Levar o modelo para a placa

O exportador **micro:bit V2 (MakeCode)** é outro módulo experimental: o administrador instala-o com o seu `.zip` em *Administração > Módulos*. Só aparece nos modelos do algoritmo anterior.

1. Em **4. Transferências**, escolhe o modelo e transfere **micro:bit V2 (MakeCode)**.
2. Em makecode.microbit.org, carrega em **Importar**, **Importar ficheiro** e escolhe o `.mkcd`. Liga a placa e carrega em **Transferir**.
3. Usa a placa como ao gravar as linhas. O ecrã mostra o número da classe, ou «?» se o modelo não tem a certeza.

![O projeto aberto no MakeCode](../img/microbit-makecode.png)

A placa mede um segundo, decide e volta a medir, sem computador nem internet. Os blocos estão no grupo **O meu modelo**:

| Bloco | Para que serve |
| --- | --- |
| **ao começar** uma classe | Fazer algo quando a placa começa a reconhecê-la |
| **ao terminar** uma classe | Fazer algo quando deixa de a reconhecer. Dá a **duração** em milissegundos |
| **deteta-se** uma classe | Usá-lo dentro de um «se» |
| **classe reconhecida** e **votos** | Mostrá-los, enviá-los por rádio ou guardá-los |
| **segurança mínima** | Com menos votos, a resposta é **não sei**. Começa em 60 de 100 |
| **mudar de classe após 2 medidas iguais** | Evitar mudanças por um segundo solto. A placa demora mais a responder |
| **escrever cada medida por USB** | Ver a classe, a segurança e as colunas, e comparar a resposta com a de **Testes** |

- «Não sei» aparece quando os votos estão repartidos. Perante algo que nunca viu, o modelo pode enganar-se com muita segurança: grava também uma classe com outras coisas.
- Se voltares a treinar, transfere outra vez o projeto. Os blocos que tiveres acrescentado não se copiam para o novo.
- Se o modelo usa o microfone, a placa ouve-se a si própria quando o programa faz soar alguma coisa.

### A palavra de ativação

Ao transferir **micro:bit V2 (MakeCode)** podes escolher a **palavra de ativação** «música», em castelhano. O projeto leva então o bloco **ao ouvir «música»**, no grupo **Palavra**. Funciona ao mesmo tempo que o teu modelo e sem internet.

- A palavra já vem treinada e não se pode trocar por outra. Para usar as vossas, ver [As vossas próprias palavras](#as-vossas-próprias-palavras).
- **Nem sempre acerta.** No teste com uma placa ouviu 18 de 20. Com gravações de outras vozes ouviu entre 80 e 85 em cada 100, e julgou ouvi-la cerca de uma vez por hora de fala. Não a uses para nada importante.
- Se não a ouvir, baixa a segurança mínima ou aproxima-te da placa. Se se ativar sozinha, sobe-a para 80.
- A placa ouve o tempo todo, mas não guarda nem envia o som.
- Usa cerca de um terço do processador e uns 50 KB. A primeira transferência demora mais, porque o MakeCode tem de compilar essa parte pela internet.
- No simulador o bloco não faz nada: é preciso testá-lo na placa.

A rede foi treinada com [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/), da MLCommons (CC-BY 4.0).

### As vossas próprias palavras

A placa pode ouvir **de uma a três palavras gravadas pelo grupo**. São precisos outros dois módulos experimentais, que o administrador instala em *Administração > Módulos*: **Palavras para micro:bit V2** (`audio_palabras`) e **Palavras na micro:bit V2 (MakeCode)** (`microbit_palabras`). O primeiro precisa do TensorFlow, como os outros algoritmos com redes.

1. Cria um projeto de **sons** com uma classe por palavra e outra chamada **Outras palavras**.
2. Na classe da palavra, abre o **Microfone** e carrega em **Gravar palavras**. Di-la várias vezes, com um segundo de silêncio entre uma e outra. Cada vez será um exemplo. Se já tens uma gravação longa, marca **Guardar cada palavra da gravação como um exemplo** antes de a enviar.
3. Em **Outras palavras**, grava com **Gravar** conversa, outras palavras e o ruído da sala: meio minuto ou mais.
4. Treina com **Palavras para micro:bit V2** e lê os avisos da ficha.
5. Em **4. Transferências**, transfere **Palavras na micro:bit V2 (MakeCode)** e importa-o no MakeCode como os outros.

O que faz com que funcione:

- **Palavras de três sílabas ou mais**, que não se pareçam entre si.
- **Que grave quem vai usar a placa**, pelo menos 3 vezes. As vozes que não gravaram reconhecem-se muito pior.
- **24 gravações ou mais** de cada palavra, mudando um pouco a distância e o volume.

| Bloco | Para que serve |
| --- | --- |
| **ao ouvir** uma palavra | Fazer algo quando a placa a reconhece |
| **segurança mínima** | Começa em 70 de 100. Sobe-a se disparar sozinha e baixa-a se não ouvir a palavra |
| **segurança de** uma palavra **agora** | Ver como muda enquanto falas |

Para medir como corre na tua placa, faz com que «ao ouvir» some um a uma variável e mostre o número. Diz a palavra 20 vezes e vê quantas conta. Depois deixa a placa 10 minutos numa conversa sem a dizer: tudo o que contar são falsos alarmes.

A rede de partida e as palavras de comparação estão em castelhano. Com palavras noutras línguas pode haver mais falsos alarmes.

Há [cinco atividades preparadas](activities/microbit/README.md), adaptadas das do CreateAI, com o seu programa pronto a colar.

## Conselhos

- Escolhe só os sensores necessários. Com menos colunas cabem mais linhas e o modelo é mais fácil de perceber.
- Usa sempre os mesmos sensores num projeto: todas as linhas devem ter as mesmas colunas.
- A plataforma descarta as linhas repetidas. Com sensores que mudam pouco, como só a temperatura, ficarão poucas.
- Grava cada classe várias vezes, com pessoas diferentes e a placa colocada da mesma forma.
- A micro:bit V1 não serve: não tem registo de dados, microfone nem logótipo tátil.

## Um CSV próprio com coluna «clase»

**Importar** aceita qualquer CSV com cabeçalho e uma coluna chamada `clase` (ou `class`, `classe`, `Klasse`, `klasea`, `etiqueta` ou `label`) em qualquer posição. As classes que não existirem são criadas.
