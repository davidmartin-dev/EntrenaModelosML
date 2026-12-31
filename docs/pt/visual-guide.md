# Guia visual

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../guia-visual.md).

Todos os ecrãs do EntrenaModelosML, pela ordem em que se usam e agrupados por quem os pode ver. Cada captura tem um comentário breve; o pormenor está no [manual do docente](teacher-manual.md), no [guia dos alunos](student-guide.md) e no [painel de administração](administration.md).

## Quem vê cada parte

| Parte | Alunos | Docente | Direção | Administração |
| --- | :-: | :-: | :-: | :-: |
| [1. Ecrãs sem entrar](#1-ecrãs-sem-entrar) | ✓ | ✓ | ✓ | ✓ |
| [2. O projeto: dados, modelo, testes e transferências](#2-o-projeto) | ✓ (o seu) | ✓ (os dos seus grupos) | ✓ (os da sua escola) | ✓ (todos) |
| [3. Docente: painel, grupos e projetos](#3-docente) | | ✓ | ✓ | ✓ |
| [4. Direção: A minha escola](#4-direção) | | | ✓ | ✓ (a partir de *Escolas*) |
| [5. Administração](#5-administração) | | | | ✓ |

Os alunos entram com o nome e a palavra-passe do seu projeto, sem conta nem email. Os restantes entram com utilizador e palavra-passe em **Acesso para docentes**.

As escolas, as pessoas e os projetos das capturas são inventados. Os nomes das classes («margarita», «andando»...) são escritos em cada projeto, por isso não mudam com o idioma.

## 1. Ecrãs sem entrar

### Página inicial

À esquerda entra-se num projeto que já existe. À direita cria-se um novo com o código dado pelo docente; quem administra pode retirar esse formulário. A ligação **Acesso para docentes** está por baixo.

![Página inicial](../img/guia/pt/01-portada.webp)

### Criar um projeto com o código do grupo

O código liga o projeto ao grupo do docente. É preciso escolher o que se vai reconhecer (textos, imagens, sons ou números), e isso já não se pode mudar. Convém apontar o nome e a palavra-passe: sem eles não se consegue voltar a entrar.

![Criar um projeto novo](../img/guia/pt/05-crear-proyecto.webp)

### Rodapé: idioma, tema e cores

Está em todos os ecrãs. O que se escolhe aqui guarda-se só nesse navegador e prevalece sobre o perfil do docente.

![Rodapé](../img/guia/pt/02-pie.webp)

Fica assim o estilo **A cores**, em que cada passo tem a sua cor, com o tema claro e com o escuro:

![Estilo a cores com o tema claro](../img/guia/pt/06-estilo-color.webp)

![Estilo a cores com o tema escuro](../img/guia/pt/07-estilo-oscuro.webp)

### Acerca de e Termos de utilização

![Acerca do EntrenaModelosML](../img/guia/pt/03-acerca.webp)

Os termos dizem o que se guarda, onde e durante quanto tempo. É uma boa leitura para fazer na aula antes de começar.

![Termos de utilização e privacidade](../img/guia/pt/04-terminos.webp)

## 2. O projeto

O que se segue é o que os alunos veem no seu projeto. O docente, a direção e a administração veem o mesmo quando o abrem. Em cima estão sempre os quatro passos e pode-se andar entre eles.

### Instruções do docente

Aparecem sozinhas da primeira vez que se entra. Depois abrem-se com o botão **Instruções**.

![Instruções do projeto](../img/guia/pt/10-instrucciones.webp)

### Passo 1. Dados

#### Imagens

As classes estão à esquerda, com o número de exemplos. À direita, os exemplos da classe escolhida. Em cima, o espaço usado e os botões para importar um .zip, exportar o projeto e abrir o lixo. A faixa amarela dá conselhos conforme os dados que houver.

![Classes e exemplos de imagens](../img/guia/pt/11-datos-imagen.webp)

Ao marcar exemplos ativam-se os botões para os mover para outra classe ou enviar para o lixo. Também se podem arrastar para outra classe.

![Exemplos marcados para mover ou deitar fora](../img/guia/pt/12-seleccionar-mover.webp)

**Câmara** abre esta janela. **Tirar fotografia** tira uma; com **Rajada** tiram-se quatro por segundo enquanto se mantém carregado.

![Tirar fotografias com a câmara](../img/guia/pt/13-camara.webp)

#### Sons

Cada exemplo dura um segundo e ouve-se com o seu botão ▶. Uma gravação longa é cortada em pedaços de um segundo ou, se se marcar a caixa, num por palavra.

![Classes e exemplos de sons](../img/guia/pt/14-datos-sonido.webp)

![Gravar com o microfone](../img/guia/pt/15-microfono.webp)

#### Textos

Escreve-se ou cola-se uma frase por linha, ou envia-se um ficheiro .txt ou .csv. As frases repetidas são descartadas.

![Classes e exemplos de textos](../img/guia/pt/16-datos-texto.webp)

#### Números (sensores)

Cada exemplo é uma linha de medidas. A primeira linha fixa quantas colunas há. Os nomes das colunas mudam-se com o lápis.

![Classes e linhas de números](../img/guia/pt/17-datos-numeros.webp)

![Nomes das colunas](../img/guia/pt/18-columnas.webp)

### Recolher dados com placas

Os projetos de números têm mais quatro botões, um por cada placa: **micro:bit V2**, **CyberPi**, **kit de Arduino** e **kit de micro:bit**. Todos são experimentais. O caminho é sempre o mesmo:

1. Criam-se as classes no projeto.
2. Escolhem-se os sensores e transfere-se o programa para a placa.
3. A placa mede uma linha por segundo e dá-lhe a classe que se escolher.
4. Guarda-se um ficheiro CSV e envia-se com **Importar**. Cada linha vai sozinha para a sua classe.

![Botões das placas num projeto de números](../img/guia/pt/20-botones-placas.webp)

**micro:bit V2.** Com uma só placa, as linhas guardam-se na sua memória. Por baixo dos sensores vê-se que colunas terá cada linha. Mais em [micro:bit V2](microbit.md).

![Registar com uma micro:bit](../img/guia/pt/21-microbit-una-placa.webp)

Com duas placas, uma mede e envia por rádio e a outra, ligada ao computador, guarda. Assim também se podem usar os botões A e B como dados. O grupo de rádio deve ser diferente em cada par da turma.

![Registar com duas micro:bit por rádio](../img/guia/pt/22-microbit-dos-placas.webp)

**CyberPi.** Serve com qualquer combinação de sensores da placa, módulos mBuild, câmara e mBot2. Se houver vários módulos iguais, indica-se quantos. Mais em [CyberPi](cyberpi.md).

![Registar com CyberPi](../img/guia/pt/23-cyberpi.webp)

**Kit de Arduino UNO R4 WiFi.** Ao lado de cada sensor lê-se em que porta se liga. A transferência traz o programa, o leitor e uma página com as ligações. Mais em [kit de Arduino](arduino-kit.md).

![Registar com o kit de Arduino](../img/guia/pt/24-kit-arduino.webp)

**Kit de micro:bit.** Mistura os módulos do kit com os sensores da própria placa e distribui os pinos. Mais em [kit de micro:bit](microbit-kit.md).

![Registar com o kit de micro:bit](../img/guia/pt/26-kit-microbit.webp)

A página **conexiones.html**, que vem na transferência dos kits, diz onde se liga cada módulo e que passos seguir:

![Ligações do kit](../img/guia/pt/27-conexiones.webp)

E **lector.html** recebe as linhas pelo cabo USB, desenha as medidas em direto e guarda o CSV. Abre-se com o Chrome ou o Edge. Nesta captura, a placa é simulada.

![Leitor de dados da placa](../img/guia/pt/25-lector-placa.webp)

### Lixo

O que se deita fora deixa de ser usado para treinar, mas não se apaga: pode-se restaurar para a sua classe. **Apagar definitivamente** e esvaziar o lixo não têm volta atrás. O lixo também ocupa espaço do projeto.

![Lixo do projeto](../img/guia/pt/19-papelera.webp)

### Passo 2. Gerar modelo

À esquerda, os dados que se vão usar. No centro, os algoritmos para esse tipo de dados, com o seu nível: *Para começar* ou *Avançado*. Por baixo do formulário lê-se quanto vai demorar e quando começa. No fim da página estão os modelos já treinados.

![Gerar modelo](../img/guia/pt/30-generar-modelo.webp)

**Como aprende?** abre-se no algoritmo escolhido e explica-o em duas frases:

![Como aprende?, aberto](../img/guia/pt/31-como-aprende.webp)

**Saber mais...** abre a explicação completa, com conselhos sobre quando usá-lo:

![Janela «Saber mais...»](../img/guia/pt/32-saber-mas.webp)

**Mostrar opções avançadas** acrescenta os parâmetros do algoritmo. Cada um tem a sua explicação. Com **Valores predefinidos** volta-se ao recomendado.

![Opções avançadas de uma rede convolucional](../img/guia/pt/33-opciones-avanzadas.webp)

#### Enquanto treina

Pode-se fechar a página: o treino continua no servidor. Os dois botões são pausar e cancelar.

![A treinar](../img/guia/pt/34-entrenando.webp)

![Treino em pausa](../img/guia/pt/35-en-pausa.webp)

#### Modelos do projeto

Cada treino cria um modelo novo e não apaga os anteriores. Os ícones de cada linha são: ver a ficha, testar, transferir, mudar o nome e apagar.

![Modelos do projeto](../img/guia/pt/36-modelos.webp)

**Treinos recentes** guarda também os que foram cancelados ou falharam.

![Treinos recentes](../img/guia/pt/37-historial.webp)

### A ficha do modelo

Os acertos são medidos com exemplos que o modelo não viu ao aprender. Na matriz de confusão, cada linha é a classe real e cada coluna, o que respondeu: fora da diagonal estão os erros. No fim há uma caixa para escrever notas.

![Ficha de um modelo de imagens](../img/guia/pt/40-ficha-modelo.webp)

#### Como decide o modelo

Os desenhos mudam conforme o algoritmo. Nos modelos de números aparecem sozinhos; nos outros é preciso carregar em **Desenhar o modelo**. Todos se transferem em SVG para usar num trabalho.

**Árvore.** Cada caixa é uma pergunta sobre uma medida. Ao escolher uma linha marca-se o seu caminho e explica-se cada passo.

![Árvore de decisão com o caminho de uma linha](../img/guia/pt/41-ficha-arbol.webp)

**Importância de cada coluna.** Quanto usou o modelo cada medida. Uma coluna com 0 % não lhe serviu.

![Importância de cada coluna](../img/guia/pt/49-importancia-columnas.webp)

**Floresta.** Muitas árvores pequenas que votam. Ao carregar numa, vê-se em grande.

![Floresta aleatória](../img/guia/pt/42-ficha-bosque.webp)

**Rede neuronal.** As linhas grossas pesam mais e as tracejadas subtraem. Com **Mais detalhe** vê-se a conta completa de um neurónio, pensada para o ensino secundário.

![Rede neuronal com a conta de um neurónio](../img/guia/pt/43-red-neuronal.webp)

**Mapa de zonas.** A cor diz o que o modelo responderia em cada ponto. Perto de uma fronteira, uma pequena mudança muda a resposta. Escolhem-se as duas medidas que se querem cruzar.

![Mapa de zonas de uma árvore](../img/guia/pt/44-mapa-zonas.webp)

No modelo de vizinhos, o mapa mostra também as linhas mais parecidas com a que se testa:

![Mapa de zonas dos vizinhos mais próximos](../img/guia/pt/45-vecinos.webp)

**Palavras.** As que mais empurram para cada classe. Se aparecer alguma que não devia importar, faltam exemplos variados.

![Palavras mais importantes de cada classe](../img/guia/pt/46-palabras.webp)

**Som médio.** A média das gravações de cada classe. Quanto mais diferentes forem os desenhos, mais fácil é para o modelo.

![Som médio de cada classe](../img/guia/pt/47-sonido-medio.webp)

**Como é feito.** Está em todos os modelos: o que entra, em que números se transforma, como decide e o que responde. Se houver uma rede, mostra as suas camadas.

![Como é feito um modelo de imagens](../img/guia/pt/48-como-esta-hecho.webp)

### Passo 3. Testes

Testa-se com exemplos novos, que não se guardam no projeto.

![Testes com frases](../img/guia/pt/50-pruebas-texto.webp)

![Testes com uma fotografia](../img/guia/pt/51-pruebas-imagen.webp)

Com a câmara pode-se testar fotografia a fotografia ou **ao vivo**:

![Testes com a câmara ao vivo](../img/guia/pt/52-camara-en-vivo.webp)

![Testes com sons](../img/guia/pt/53-pruebas-sonido.webp)

Nos projetos de números, um CSV com a coluna «clase» dá os acertos de cada classe e, por baixo, as linhas em que falha:

![Testes com um ficheiro CSV](../img/guia/pt/57-pruebas-csv.webp)

#### Comparar dois modelos

Os dois recebem o mesmo. Neste exemplo não estão de acordo: um vê um girassol e o outro, uma margarida. É um bom momento para perguntar porquê.

![Comparar dois modelos](../img/guia/pt/54-comparar-modelos.webp)

#### Porquê?

O botão **Porquê?** de cada resultado mostra o que pesou na resposta: as palavras de uma frase, as partes de uma fotografia, os momentos de um som ou o caminho de uma linha.

![Porquê?, com uma frase](../img/guia/pt/55-porque-texto.webp)

![Porquê?, com uma fotografia](../img/guia/pt/56-porque-imagen.webp)

### Passo 4. Transferências

Escolhe-se o modelo e aparece um cartão por cada sítio para onde se pode levar. Só aparecem os que admitem esse algoritmo.

![Transferências de um modelo de textos](../img/guia/pt/60-descargas.webp)

**Instruções** explica como usar cada transferência:

![Instruções para TurboWarp](../img/guia/pt/61-descargas-instrucciones.webp)

As transferências para as placas da sala de aula aparecem quando o modelo é treinado com o algoritmo dessa placa:

![Transferências de um modelo para o kit de Arduino](../img/guia/pt/62-descargas-placas.webp)

Com o modelo na placa, a sua página diz que classe reconhece em cada momento. Nesta captura, a placa é simulada.

![Página que mostra o que a placa reconhece](../img/guia/pt/65-placa-reconoce.webp)

![Transferência para micro:bit V2](../img/guia/pt/64-descarga-microbit.webp)

A **página web** é um único ficheiro que se abre com duplo clique e funciona sem internet:

![Página web transferida](../img/guia/pt/63-pagina-html.webp)

## 3. Docente

### Entrar

As contas são criadas pela administração ou pela direção. Se houver uma versão nova da plataforma, avisa-se nesta página.

![Acesso para docentes](../img/guia/pt/70-acceso-docentes.webp)

### Painel de acompanhamento

É o painel principal. Em cima, a fila de treinos, com botões para pausar e cancelar. Por baixo, quantos projetos estão abertos, a atividade recente, os que estão há duas semanas sem uso e os que mais ocupam. Atualiza-se sozinho.

![Painel de acompanhamento do docente](../img/guia/pt/78-panel-docente.webp)

### Os meus grupos

Ao escolher um grupo veem-se os seus projetos. Ao lado do **código** há dois botões: trocá-lo por outro e fechar o grupo a projetos novos. O projeto riscado está arquivado.

![Os meus grupos](../img/guia/pt/71-mis-grupos.webp)

![Projeto novo com instruções](../img/guia/pt/72-nuevo-proyecto.webp)

Um .zip com uma pasta por classe, ou um exportado de outro projeto, transforma-se num projeto novo:

![Importar um projeto a partir de um .zip](../img/guia/pt/73-importar-proyecto.webp)

Os ícones de cada linha abrem janelas como estas:

![Ver e editar as instruções](../img/guia/pt/74-editar-instrucciones.webp)

![Mover um projeto para outro grupo](../img/guia/pt/75-mover-proyecto.webp)

![Mudar a quota de um projeto](../img/guia/pt/76-cuota-proyecto.webp)

### O meu perfil

O idioma e o estilo que se escolhem aqui usam-se também nos projetos dos seus grupos.

![O meu perfil](../img/guia/pt/77-perfil.webp)

### Um projeto aberto pelo docente

É igual ao dos alunos, com a ligação **Os meus grupos** para voltar.

![Um projeto visto pelo docente](../img/guia/pt/79-proyecto-docente.webp)

## 4. Direção

A conta da direção gere uma escola. Tem tudo o que tem o docente, mas com os grupos e projetos de toda a sua escola, e ainda **A minha escola**.

### Painel da escola

![Painel de acompanhamento da direção](../img/guia/pt/80-direccion-panel.webp)

### A minha escola: contas e projetos

Aqui criam-se as contas dos docentes, muda-se a sua palavra-passe e desativam-se contas.

![Contas e projetos da escola](../img/guia/pt/81-centro-cuentas.webp)

### A minha escola: módulos e exportadores

O que se desativa desaparece dos projetos da escola. Instalar ou retirar módulos cabe à administração.

![Módulos e exportadores da escola](../img/guia/pt/82-centro-modulos.webp)

### A minha escola: caducidade e quotas

![Caducidade e quotas da escola](../img/guia/pt/83-centro-caducidad.webp)

### A minha escola: cópias

![Cópias da escola](../img/guia/pt/84-centro-copias.webp)

### A minha escola: auditoria

Quem fez o quê e quando, só da sua escola.

![Auditoria da escola](../img/guia/pt/85-centro-auditoria.webp)

## 5. Administração

### Primeiro arranque

Só se vê uma vez, ao abrir a plataforma acabada de instalar.

![Criar a conta de administração](../img/guia/pt/90-instalacion.webp)

### Painel de toda a instalação

Acrescenta os acessos falhados e o disco do servidor. Com mais de uma escola, o seletor de cima mostra todas ou uma.

![Painel de acompanhamento da administração](../img/guia/pt/91-admin-panel.webp)

### Contas e projetos

![Contas e projetos de toda a instalação](../img/guia/pt/92-admin-cuentas.webp)

### Escolas

Daqui entra-se na vista de cada escola, a mesma que vê a sua direção. Com uma só escola, a plataforma não mostra nenhum seletor.

![Escolas](../img/guia/pt/93-admin-centros.webp)

![Quotas de uma escola](../img/guia/pt/94-admin-cuotas.webp)

### Módulos

Os algoritmos e os exportadores instalam-se enviando um .zip. Um algoritmo é testado antes de ficar ativo.

![Instalar módulos e lista de algoritmos](../img/guia/pt/95-admin-modulos.webp)

Se a um lhe faltarem pacotes de Python, di-lo a laranja e oferece um botão para os instalar:

![Exportadores](../img/guia/pt/96-admin-exportadores.webp)

### Servidor

Uso do processador, da memória e do disco, trabalhadores em marcha e perfil de recursos. O número de trabalhadores aplica-se ao reiniciar o serviço.

![Estado do servidor e perfil de recursos](../img/guia/pt/97-admin-servidor.webp)

### Caducidade

Vem desativada. **Ver que projetos são afetados** mostra a lista antes de guardar.

![Caducidade dos projetos](../img/guia/pt/98-admin-caducidad.webp)

### Cópias de segurança

Restauram-se na consola do servidor, com o comando que aparece no fim.

![Cópias de segurança](../img/guia/pt/99-admin-copias.webp)

### Base de dados

![Migrar para MySQL ou MariaDB](../img/guia/pt/100-admin-bd.webp)

### Auditoria

Com filtros por perfil, utilizador, escola, grupo, módulo, atividade e datas.

![Auditoria de toda a instalação](../img/guia/pt/101-admin-auditoria.webp)

---

Capturas feitas com a versão 2.1.2 e dados de exemplo. As fotografias de flores são de «flower_photos» (TensorFlow), com licença [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); as dos testes são de [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) e [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). Os autores das restantes estão no ficheiro `CREDITOS.txt` do conjunto de exemplo. Os sons são de «Speech Commands» (Google, CC BY 4.0).
