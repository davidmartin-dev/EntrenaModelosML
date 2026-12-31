# Atividades com micro:bit V2 (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/microbit/README.md).

Cinco atividades adaptadas dos [projetos com CreateAI](https://microbit.org/projects/make-it-code-it/) da Fundação Micro:bit. A placa recolhe os dados, a plataforma treina o modelo e a placa usa-o sozinha, sem computador nem internet.

| Atividade | Sensores | Classes | Nível | Sessões |
| --- | --- | --- | --- | --- |
| [1. Temporizador de exercício](1-exercise-timer.md) | Acelerómetro | Exercício, Sem exercício | 7.º-8.º ano | 2 |
| [2. Temporizador de atividades](2-activity-timer.md) | Acelerómetro | Andar, Saltar, Parado | 7.º-9.º ano | 2 |
| [3. Amigo contador de histórias](3-storytelling-friend.md) | Acelerómetro | Saltar, Rebolar, Dormir | 7.º-8.º ano | 2-3 |
| [4. Interruptor de luz](4-light-switch.md) | Acelerómetro e microfone | Palma, Aceno, Parado | 8.º-10.º ano | 2-3 |
| [5. Registo desportivo](5-sports-logger.md) | Acelerómetro | Parado, Andar, Correr | 9.º ano ao secundário | 3 |

Começa pela 1: tem só duas classes e verifica-se com um cronómetro. A 4 é a mais difícil, porque os gestos são curtos.

**É preciso:** por grupo, uma micro:bit V2 com cabo USB, porta-pilhas e uma correia ou um elástico, e um computador com internet para abrir o MakeCode. O administrador deve ter instalado os módulos «Árvore para micro:bit V2» e «micro:bit V2 (MakeCode)» (ver o [guia do micro:bit](../../microbit.md)).

## Passos comuns

1. **Criar o projeto** do tipo **Números (sensores)** e as classes, com os nomes exatos da ficha. O programa usa-os.
2. **Transferir o programa de registo** com **Registar com micro:bit**: uma placa e só os sensores da ficha. Importá-lo no MakeCode e carregá-lo na placa.
3. **Gravar.** Coloca a placa, escolhe a classe com **B** e carrega em **A**: grava 10 linhas, uma por segundo. Faz pelo menos **3 séries por classe**. Começa o movimento antes de carregar em A, ou pede a outra pessoa que carregue.
4. **Passar as linhas.** Liga a placa, transfere o CSV de **MY_DATA.HTM** e importa-o no projeto. Guarda o ficheiro.
5. **Gravar as linhas de teste.** Apaga o que está guardado (**A+B** duas vezes) e grava **mais 1 série por classe**, melhor com outra pessoa. Transfere este segundo CSV, mas **não o importes**.
6. **Treinar** com **Árvore para micro:bit V2**, uma vez com uma árvore e outra com a floresta pequena. Lê as **Verificações** da ficha.
7. **Medir os acertos.** Em **3. Testes**, escolhe o modelo, marca **Comparar com outro modelo** e envia o segundo CSV com **Testar um ficheiro .csv**. Aparece uma tabela com os acertos de cada classe e, por baixo, as linhas que falha.
8. **Levá-lo para a placa.** Em **4. Transferências**, transfere **micro:bit V2 (MakeCode)** e importa-o no MakeCode.
9. **Pôr o programa.** No MakeCode, carrega em **JavaScript**, apaga tudo o que está em `main.ts`, cola o programa da ficha e volta a **Blocos**. Carrega em **Transferir** para o carregar na placa.

Se o MakeCode marcar a vermelho um nome como `ClaseML.Saltar`, a classe do projeto chama-se de outra forma. Escreve `ClaseML.` e escolhe o nome certo da lista. Os acentos e os espaços desaparecem: «Sem exercício» é `ClaseML.SemExercicio`.

**Se o modelo falhar,** vê que classes confunde, apaga as linhas mal gravadas e grava mais dessas classes. Depois, treina, transfere e cola o programa outra vez.

## Comparar com o CreateAI

O [micro:bit CreateAI](https://createai.microbit.org) faz o mesmo com uma rede neuronal e só com o acelerómetro. Comparar as duas ferramentas é uma boa atividade para terminar, e ajuda a melhorar esta plataforma.

O CreateAI precisa do Chrome ou do Edge, e de [uma placa com Bluetooth ou duas placas sem ele](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Usa as mesmas classes, a mesma pessoa, a mesma posição da placa e o mesmo número de segundos gravados nas duas.
2. Treina nas duas e carrega cada modelo na placa, um a seguir ao outro.
3. Escreve uma lista desordenada com 10 repetições de cada classe. Uma pessoa lê-a, outra faz o movimento durante 3 segundos e outra aponta o que a placa responde.
4. Repete a mesma lista com o outro modelo.

| Classe | Acertos com EntrenaModelosML | «Não sei» | Acertos com CreateAI | Sem resposta |
| --- | --- | --- | --- | --- |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |

Com 10 repetições, uma diferença de um ou dois acertos pode ser acaso.

Para a discussão em grupo: qual responde mais depressa? Qual explica porque decide? Onde ficam os dados em cada uma?

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Dados | 30 linhas ou mais por classe, variadas e com a placa sempre igual | Poucas linhas ou todas iguais |
| Teste | Mede com linhas que o modelo não viu e explica as falhas | Só olha para a percentagem da ficha |
| Programa | Funciona na placa e tem uma mudança própria | Usa o programa sem mudanças |
| Reflexão | Explica o que o modelo não consegue reconhecer e porquê | Diz que falha, sem explicar porquê |
