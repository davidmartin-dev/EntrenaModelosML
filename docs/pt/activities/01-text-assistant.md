# Atividade 1. Um assistente que entende

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../actividades/01-asistente-texto.md).

**Nível:** 7.º e 8.º ano · **Duração:** 2 sessões de 50 minutos · **Organização:** pares · **Tipo de projeto:** textos

Os alunos treinam um modelo que reconhece a intenção de uma frase (cumprimentar, despedir-se, pedir ajuda ou agradecer). Depois programam no TurboWarp uma personagem que responde conforme o que lhe escrevem.

## Objetivos

- Perceber que um modelo aprende com exemplos e que se engana com o que não viu.
- Distinguir treinar, testar e usar um modelo.
- Usar a confiança de um modelo para decidir num programa.

## Preparação

- Um projeto de textos por par. Cria-os tu ou distribui o código do grupo.
- Computadores com navegador e acesso ao [TurboWarp](https://turbowarp.org) (também funciona a versão de computador, sem ligação).
- Opcional: o conjunto `ejemplos/texto_asistente` (30 frases em castelhano por classe), para comparar no fim com um conjunto «de fora».

Instruções para o projeto (copiar e colar):

```markdown
## Desafio: um assistente que entende

Cria quatro classes: **cumprimentar**, **despedir_se**, **pedir_ajuda** e **agradecer**.

1. Escreve pelo menos **15 frases diferentes** em cada classe. Inventa: formais, informais, curtas, longas, com erros...
2. Treina com *Contagem de palavras* e testa com frases novas em **3. Testes**.
3. Aponta três frases em que se engane.
4. Transfere-o para o **TurboWarp** e faz com que a tua personagem responda.
```

## Sessão 1: dados, treino e testes

1. **(10 min) Arranque.** Pergunta à turma como saberia um computador que «ei, tudo bem?» é um cumprimento. Recolhe ideias: uma lista de palavras? E se eu escrever «boas»? Apresenta a ideia de aprender com exemplos.
2. **(20 min) Dados.** Cada par entra no seu projeto, cria as quatro classes e escreve as suas frases. Insiste na variedade.
3. **(10 min) Treinar.** Em **2. Gerar modelo**, com *Contagem de palavras (Naive Bayes)*. Demora uns segundos. Abram a ficha: que percentagem de acertos aparece? Que classes confunde?
4. **(10 min) Testar.** Em **3. Testes**, ativando «testar ao escrever». Cada par procura frases que enganem o modelo e aponta-as.

## Sessão 2: melhorar e usar

1. **(10 min) Melhorar.** Acrescentem exemplos parecidos com as frases que falhavam e voltem a treinar. Comparem o modelo novo com o anterior em **Testes** (*Comparar com outro modelo*).
2. **(25 min) TurboWarp.** Em **4. Transferências → TurboWarp**, transfiram o .zip e sigam as **Instruções**: abrir o projeto de exemplo (`Ficheiro → Carregar do computador`, aceitando a extensão **sem sandbox**) ou carregar a extensão num projeto próprio (botão de extensões → **Extensão personalizada** → separador **Ficheiro**). Desafios:
   - A personagem pergunta com «pergunta e espera», reconhece a `resposta` com `reconhecer o texto [resposta]` e diz algo diferente conforme a `classe reconhecida`.
   - Se a `confiança de [classe reconhecida]` for menor que 60, diz «Não te percebi».
3. **(15 min) Discussão em grupo.** Perguntas:
   - Que frases enganavam o modelo? Porque acham que falhava?
   - Se todas as frases de «cumprimentar» forem escritas pela mesma pessoa, vai entender outra?
   - Que diferença há entre este assistente e um que só procura a palavra «olá»?

## Para ir mais longe

- Acrescentar uma classe **outra_coisa** com frases que não são de nenhuma das quatro, para o assistente saber dizer que não percebeu.
- Testar *Palavras importantes (regressão logística)* e comparar com a contagem de palavras.
- Trocar modelos entre pares: o modelo de outro par funciona da mesma forma com as vossas frases?

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Dados | 4 classes com 15 ou mais frases variadas | Poucas frases ou muito parecidas |
| Testes | Encontra e explica falhas do modelo | Só testa frases que já lá estavam |
| Melhoria | Acrescenta exemplos com intenção e compara modelos | Volta a treinar sem mudar nada |
| Programa | A personagem responde e usa a confiança | A personagem responde sempre o mesmo |
| Reflexão | Relaciona as falhas com os exemplos | Não explica as falhas |
