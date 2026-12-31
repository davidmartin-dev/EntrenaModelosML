# Atividade 3. Um robô que obedece à voz

> Tradução feita com IA. Se houver diferenças, vale o [original em castelhano](../../actividades/03-ordenes-voz.md).

**Nível:** 10.º ano, ensino secundário ou profissional · **Duração:** 3 ou 4 sessões de 50 minutos · **Organização:** equipas de 3 · **Tipo de projeto:** sons

Cada equipa treina um modelo que reconhece quatro ordens de voz e o silêncio, e usa-o para mover uma personagem do TurboWarp ou, com mais tempo, uma placa ESP32-S3 com microfone. É a mais exigente das três primeiras: os sons variam muito (vozes, distância, ruído) e a classe «fundo» é imprescindível.

## Objetivos

- Reunir dados de áudio representativos: várias vozes, distâncias e ruído de fundo.
- Comparar algoritmos (impressão digital MFCC e rede com espectrograma) em acertos, tamanho e velocidade.
- Usar o modelo num sistema que atua: limiar de confiança e reconhecimento contínuo.

## Preparação

- Um projeto de sons por equipa.
- Computadores com microfone (ou auscultadores com microfone). O endereço deve começar por `https://`.
- Para a opção com placa: uma ESP32-S3 com microfone (por exemplo, XIAO ESP32S3 Sense) e o IDE do Arduino com o núcleo do ESP32 instalado. As instruções de **Transferências** dizem o que é preciso.
- Opcional: o conjunto `ejemplos/` *audio_ordenes* (240 gravações em inglês do Speech Commands) para comparar com um conjunto grande.

Instruções para o projeto (copiar e colar):

```markdown
## Desafio: ordens de voz

Classes: **frente**, **tras**, **esquerda**, **direita** e **fundo**.

1. Grava cada ordem **20 vezes** ou mais com o **Microfone**: cada segundo é um exemplo, por isso diz a ordem uma vez por segundo.
2. Que gravem **todas as pessoas da equipa**, a diferentes distâncias.
3. Em **fundo**, grava 30 segundos de silêncio, de ruído da sala e de gente a falar de outras coisas.
4. Treina com *Impressão digital do som* e com *Reconhecedor de sons (espetrograma)*, e compara.
```

## Sessão 1: gravar

1. **(10 min) Arranque.** Ouçam a mesma palavra dita por três pessoas. Soa igual? O que muda? Explica que o modelo não recebe a palavra, mas um segundo de som, que a plataforma transforma numa espécie de imagem do som (espectrograma).
2. **(30 min) Gravação.** À vez, num canto sossegado e depois na sala normal. Cada segundo gravado é um exemplo: convém dizer a ordem a meio de cada segundo. Ouçam alguns exemplos e enviem para o lixo os que estiverem cortados.
3. **(10 min) Fundo.** Grava a classe **fundo**. Sem ela, o robô mexe-se com qualquer ruído.

## Sessão 2: treinar e comparar

1. **(15 min) Dois modelos.** Treinem *Impressão digital do som (MFCC + árvores)* e *Reconhecedor de sons (espetrograma)*. Vejam nas fichas os acertos, o tamanho e o tempo de treino.
2. **(20 min) Testes.** Em **3. Testes**, *Comparar com outro modelo* e microfone em contínuo. Que experimente alguém de outra equipa: entende a sua voz?
3. **(15 min) Melhorar.** Gravem o que falha (outra voz, mais longe, mais ruído) e voltem a treinar.

## Sessão 3 (e 4): um robô que obedece

**Opção A, TurboWarp.** Em **4. Transferências → TurboWarp**, carreguem a extensão e programem:

- `ouvir sem parar [ligar]` ao carregar na bandeira verde;
- `quando for reconhecida [esquerda]` → rodar e andar; o mesmo com as outras ordens;
- ignorar as ordens com `confiança de [classe reconhecida]` menor que 70, para o ruído não mexer a personagem.

**Opção B, placa ESP32-S3.** Em **4. Transferências → ESP32-S3**, escolham a vossa placa e *O microfone da placa*. Abram o projeto no IDE do Arduino seguindo o `LEEME.md` (definições da placa, PSRAM e partições) e carreguem-no. O monitor série mostra a ordem reconhecida e a sua confiança. Desafio: acender um LED diferente por ordem, ou mover dois servos ou um carro robô.

**(15 min) Discussão em grupo:**

- Que algoritmo funcionou melhor com vozes novas? E na placa, qual cabe e qual responde primeiro?
- O que acontecia antes de terem uma boa classe «fundo»?
- Que riscos tem um assistente de voz que está sempre a ouvir? Onde estão as gravações desta plataforma? (No servidor da escola, não na internet.)

## Para ir mais longe

- Usar *YAMNet* (mais preciso, mas não cabe na placa) e discutir o equilíbrio entre precisão e tamanho.
- Medir na placa quanto demora cada reconhecimento.
- Acrescentar uma palavra de ativação («robô») como classe à parte, e que o robô só obedeça depois de a ouvir.

## Avaliação

| Critério | Conseguido | Em progresso |
| --- | --- | --- |
| Dados de áudio | Várias vozes e distâncias, classe «fundo» completa | Uma só voz ou sem «fundo» |
| Comparação | Compara dois algoritmos com dados (acertos, tamanho, tempo) | Escolhe sem comparar |
| Teste com outras pessoas | Testa com vozes alheias e melhora | Só testa com a sua voz |
| Sistema | Usa limiar de confiança e responde bem na sala | Ativa-se com qualquer ruído |
| Reflexão | Fala de privacidade e dos limites do modelo | Não relaciona com usos reais |
