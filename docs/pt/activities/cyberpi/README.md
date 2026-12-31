# Atividades com CyberPi (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/cyberpi/README.md).

Quatro atividades para o CyberPi da Makeblock. A placa recolhe os dados, a plataforma treina o modelo e a placa usa-o sozinha, sem computador nem internet. Cada ficha traz o programa com blocos e em Python: escolhe um.

| Atividade | Material | Classes | Nível | Sessões |
| --- | --- | --- | --- | --- |
| [1. Temporizador de exercício](1-exercise-timer.md) | Só a placa | Exercício, Descanso | 7.º-8.º ano | 2 |
| [2. A caixa vigiada](2-guarded-box.md) | Distância e luz | Fechada, Aberta, Mão dentro | 7.º-9.º ano | 2 |
| [3. Rego a planta?](3-watering.md) | Humidade do solo e luz | Regar, Esperar, Não regar | 8.º-10.º ano | 2-3 |
| [4. Ordens com um objeto de cor](4-colour-commands.md) | Smart Camera | Esquerda, Direita, Perto, Nada | 9.º ano ao secundário | 3 |

Começa pela 1, que não precisa de nenhum módulo. A 4 está **por testar com uma Smart Camera real**: testa-a tu antes de a levares para a aula.

**Tens outros sensores?** Troca os da ficha. O programa de registo e o modelo adaptam-se sozinhos aos que escolheres. Usa um que mude claramente entre uma classe e outra.

**É preciso:** por grupo, um CyberPi com cabo USB, os módulos da ficha e um computador com Chrome ou Edge e internet para abrir o mBlock. Para usar a placa sem cabo, uma bateria. A administração deve ter instalado o módulo «CyberPi (mBlock)» (ver o [guia do CyberPi](../../cyberpi.md)).

**Para programar com blocos**, os professores instalam antes a extensão com uma conta Makeblock (ver [Com blocos](../../cyberpi.md#com-blocos)). Enquanto não estiver publicada, só funciona com a conta que a instalou. Com Python não é preciso nenhuma conta para abrir o projeto.

## Passos comuns

1. **Criar o projeto** do tipo **Números (sensores)** e as classes, com os nomes exatos da ficha. O programa usa-os.
2. **Transferir o registo** com **Registar com CyberPi**: marca só os sensores da ficha. Transfere também `lector.html`.
3. **Carregar o registo** em ide.mblock.cc, no modo **Carregar**. Desliga a placa no mBlock, sem tirar o cabo, e liga-a em `lector.html`.
4. **Verificar os sensores** no ecrã. Um sensor por ligar marca 0: toca-lhe ou tapa-o e vê se muda.
5. **Gravar.** Escolhe a classe com o joystick e carrega em **B**: grava 10 linhas, uma por segundo. Faz pelo menos **3 séries por classe**, e muda alguma coisa em cada uma. As linhas repetidas descartam-se ao importar.
6. **Importar.** Guarda o CSV no leitor e importa-o no projeto.
7. **Gravar as linhas de teste.** Desliga o cabo e volta a ligá-lo para a placa começar do zero, recarrega a página do leitor, liga e grava **mais 1 série por classe**, melhor com outra pessoa. Guarda este segundo CSV, mas **não o importes**.
8. **Treinar** com **Árvore de decisão** e com **Floresta aleatória**.
9. **Medir os acertos.** Em **3. Testes**, escolhe um modelo, marca **Comparar com outro modelo** e envia o segundo CSV. Aparece uma tabela com os acertos de cada classe.
10. **Levá-lo para a placa.** Em **4. Transferências**, procura **CyberPi (mBlock)** e escolhe **Python** ou **Blocos**.
    - **Python:** abre o `.mblock` e troca `al_empezar` e `en_cada_medida` pelas da ficha. Não mexas no resto.
    - **Blocos:** abre o mBlock com a extensão, monta o programa da ficha e cola o texto de `modelo.txt` em **usar o modelo**.

Se a placa mostra bem a classe mas o teu programa não faz nada, vê como escreveste o nome. Em Python vai sem acentos, como aparece no ecrã.

**Se o modelo falhar,** vê que classes confunde e grava mais linhas dessas. Depois, treina e leva o modelo outra vez para a placa.

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Dados | 25 linhas diferentes ou mais por classe, com situações variadas | Poucas linhas ou quase iguais |
| Teste | Mede com linhas que o modelo não viu e explica as falhas | Só olha para a percentagem da ficha |
| Programa | Funciona na placa e tem uma mudança própria | Usa o programa sem mudanças |
| Reflexão | Explica o que o modelo não consegue reconhecer e porquê | Diz que falha, sem explicar porquê |
