# Atividade 4. O que estou a fazer? Um detetor de movimentos

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../actividades/04-movimientos-sensores.md).

**Nível:** 9.º-10.º ano, ensino secundário e profissional · **Duração:** 3 sessões de 50 minutos · **Organização:** grupos de 3 · **Tipo de projeto:** números (sensores)

Cada grupo mede com um acelerómetro como se mexe uma pessoa (parada, a andar, a correr ou a saltar), treina uma árvore de decisão que o reconhece e leva-a para a placa, que diz em direto que movimento está a ver. Ao contrário das imagens ou dos sons, aqui os dados são **números que os próprios alunos decidem medir**: o que resumir de cada segundo faz parte do problema.

## Objetivos

- Perceber que um modelo aprende com medidas, e que escolher o que medir (as *colunas*) importa tanto como o algoritmo.
- Ler uma árvore de decisão: que pergunta faz em cada passo e porquê.
- Relacionar a importância de cada coluna com o que acontece fisicamente.
- Levar um modelo para um microcontrolador e testá-lo com dados reais.

## Preparação

- Um projeto do tipo **Números (sensores)** por grupo.
- Por grupo: uma placa **ESP32** (ou Raspberry Pi Pico) com **MicroPython**, um acelerómetro **MPU6050**, fios, um cabo USB e uma bateria USB ou um cabo comprido. Um computador com [Thonny](https://thonny.org).
- O programa de medida [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Escreve a cada segundo uma linha com 5 números: a média de cada eixo (`media_x`, `media_y`, `media_z`), quanto varia a aceleração (`variacion`) e o seu valor mais alto (`pico`).
- **Sem placas:** o conjunto [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) tem 40 linhas por classe com as mesmas colunas. São dados **simulados**: servem para fazer as sessões 1 e 2, mas não para tirar conclusões sobre movimentos reais. Importam-se arrastando os quatro `.csv` para o editor, um em cada classe.

Ligações do MPU6050: VCC a 3V3, GND a GND, SDA ao pino 21 e SCL ao 22 do ESP32 (na Pico, SDA ao GP0 e SCL ao GP1, mudando a linha `I2C_BUS` de `medir.py`).

Instruções para o projeto (copiar e colar):

```markdown
## Desafio: o que estou a fazer?

Cria quatro classes: **parado**, **andar**, **correr** e **saltar**.

1. Prende a placa à cintura, sempre igual (a mesma posição e orientação).
2. Com `medir.py` no Thonny, mede **pelo menos 30 segundos de cada movimento**. Cada segundo é uma linha.
3. Cola as linhas na sua classe. A primeira linha da consola são os nomes das colunas: põe-nos com *Mudar os nomes das colunas*.
4. Treina com *Árvore de decisão* e vê a árvore na ficha do modelo. Aponta que pergunta faz primeiro.
5. Transfere-o para **MicroPython** e faz com que a placa diga em direto o que estás a fazer.
```

## Sessão 1: medir

1. **(10 min) Arranque.** Pergunta: como sabe um relógio desportivo que estás a correr? Desenha no quadro o que mediria um acelerómetro de pé (a gravidade, 9,8 m/s², para baixo) e ao saltar (subidas e descidas grandes). Apresenta as cinco colunas: não se guarda cada medida, mas um **resumo de cada segundo**.
2. **(10 min) Montagem.** Cada grupo liga o MPU6050, abre `medir.py` no Thonny e executa-o com a placa parada na mesa. Deve sair `media_z` perto de 9,8 (ou de -9,8, conforme a posição do sensor) e uma `variacion` pequena.
3. **(20 min) Medir.** Uma pessoa do grupo leva a placa presa à cintura; outra controla o Thonny; a terceira aponta o que se mede e quando. Para cada movimento: executar, mexer-se 30-40 segundos, parar, copiar as linhas e colá-las na sua classe. Descartem as primeiras e as últimas linhas, quando ainda não se mexia.
4. **(10 min) Primeira vista de olhos.** No editor, comparem as linhas de *parado* e de *saltar*. Que coluna muda mais? Escrevam uma previsão: «o modelo vai usar sobretudo a coluna...».

## Sessão 2: treinar e perceber

1. **(10 min) Treinar.** Em **2. Gerar modelo**, com *Árvore de decisão*. Demora um segundo. Abram a ficha.
2. **(15 min) Ler a árvore.** A ficha desenha a árvore: cada caixa é uma pergunta do tipo «variacion ≤ 1,2?». Percorram-na com uma linha de cada classe. Perguntas:
   - Que pergunta faz primeiro? Coincide com a vossa previsão?
   - O que diz a **importância de cada coluna**? Há alguma com 0 %? Porque não ajuda?
3. **(10 min) Comparar algoritmos.** Treinem também *Floresta aleatória* e *Vizinhos mais próximos*. Comparem os acertos e a matriz de confusão. Que dois movimentos se confundem mais? Faz sentido fisicamente?
4. **(15 min) Testar.** Em **3. Testes**, escrevam linhas inventadas: o que é preciso para o modelo dizer *correr*? Testem também linhas medidas de novo com a placa (com várias, testa-se cada uma).

## Sessão 3: o detetor na placa

1. **(15 min) Transferir.** Em **4. Transferências → MicroPython**, transfiram o .zip e sigam as **Instruções**: copiar para a placa com o Thonny o módulo do modelo e `main.py`. Copiem também `medir.py`.
2. **(10 min) Sensores em direto.** Em `main.py`, mudem a linha `leer_sensores = None` para:

   ```python
   from medir import leer_sensores
   ```

   Assim `main.py` usa a mesma função que mediu os dados: as linhas calculam-se da mesma forma ao aprender e ao reconhecer. Executem `main.py`: a cada segundo escreve o movimento e a sua confiança.
3. **(15 min) Pô-lo à prova.** Com a placa à cintura (e a bateria USB, se houver), cada grupo testa os quatro movimentos e outros que não mediu: subir escadas, sentar-se, dançar. O que diz? Com que confiança?
4. **(10 min) Discussão em grupo.**
   - Se puserem a placa ao contrário ou no bolso, continua a acertar? Porquê?
   - O modelo de um grupo funciona com a pessoa de outro grupo?
   - Que coluna acrescentariam para distinguir *subir escadas* de *andar*?
   - Um relógio desportivo faz isto mesmo. Que dados sobre ti está a guardar?

## Para ir mais longe

- Acrescentar uma classe nova (*escadas*, *bicicleta*) e medi-la.
- Mudar o resumo: medir 2 segundos em vez de 1 (`MEDIDAS = 100`), ou acrescentar uma coluna (por exemplo, o valor mais baixo). É preciso voltar a medir tudo, porque as colunas mudam.
- Acender um LED ou mover um servo conforme o movimento reconhecido.
- Com Arduino em vez de MicroPython: o destino **ESP32-S3** com a entrada «Os sensores da placa» gera `sensores.h`, com uma função `leerSensores()` para completar com o mesmo cálculo.

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Dados | 4 classes com 30 ou mais linhas, medidas sempre da mesma forma | Poucas linhas ou placa em posições diferentes |
| Compreensão | Explica as perguntas da árvore e a importância das colunas | Lê a percentagem de acertos sem a interpretar |
| Comparação | Compara algoritmos com a matriz de confusão | Testa um só algoritmo |
| Placa | O detetor funciona em direto com a placa | Só testa na web |
| Reflexão | Relaciona os erros com a física e com a forma como se mediu | Não explica os erros |
