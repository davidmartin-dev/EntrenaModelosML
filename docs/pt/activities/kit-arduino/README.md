# Atividades com o kit Arduino UNO R4 WiFi (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-arduino/README.md).

Quatro atividades para o kit escolar. A placa mede com os módulos do kit, a plataforma treina o modelo e a placa usa-o sozinha, sem computador nem internet.

| Atividade | Sensores | Classes | Nível | Sessões | Situação do kit |
| --- | --- | --- | --- | --- | --- |
| [1. O cubo que se reconhece](1-cube.md) | Acelerómetro | Face 1 a Face 6, Agitar | 7.º-9.º ano | 2-3 | 6, El cubo inteligente |
| [2. Como está a sala?](2-classroom.md) | Luz e som por tons | Vazia, Em silêncio, Em grupos, Recreio | 8.º-10.º ano | 2-3 | 2, Medidor de luz del aula |
| [3. A máquina está bem?](3-machine.md) | Acelerómetro e som por tons | Parada, Normal, Desequilibrada | 10.º ano ao secundário | 3 | Nova |
| [4. Que som é este?](4-sounds.md) | Som por tons | Palma, Apito, Voz, Silêncio, Ruído de sala | 9.º ano ao secundário | 2-3 | Nova |

Começa pela 1: usa um só sensor e verifica-se à vista desarmada.

As situações do kit são as da página [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html), em castelhano. Lá os alunos escrevem as regras; aqui aprende-as um modelo. Comparar as duas soluções é a melhor pergunta de cada ficha.

**É preciso:** por grupo, o kit, um cabo USB de dados e um computador com o IDE do Arduino e o Chrome ou o Edge. Para usar a placa sem cabo, uma bateria USB. A administração deve ter instalado os módulos «Árvore para o kit Arduino» e «Kit Arduino UNO R4 WiFi» (ver o [guia do kit](../../arduino-kit.md)).

## Passos comuns

1. **Criar o projeto** do tipo **Números (sensores)** e as classes, com os nomes e pela ordem da ficha. O programa usa-os.
2. **Transferir o registo** com **Registar com o kit Arduino**: marca só os sensores da ficha, e o potenciómetro, o botão de pressão e o ecrã se os tiveres.
3. **Ligar** cada módulo como diz `conexiones.html`, com a placa sem corrente, e carregar o programa.
4. **Verificar os sensores** no gráfico de `lector.html`: se mexeres ou tapares um, tem de mudar.
5. **Gravar.** Escolhe a classe e grava: são 10 linhas, uma por segundo. Faz pelo menos **3 séries por classe** e muda alguma coisa em cada uma.
6. **Importar.** Guarda o CSV no leitor e importa-o no projeto. As linhas repetidas descartam-se.
7. **Gravar as linhas de teste.** Carrega em **Apagar a placa** e grava **mais 1 série por classe**, melhor com outra pessoa. Guarda este segundo CSV, mas **não o importes**.
8. **Treinar** com **Árvore para o kit Arduino**, uma vez com uma árvore e outra com a floresta.
9. **Medir os acertos.** Em **3. Testes**, escolhe um modelo, marca **Comparar com outro modelo** e envia o segundo CSV. Aparece uma tabela com os acertos de cada classe.
10. **Ver como decide** na ficha do modelo: por que medida pergunta primeiro?
11. **Levá-lo para a placa.** Em **4. Transferências**, transfere **Kit escolar Arduino (UNO R4 WiFi)**. Em «a tua parte» do programa, troca `alEmpezar` e `enCadaMedida` pelas da ficha. Não mexas no resto.

Se o IDE disser que um nome como `CLASE_AGITAR` não existe, a classe do projeto chama-se de outra forma. Os nomes certos estão na linha `enum` do programa, sem acentos nem espaços.

**Se o modelo falhar,** vê que classes confunde e grava mais linhas dessas. Depois, treina e leva o modelo outra vez para a placa.

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Dados | 25 linhas diferentes ou mais por classe, com situações variadas | Poucas linhas ou quase iguais |
| Teste | Mede com linhas que o modelo não viu e explica as falhas | Só olha para a percentagem da ficha |
| Programa | Funciona na placa e tem uma mudança própria | Usa o programa sem mudanças |
| Reflexão | Compara o modelo com uma regra «se... então» e diz quando convém cada um | Diz que falha, sem explicar porquê |
