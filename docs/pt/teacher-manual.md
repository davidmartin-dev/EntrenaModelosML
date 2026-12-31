# Manual do docente

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../manual-docente.md).

O EntrenaModelosML permite que os teus alunos ensinem um computador a reconhecer textos, imagens, sons ou números de sensores. Fazem-no em quatro passos:

1. Reunir exemplos de cada **classe**: «gato» e «cão», «saudação» e «despedida», «sim» e «não»...
2. **Treinar** um modelo com eles.
3. **Testá-lo** com exemplos novos.
4. **Levá-lo** para TurboWarp, App Inventor, uma placa ESP32 ou Arduino, Python ou uma página web.

Tudo acontece no servidor da escola: as fotografias e as vozes dos alunos não saem de lá.

Este manual explica o que o docente pode fazer. Para ver tudo de relance há o [guia visual](visual-guide.md), com capturas de todos os ecrãs. Para os alunos há um [guia curto](student-guide.md) que podes distribuir, e em [atividades](activities/README.md) tens vinte e duas atividades de aula preparadas.

## Índice

1. [Entrar](#1-entrar)
2. [Grupos e projetos](#2-grupos-e-projetos)
3. [O que fazem os alunos](#3-o-que-fazem-os-alunos)
4. [Acompanhar o trabalho da turma](#4-acompanhar-o-trabalho-da-turma)
5. [Conselhos para a sala de aula](#5-conselhos-para-a-sala-de-aula)
6. [Perguntas frequentes](#6-perguntas-frequentes)

---

## 1. Entrar

Abre no navegador o endereço que te der quem administra a plataforma, por exemplo `https://aula-ml.local`. Na página inicial, os alunos entram no seu projeto. Tu carregas em **Acesso para docentes**, em baixo, e entras com o teu utilizador e a tua palavra-passe: a conta é criada por quem administra a plataforma.

![Página inicial](../img/guia/pt/01-portada.webp)

![Acesso para docentes](../img/guia/pt/70-acceso-docentes.webp)

- Da primeira vez, muda a palavra-passe com **Mudar a minha palavra-passe**.
- Depois de 5 tentativas falhadas em 10 minutos, a conta fica bloqueada um bocado.
- O idioma (castelhano, catalão, basco, galego, inglês, alemão, francês, italiano ou português), o tema (claro, escuro ou como o sistema) e as cores (monocromático ou a cores) mudam-se em baixo à direita. O que escolheres aí guarda-se só nesse navegador.
- Em **O meu perfil** escolhes o idioma e o estilo predefinidos para as tuas sessões e para os alunos dos teus grupos (se alguém escolher outro no rodapé, usa-se o seu).
- No rodapé estão também «Acerca do EntrenaModelosML» e os «Termos de utilização e privacidade», que convém ler com a turma.

![Estilo «A cores»: cada passo do projeto tem a sua cor](../img/guia/pt/06-estilo-color.webp)

## 2. Grupos e projetos

### Grupos

Um grupo é uma turma: «8.º B», «Robótica 10.º»... Cria-o escrevendo o nome em **Grupos** e carregando em **+**. Ao escolher um grupo verás os seus projetos e o seu **código**.

![Grupos e projetos](../img/guia/pt/71-mis-grupos.webp)

- **O código do grupo** (por exemplo, `WNGBBKQL`) serve para os alunos criarem os seus próprios projetos na página inicial (*Criar um projeto novo*). Se se espalhar para fora da turma, gera outro com o botão das setas: o anterior deixa de valer.
- **Fechar o grupo**: o botão ao lado faz com que o código deixe de criar projetos, por exemplo quando já estão todos. Os projetos que há continuam a funcionar e pode-se voltar a abrir.
- Se preferes ser tu a criar todos os projetos, não dês o código. Quem administra a plataforma pode até retirar esse formulário da página inicial.

### Projetos

Cada projeto tem um **nome**, um **tipo** (textos, imagens, sons ou números) e uma **palavra-passe** de pelo menos 8 caracteres. Os alunos entram com o nome e a palavra-passe, sem conta pessoal nem correio eletrónico.

- **Um projeto por pessoa** se cada aluno fizer o seu.
- **Um projeto por equipa** se trabalharem em grupo: todos entram com a mesma palavra-passe ao mesmo tempo e veem as alterações dos outros.

Para criar um projeto, preenche **Novo projeto** e carrega no botão de criar. As **instruções** são opcionais. Escrevem-se em Markdown (títulos com `##`, listas com `1.` ou `-`, **negrito** com `**`) e o separador **Pré-visualização** mostra como vão ficar. Os alunos veem-nas numa janela ao entrar e depois com o botão **Instruções**.

![Projeto novo com instruções](../img/guia/pt/72-nuevo-proyecto.webp)

O nome de cada projeto é uma ligação: ao carregar nela, abre-se e vês o mesmo que os alunos. Os ícones de cada linha são estes. Ao deixar o rato sobre um ícone aparece o seu nome:

| Ícone | O que faz |
| --- | --- |
| Documento | Ver ou escrever as instruções |
| Lápis | Mudar o nome |
| Chave | Mudar a palavra-passe. Fecha as sessões abertas: útil se alguém de fora a souber |
| Disco | Mudar a quota de espaço desse projeto (por predefinição, a geral da escola) |
| Pasta com seta | Mover o projeto para outro grupo (aparece se houver mais de um na escola). Mantém os dados, os modelos e a palavra-passe |
| Caixa | Arquivar: o projeto fica só de leitura e ninguém pode entrar. Pode-se restaurar |
| Lixo | Apagar de vez (só aparece nos projetos arquivados) |

Na lista há uma pesquisa e pode-se escolher quantos projetos ver por página.

**Importar um projeto a partir de um .zip** (em baixo, no grupo) cria um projeto com os exemplos de um .zip: cada pasta do .zip é uma classe. Serve para distribuir um conjunto de dados preparado ou para recuperar um projeto exportado noutro ano letivo. Os alunos e o docente podem **exportar** um projeto para .zip na sua página de dados.

![Importar um projeto a partir de um .zip](../img/guia/pt/73-importar-proyecto.webp)

## 3. O que fazem os alunos

Ao abrir um projeto vês o mesmo que os teus alunos. Os quatro passos estão em cima.

### Passo 1: Dados

![Classes e exemplos de imagens](../img/guia/pt/11-datos-imagen.webp)

- **Classes:** criam-se à esquerda, muda-se o nome com o lápis e ordenam-se com as setas. São precisas pelo menos duas, com dois ou mais exemplos cada uma.
- **Exemplos de imagens:** enviam-se ficheiros, arrastam-se para a página ou tiram-se fotografias com a **Câmara**. Com **Rajada**, tiram-se 4 fotografias por segundo enquanto se mantém carregado.

  ![Câmara](../img/guia/pt/13-camara.webp)

- **Exemplos de sons:** ficheiros ou o **Microfone**. Cada segundo gravado é um exemplo. Com **Gravar palavras**, ou marcando **Guardar cada palavra da gravação como um exemplo** antes de enviar um ficheiro, cada exemplo é uma palavra inteira: é preciso deixar um segundo de silêncio entre uma e outra. Convém ter uma classe «fundo» com silêncio e ruído da sala.

  ![Classes e exemplos de sons](../img/guia/pt/14-datos-sonido.webp)

- **Exemplos de textos:** escrevem-se ou colam-se frases, uma por linha, ou enviam-se ficheiros `.txt`.

  ![Classes e exemplos de textos](../img/guia/pt/16-datos-texto.webp)

- **Exemplos de números** (projetos do tipo *Números (sensores)*): cada exemplo é uma linha de medidas, por exemplo de um acelerómetro. Escrevem-se ou colam-se, uma por linha (separadas por vírgulas, ponto e vírgula ou espaços; com ponto e vírgula, a vírgula é decimal), ou enviam-se ficheiros `.csv`. A primeira linha fixa quantos números tem cada linha; se o `.csv` trouxer um cabeçalho, dá nome às colunas. Os nomes mudam-se com o lápis ao lado de **Colunas**.

  ![Classes e linhas de números](../img/guia/pt/17-datos-numeros.webp)

  Se o `.csv` tiver uma coluna `clase`, **Importar** põe cada linha na sua classe. Com placas micro:bit V2, o botão **Registar com micro:bit** (experimental) prepara o programa que mede e cria esse ficheiro: ver [Registar dados com micro:bit V2](microbit.md). **Registar com CyberPi** (experimental) faz o mesmo com a placa da Makeblock e os seus módulos: ver [Registar dados com CyberPi](cyberpi.md). **Registar com o kit Arduino** (experimental) é para a Arduino UNO R4 WiFi com os módulos do kit escolar: ver [Kit de Arduino](arduino-kit.md). **Registar com o kit micro:bit** (experimental) mistura os módulos do seu kit com os sensores da placa: ver [Kit de micro:bit](microbit-kit.md).

- **Mover e apagar:** marcam-se exemplos e movem-se para outra classe ou enviam-se para o **Lixo**. No lixo podem-se restaurar ou apagar de vez.

  ![Lixo do projeto](../img/guia/pt/19-papelera.webp)

- **Duplicados:** a plataforma descarta os exemplos repetidos.
- **Privacidade:** as fotografias guardam-se sem dados de localização nem de câmara.
- Em cima vê-se o **espaço usado** do projeto e a sua quota.

### Passo 2: Gerar modelo

![Gerar modelo](../img/guia/pt/30-generar-modelo.webp)

- Os alunos escolhem um **algoritmo**. Os de *Para começar* funcionam bem com poucos exemplos; os *Avançados* servem para experimentar ou para as placas. Cada um explica como aprende em **Como aprende?** e na janela **Saber mais...**

  ![Como aprende?, aberto](../img/guia/pt/31-como-aprende.webp)

- **Mostrar opções avançadas** mostra mais parâmetros: épocas, aumento de dados, exemplos reservados para validar... **Valores predefinidos** repõe o recomendado.

  ![Opções avançadas de uma rede convolucional](../img/guia/pt/33-opciones-avanzadas.webp)

- Antes de treinar vê-se quanto vai demorar e quando começa, conforme a fila do servidor.
- Enquanto treina vê-se o progresso. Pode-se **pausar**, **retomar** ou **cancelar**. Se o servidor reiniciar, o treino continua sozinho depois.

  ![A treinar](../img/guia/pt/34-entrenando.webp)

- Cada treino cria um modelo em **Modelos do projeto**. Os ícones de cada linha permitem ver a sua ficha, testá-lo, transferi-lo, mudar-lhe o nome ou apagá-lo.

  ![Modelos do projeto](../img/guia/pt/36-modelos.webp)

- A **ficha** diz até que ponto acerta, medido com exemplos que o modelo não viu ao aprender. Mostra também os acertos por classe e a **matriz de confusão**, que diz que classes confunde. É um bom ponto de partida para falar na aula sobre porque se engana.

  ![Ficha do modelo](../img/guia/pt/40-ficha-modelo.webp)

- Nos projetos de números, a ficha da **árvore de decisão** desenha a árvore: as perguntas que faz a cada linha até chegar a uma classe. As árvores e as florestas mostram também a **importância de cada coluna**, quanto o modelo a usou para decidir. É a forma mais direta de ver por dentro como decide um modelo (ver a [atividade 4](activities/04-movement-sensors.md)).

  ![Árvore de decisão na ficha](../img/guia/pt/41-ficha-arbol.webp)

#### Como decide o modelo

A ficha desenha o modelo por dentro. Nos de números aparece sozinho; nos outros, carrega em **Desenhar o modelo**.

| Desenho | Modelos | O que observar |
| --- | --- | --- |
| **Árvore** | Árvore de decisão | Que pergunta faz primeiro e onde se misturam as classes |
| **Floresta** | Floresta aleatória | Em que árvores não há acordo. Carrega numa para a ver em grande |
| **Rede neuronal** | Rede pequena | Que medidas pesam mais. A linha tracejada subtrai |
| **Mapa de zonas** | Todos os de números | Que linhas estão perto de uma fronteira |
| **Palavras** | Bayes e regressão | Se há palavras que não deviam importar |
| **Som médio** | Todos os de som | Se as classes se distinguem a olho |
| **Como é feito** | Todos | O que entra, em que se transforma, como decide e o que responde. Se houver uma rede, as suas camadas |

- **Como é feito** mostra os números do modelo (pesos, camadas, exemplos guardados). Os desenhos dos seus cartões são inventados. Se não for possível ler o modelo, por exemplo porque se retirou o seu algoritmo, aparece o modelo teórico, sem números.
- **Segue o caminho de uma linha** assinala por onde passa e explica cada passo.
- **Mais detalhe** acrescenta percentagens, pesos e a conta de um neurónio, para o ensino secundário.
- **Transferir o desenho** dá um ficheiro SVG para um relatório ou uma apresentação. Não perde qualidade ao ampliar.
- Os pontos são linhas do projeto que já lá estavam ao treinar. Se as apagares depois, deixam de aparecer.

![Rede neuronal com a conta de um neurónio](../img/guia/pt/43-red-neuronal.webp)

![Mapa de zonas de uma árvore](../img/guia/pt/44-mapa-zonas.webp)

![Como é feito um modelo de imagens](../img/guia/pt/48-como-esta-hecho.webp)

Os outros desenhos estão no [guia visual](visual-guide.md#como-decide-o-modelo).

Em **Testes**, o botão **Porquê?** de cada resultado segue o caminho dessa linha. Com texto, som ou fotografias, mostra que palavra, momento ou parte decide. Serve para descobrir batotas, como um modelo que olha para o fundo da fotografia. Nada disto se guarda no servidor.

![Porquê?, com uma fotografia](../img/guia/pt/56-porque-imagen.webp)

### Passo 3: Testes

Aqui comprova-se o modelo com exemplos novos: ficheiros, a câmara (fotografia a fotografia ou ao vivo), o microfone (um segundo ou em contínuo) ou frases escritas, que também se podem testar enquanto se escreve. O que se testa não se guarda no projeto.

![Testes com uma imagem](../img/guia/pt/51-pruebas-imagen.webp)

![Testes com texto](../img/guia/pt/50-pruebas-texto.webp)

Nos projetos de números escrevem-se linhas novas (com várias, testa-se cada uma) ou envia-se um `.csv`. Se o `.csv` tiver uma coluna «clase», como o que guarda uma micro:bit, contam-se os acertos de cada classe e mostram-se as linhas em que falha.

![Testes com linhas de números](../img/guia/pt/57-pruebas-csv.webp)

Com **Comparar com outro modelo** testam-se dois modelos com as mesmas entradas, por exemplo dois algoritmos, ou o mesmo antes e depois de acrescentar exemplos.

![Comparar dois modelos](../img/guia/pt/54-comparar-modelos.webp)

Repara na percentagem, não só na classe vencedora. Se o modelo acerta mas com pouca segurança (por exemplo, 44 %), pergunta à turma porquê: há entre os exemplos fotografias parecidas com esta, com a mesma luz e o mesmo enquadramento?

### Passo 4: Transferências

O modelo funciona fora da plataforma e sem ligação.

![Transferências](../img/guia/pt/60-descargas.webp)

| Destino | Para quê |
| --- | --- |
| TurboWarp | Extensão com blocos («classe reconhecida», «confiança»...) e um projeto de exemplo |
| App Inventor | Extensão `.aix` e uma app de exemplo `.aia` para o telemóvel |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Projeto de Arduino para carregar na placa (só os modelos que cabem; por exemplo, MobileNet 96 para imagens) |
| MicroPython | Módulo de Python para ESP32 ou Raspberry Pi Pico com MicroPython, que se carrega com o Thonny (números, e texto com *contagem de palavras* ou *palavras importantes*) |
| micro:bit V2, CyberPi e kits escolares | Experimentais. Programa para a placa com o modelo dentro. Aparecem se a administração tiver instalado o seu módulo: ver [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [kit de Arduino](arduino-kit.md) e [kit de micro:bit](microbit-kit.md) |
| Biblioteca Python 3 | Para um programa no computador ou numa Raspberry Pi |
| Página web (HTML) | Uma página que se abre com duplo clique e testa o modelo com a câmara, o microfone ou o teclado |

Cada destino tem um botão **Instruções** com os passos para o usar. As transferências trazem um `LEEME.md` com um resumo técnico do modelo.

![Instruções do TurboWarp](../img/guia/pt/61-descargas-instrucciones.webp)

## 4. Acompanhar o trabalho da turma

**Painel** (em cima) resume os teus grupos. Atualiza-se sozinho:

- a fila de treinos dos teus projetos, com pausar, retomar e cancelar;
- os projetos com alunos ligados agora e a atividade recente;
- os projetos sem atividade há 14 dias e os que mais ocupam.

![Painel de acompanhamento](../img/guia/pt/78-panel-docente.webp)

Em **Os meus grupos** podes abrir qualquer projeto para ajudar ou rever. Vês os modelos com as suas fichas e quem os treinou (*docente* ou *alunos*).

![Um projeto aberto pelo docente](../img/guia/pt/79-proyecto-docente.webp)

### Se és diretor ou diretora da escola

Quando o servidor serve várias escolas, cada uma tem uma conta de direção. Com ela vês ainda **A minha escola** no menu:

- **Contas e projetos**: crias as contas dos docentes da escola, repões a sua palavra-passe ou desativas a conta, e vês todos os projetos da escola.
- **Módulos e exportadores**: podes desativar na tua escola algoritmos ou transferências que não queiram usar (por exemplo, os experimentais). Instalá-los ou retirá-los cabe a quem administra o servidor.
- **Caducidade e quotas**: quantos dias sem uso esperam os projetos antes de serem arquivados e apagados, e quanto espaço usa a escola.
- **Cópias da escola**: uma cópia com os dados da escola para transferir e guardar.
- **Auditoria**: quem fez o quê e quando na tua escola.

O **Painel** e **Os meus grupos** mostram-te toda a escola. Ninguém de outra escola vê nada da tua, nem tu da deles. Os alunos entram como sempre; duas escolas podem ter projetos com o mesmo nome.

![A minha escola, vista da direção](../img/guia/pt/81-centro-cuentas.webp)

## 5. Conselhos para a sala de aula

- **Começa por textos.** Treina-se em segundos e percebe-se logo o que é um exemplo. Depois, imagens; os sons são o mais difícil.
- **Poucas classes e bem diferentes** no início: 2 ou 3. Depois, acrescentar uma classe parecida com outra é uma boa experiência.
- **Variedade antes de quantidade.** Vinte fotografias com fundos, luzes e ângulos diferentes valem mais do que cem iguais. O mesmo com vozes e frases.
- **Uma classe «nada» ou «fundo».** Para a câmara (a mesa vazia) e o microfone (silêncio e ruído da sala), para o modelo saber quando não há nada para reconhecer.
- **Testar com o que não viu.** Em *Testes*, usa sempre exemplos novos ou de outra pessoa. A ficha já mede com exemplos reservados, mas ver a falha em direto ensina mais.
- **Falem dos enviesamentos.** Se todas as fotografias de «gato» são de um gato preto, o que acontece com um gato branco? Se só uma pessoa grava as ordens de voz, funciona com outra?
- **A fila é partilhada.** Com 30 projetos a treinar ao mesmo tempo, cada um espera a sua vez. A estimativa de tempo já o tem em conta. Para muitas imagens, «k vizinhos» é quase instantâneo se antes se treinou com MobileNet.
- **Privacidade.** Evita fotografias de caras dos alunos se não forem necessárias. Arquiva ou apaga os projetos no fim do ano letivo; a plataforma pode fazê-lo sozinha se quem a administra ativar a caducidade.

## 6. Perguntas frequentes

**Os alunos não se lembram da palavra-passe do projeto.** Muda-a com o ícone da chave e dá-lhes a nova.

**A câmara ou o microfone não funcionam.** O endereço deve começar por `https://`. O navegador pede autorização da primeira vez: se foi recusada, muda-se no cadeado da barra de endereços.

**Um treino está há muito «em fila».** Vê a fila no **Painel**: há outros projetos à frente. Se nada avançar, avisa quem administra o servidor.

**«Para treinar são precisas pelo menos duas classes com 2 exemplos».** Uma classe vazia ou com um só exemplo não conta.

**O modelo acerta muito na ficha mas falha em Testes.** Costuma ser falta de variedade: os exemplos de teste são diferentes dos de treino (outra luz, outro fundo, outra voz). Acrescenta exemplos assim e volta a treinar.

**Não aparece a transferência para a placa.** Esse algoritmo não cabe nela, ou o módulo dessa placa não está instalado. Para as placas ESP32, treina imagens com *MobileNet 96 px* ou com a *rede convolucional pequena*, e sons com o *reconhecedor de sons (espectrograma)* ou a *impressão digital do som*. O Arduino UNO R4 admite os modelos de números e os de texto com *contagem de palavras* ou *palavras importantes*. As placas da sala de aula (micro:bit V2 e os kits) têm o seu próprio algoritmo.

**«Não há espaço no projeto».** Esvazia o lixo do projeto ou apaga modelos que não uses. Também podes aumentar a quota com o ícone do disco.

**Pode-se usar em casa?** Só se o servidor estiver aberto à internet. Quem decide é a escola (ver [a instalação](installation.md#abrir-a-plataforma-fora-da-escola-nat-e-https)).
