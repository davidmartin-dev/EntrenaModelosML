# Guia rápido para os alunos

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../guia-alumnado.md).

Vais ensinar um computador a reconhecer coisas: frases, fotografias, sons ou medidas de sensores. Não se programa: dão-se-lhe **exemplos** e ele aprende com eles. Ao que ele aprende chamamos **modelo**.

No [guia visual](visual-guide.md#2-o-projeto) podes ver todos os ecrãs.

## Entrar

1. Abre no navegador o endereço que o teu docente te der.
2. Em **Entrar no meu projeto**, escreve o nome do projeto e a palavra-passe. As maiúsculas e os acentos do nome não importam.
3. Se o teu docente te deu um **código de grupo**, podes criar o teu próprio projeto em **Criar um projeto novo**. Aponta bem o nome e a palavra-passe: sem eles não poderás voltar a entrar.

![Entrar no projeto](../img/guia/pt/01-portada.webp)

Ao entrar verás as instruções do teu docente. Podes voltar a lê-las com o botão **Instruções**.

## Os quatro passos

Em cima tens sempre os quatro passos. Podes andar entre eles quando quiseres.

### 1. Dados: reúne exemplos

![Classes e exemplos](../img/guia/pt/11-datos-imagen.webp)

- Cria uma **classe** por cada coisa que queiras reconhecer: «pedra», «papel», «tesoura». São precisas pelo menos duas.
- Acrescenta **exemplos** a cada classe:
  - nas imagens, fotografias com a **Câmara** ou ficheiros;
  - nos sons, gravações com o **Microfone** (cada segundo é um exemplo; com **Gravar palavras**, cada palavra);
  - nos textos, frases, uma por linha;
  - nos números, linhas de medidas (por exemplo, de um sensor), uma por linha, ou um ficheiro `.csv`. Todas as linhas devem ter os mesmos números, pela mesma ordem.
- O que não servir, marca-o e envia-o para o **Lixo**. De lá pode-se recuperar.

> **O truque:** procura variedade. Fotografias com fundos, luzes e posições diferentes; vozes diferentes; frases curtas e longas. Se quiseres que reconheça quando não há nada, cria uma classe «nada» ou «fundo».

### 2. Gerar modelo: treina

![Gerar modelo](../img/guia/pt/30-generar-modelo.webp)

1. Escolhe um algoritmo. Começa por um de **Para começar**. Em **Como aprende?** explica-te o que faz.
2. Carrega em **Treinar**. Verás quanto falta; se houver outros projetos a treinar, esperas a tua vez.
3. No fim aparece o teu modelo em **Modelos do projeto**. Abre a sua **ficha** (o ícone das barras) para ver até que ponto acerta, que classes confunde e como decide.

### 3. Testes: aprendeu?

![Testes](../img/guia/pt/51-pruebas-imagen.webp)

Testa com exemplos **novos**, que o modelo não tenha visto: uma fotografia diferente, outra voz, uma frase inventada, uma linha medida de novo. Vê a classe que escolhe e a certeza que tem (a percentagem).

- Se se enganar, volta a **1. Dados**, acrescenta exemplos parecidos com os que falha e treina outra vez.
- Carrega em **Porquê?** para ver que palavra, momento, parte da fotografia ou medida decidiu. Verifica se ele olha para o que deve.
- Com **Comparar com outro modelo** podes ver se o modelo novo é melhor do que o anterior.

O que testas aqui não se guarda no projeto.

### 4. Transferências: leva-o contigo

Escolhe o modelo e transfere-o para o que vais usar: **TurboWarp**, **App Inventor**, uma **placa** (ESP32, Arduino, micro:bit ou CyberPi), **MicroPython**, **Python** ou uma **página web**. O botão **Instruções** diz-te como o usar. Funciona sem internet.

![Transferências](../img/guia/pt/60-descargas.webp)

## Se alguma coisa falhar

| O que acontece | O que fazer |
| --- | --- |
| «Nome ou palavra-passe incorretos» | Revê o nome do projeto. Se não te lembras da palavra-passe, pede ao teu docente que a mude |
| A câmara ou o microfone não ligam | Carrega no cadeado da barra de endereços e autoriza a câmara ou o microfone |
| Não me deixa treinar | São precisas duas classes com 2 ou mais exemplos cada uma |
| Demora muito | Há outros treinos à frente. Entretanto, podes continuar a acrescentar exemplos |
| Acerta pouco | Mais variedade nos exemplos, classes mais diferentes entre si, ou experimenta outro algoritmo |
