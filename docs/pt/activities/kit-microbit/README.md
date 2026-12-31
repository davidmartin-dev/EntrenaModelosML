# Atividades com o kit micro:bit V2 (experimental)

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../../actividades/kit-microbit/README.md).

Cinco atividades para o kit escolar. A placa mede com os módulos do kit e com os seus próprios sensores, a plataforma treina o modelo e a placa mexe as saídas do kit sozinha, sem computador nem internet.

| Atividade | Sensores | Classes | Nível | Sessões | Situação do kit |
| --- | --- | --- | --- | --- | --- |
| [1. O vaso que avisa](1-plant-pot.md) | Humidade da terra e luz LDR | Bem, Precisa de água, Sol a mais | 7.º-9.º ano | 2-3 | 6, La maceta inteligente |
| [2. A caixa que sente quem lhe toca](2-box.md) | Acelerómetro, vibração e luz LDR | Em repouso, Mexida, Batida, Aberta | 7.º-9.º ano | 2-3 | 5, Alarma para una caja secreta |
| [3. Estacionar melhor](3-parking.md) | Ultrassons | Parado, Vem devagar, Vem depressa, Afasta-se | 8.º-10.º ano | 2 | 9, Aparcar con el oído |
| [4. Gestos com o joystick](4-joystick.md) | Joystick | Parado, Círculo, Ziguezague, Sacudida | 7.º-10.º ano | 2 | 10, Atrapa la moneda |
| [5. Sons da sala](5-sounds.md) | Microfone da placa, por tons | Palma, Apito, Voz, Silêncio, Ruído de sala | 9.º ano ao secundário | 2-3 | Nova |

Começa pela 4, que só precisa de um módulo e se grava em poucos minutos. Para a 5 basta a placa, embora a fita de leds a torne mais vistosa.

As situações do kit são as da página [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html), em castelhano e pensadas para o 6.º ano. Lá os alunos escrevem as regras; aqui aprende-as um modelo, e por isso estas fichas são do 7.º ano ao secundário. Comparar as duas soluções é a melhor pergunta de cada ficha.

**É preciso:** por grupo, o kit com as pilhas da placa de expansão, um cabo USB de dados e um computador com o Chrome ou o Edge e internet para abrir o MakeCode. A administração deve ter instalado os módulos «Árvore para o kit micro:bit» e «Kit micro:bit V2» (ver o [guia do kit](../../microbit-kit.md)).

## Passos comuns

1. **Criar o projeto** do tipo **Números (sensores)** e as classes, com os nomes exatos da ficha. O programa usa-os.
2. **Transferir o registo** com **Registar com o kit micro:bit**: marca só os sensores da ficha.
3. **Ligar** cada módulo como diz `conexiones.html`, com a placa de expansão desligada e sem o cabo USB. Depois, liga as pilhas, importa o `.mkcd` no MakeCode, transfere-o para a placa e fecha esse separador.
4. **Verificar os sensores** no gráfico de `lector.html`: se usares um, tem de mudar.
5. **Gravar.** Escolhe a classe com **B** e carrega em **A**, ou fá-lo a partir do leitor: grava 10 linhas, uma por segundo. Faz pelo menos **3 séries por classe** e muda alguma coisa em cada uma.
6. **Importar.** Guarda o CSV no leitor e importa-o no projeto. As linhas repetidas descartam-se.
7. **Gravar as linhas de teste.** Carrega em **Apagar a placa** e grava **mais 1 série por classe**, melhor com outra pessoa. Guarda este segundo CSV, mas **não o importes**.
8. **Treinar** com **Árvore para o kit micro:bit**, uma vez com uma árvore e outra com a floresta.
9. **Medir os acertos.** Em **3. Testes**, escolhe um modelo, marca **Comparar com outro modelo** e envia o segundo CSV. Aparece uma tabela com os acertos de cada classe.
10. **Ver como decide** na ficha do modelo: por que medida pergunta primeiro?
11. **Levá-lo para a placa.** Em **4. Transferências**, transfere **Kit escolar micro:bit (V2, MakeCode)** e importa o seu `.mkcd`. A sua folha `conexiones.html` diz onde vai cada saída. Carrega em **A** na placa para as testar.
12. **Pôr o programa.** No MakeCode, carrega em **JavaScript**, apaga tudo o que está em `main.ts`, cola o programa da ficha e volta a **Blocos**. Carrega em **Transferir** para o carregar na placa.

Se o MakeCode marcar a vermelho um nome como `ClaseML.Parado`, a classe do projeto chama-se de outra forma. Escreve `ClaseML.` e escolhe o nome certo da lista. Os acentos e os espaços desaparecem: «Precisa de água» é `ClaseML.PrecisaDeAgua`.

**Se o modelo falhar,** vê que classes confunde e grava mais linhas dessas. Depois, treina, transfere e cola o programa outra vez.

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Dados | 25 linhas diferentes ou mais por classe, com situações variadas | Poucas linhas ou quase iguais |
| Teste | Mede com linhas que o modelo não viu e explica as falhas | Só olha para a percentagem da ficha |
| Programa | Funciona na placa e tem uma mudança própria | Usa o programa sem mudanças |
| Reflexão | Compara o modelo com uma regra «se... então» e diz quando convém cada um | Diz que falha, sem explicar porquê |
