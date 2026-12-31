# Atividade 2. Para que contentor vai?

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../actividades/02-reciclaje-imagenes.md).

**Nível:** 8.º a 10.º ano · **Duração:** 3 sessões de 50 minutos · **Organização:** equipas de 3 ou 4 · **Tipo de projeto:** imagens

Cada equipa treina um modelo que reconhece, com a câmara, para que contentor vai um resíduo. Depois usa-o numa página web ou numa app do telemóvel. A atividade serve para falar da variedade dos dados, da classe «nada» e da matriz de confusão.

## Objetivos

- Reunir um conjunto de imagens variado e equilibrado.
- Interpretar os acertos por classe e a matriz de confusão.
- Reconhecer os enviesamentos de um conjunto de dados (fundo, luz, objetos repetidos).

## Preparação

- Um projeto de imagens por equipa.
- Computadores com webcam (ou portáteis). O endereço da plataforma deve começar por `https://` para a câmara funcionar.
- Resíduos limpos de cada tipo: latas, pacotes, garrafas de plástico, papel e cartão, cascas de fruta de plástico ou desenhadas... Uns 5 ou 6 objetos diferentes por classe.
- Opcional, para a sessão 3: telemóveis Android com [MIT App Inventor](https://ai2.appinventor.mit.edu) e a app MIT AI2 Companion.

Instruções para o projeto (copiar e colar):

```markdown
## Desafio: para que contentor vai?

Classes: **amarelo** (embalagens), **azul** (papel e cartão), **castanho** (orgânico) e **nada** (a mesa vazia).

1. Tira **30 fotografias** de cada classe com a **Câmara** (usa a rajada e mexe o objeto).
2. Usa **objetos diferentes** e muda o fundo e a luz de vez em quando.
3. Treina com *Reconhecedor de imagens (MobileNet)*.
4. Vê a **ficha**: que classes confunde?
```

## Sessão 1: reunir imagens

1. **(10 min) Arranque.** Mostra uma lata e pergunta: como sabe uma pessoa que vai para o amarelo? Pela cor, pela forma, pelo material? O que teria de ver um computador?
2. **(30 min) Fotografias.** Cada equipa cria as classes e tira as fotografias com a câmara. Distribui papéis: quem segura, quem dispara e quem revê. Insiste na classe **nada**: sem ela, o modelo dirá sempre um contentor, mesmo que não haja nada à frente.
3. **(10 min) Revisão.** Apaguem as fotografias tremidas ou em que não se vê o objeto (seleção e **Lixo**).

## Sessão 2: treinar, medir e melhorar

1. **(10 min) Treinar** com MobileNet. Enquanto treina, vê a fila no teu **Painel**: há várias equipas ao mesmo tempo.
2. **(15 min) Ler a ficha.**
   - Que percentagem de acertos tem o modelo e com quantas fotografias se mediu?
   - Na **matriz de confusão**, cada linha é a classe real e cada coluna a resposta do modelo. Que classes confunde? Faz sentido (um pacote e uma caixa de cartão são parecidos)?
3. **(15 min) Testar com o que não viu.** Em **3. Testes**, com a câmara ao vivo, usem objetos que não estavam nas fotografias e apontem o que acontece. Depois, troquem de mesa com outra equipa: outro fundo e outra luz.
4. **(10 min) Melhorar.** Acrescentem fotografias dos casos que falham, voltem a treinar e comparem os dois modelos.

## Sessão 3: usá-lo fora

Escolhe uma das duas opções:

- **Página web (mais simples):** em **4. Transferências → Página web (HTML)**, transfiram a página e abram-na com duplo clique. Funciona sem ligação, com a câmara do computador. Desafio: imprimam cartazes dos contentores e verifiquem se a página acerta com resíduos trazidos de casa.
- **App Inventor (mais completo):** em **4. Transferências → App Inventor**, importem a app de exemplo `.aia`, testem-na com o Companion e alterem-na para que, conforme a classe, mude a cor do ecrã e diga o contentor em voz alta (`TextToSpeech`).

**(15 min) Discussão em grupo:**

- Que equipa conseguiu o modelo que melhor funciona com objetos novos? O que fez de diferente?
- Se todas as fotografias de «amarelo» são latas vermelhas, o que aprendeu o modelo na realidade?
- Usariam este modelo numa central de reciclagem a sério? O que seria preciso?

## Para ir mais longe

- Treinar com *MobileNet 96 px* e levá-lo para uma placa ESP32-S3 com câmara (por exemplo, a XIAO ESP32S3 Sense). As instruções de **Transferências** explicam como compilá-lo no computador.
- Testar *Parecido com os exemplos (k vizinhos)*, que é quase instantâneo depois de treinar com MobileNet, e discutir porquê.

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Conjunto de dados | Classes equilibradas, objetos e fundos variados, classe «nada» | Poucas fotografias, um só objeto por classe ou sem «nada» |
| Interpretação | Explica a matriz de confusão com exemplos | Só olha para a percentagem total |
| Melhoria | Deteta um enviesamento e corrige-o com novos dados | Repete o treino sem alterações |
| Utilização | A página ou a app funcionam com resíduos novos | Só funciona com os objetos das fotografias |
| Trabalho de equipa | Papéis distribuídos e alternados | Uma pessoa faz tudo |
