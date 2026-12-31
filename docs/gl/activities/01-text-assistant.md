# Actividade 1. Un asistente que entende

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../actividades/01-asistente-texto.md), vale o orixinal.

**Nivel:** 1º e 2º de ESO · **Duración:** 2 sesións de 50 minutos · **Agrupamento:** parellas · **Tipo de proxecto:** textos

O alumnado adestra un modelo que recoñece a intención dunha frase (saudar, despedirse, pedir axuda ou dar as grazas). Despois programa en TurboWarp un personaxe que contesta segundo o que se lle escribe.

## Obxectivos

- Entender que un modelo aprende de exemplos e que se equivoca co que non viu.
- Distinguir adestrar, probar e usar un modelo.
- Usar a confianza dun modelo para decidir nun programa.

## Preparación

- Un proxecto de textos por parella. Créaos ti ou reparte o código do grupo.
- Ordenadores con navegador e acceso a [TurboWarp](https://turbowarp.org) (tamén funciona a versión de escritorio, sen conexión).
- Opcional: o conxunto `ejemplos/texto_asistente` (30 frases en castelán por clase), para comparar ao final cun conxunto «de fóra».

Instrucións para o proxecto (copiar e pegar):

```markdown
## Reto: un asistente que entende

Crea catro clases: **saudar**, **despedirse**, **pedir_axuda** e **dar_grazas**.

1. Escribe polo menos **15 frases distintas** en cada clase. Inventa: formais, informais, curtas, longas, con faltas...
2. Adestra con *Conta de palabras* e proba con frases novas en **3. Probas**.
3. Apunta tres frases nas que se equivoque.
4. Descárgao para **TurboWarp** e fai que o teu personaxe conteste.
```

## Sesión 1: datos, adestramento e probas

1. **(10 min) Arranque.** Pregunta á clase como sabería un ordenador que «ei, que pasa!» é un saúdo. Recolle ideas: unha lista de palabras? E se escribo «boas»? Presenta a idea de aprender de exemplos.
2. **(20 min) Datos.** Cada parella entra no seu proxecto, crea as catro clases e escribe as súas frases. Insiste na variedade.
3. **(10 min) Adestrar.** En **2. Xerar modelo**, con *Conta de palabras (Naive Bayes)*. Tarda uns segundos. Abride a ficha: que porcentaxe de acertos sae? Que clases confunde?
4. **(10 min) Probar.** En **3. Probas**, activando «probar ao escribir». Cada parella busca frases que enganen o modelo e apúntaas.

## Sesión 2: mellorar e usar

1. **(10 min) Mellorar.** Engadide exemplos parecidos ás frases que fallaban e volvede adestrar. Comparade o modelo novo co anterior en **Probas** (*Comparar con outro modelo*).
2. **(25 min) TurboWarp.** En **4. Descargas → TurboWarp**, descargade o .zip e seguide as **Instrucións**: abrir o proxecto de exemplo (`Ficheiro → Cargar desde o ordenador`, aceptando a extensión **sen sandbox**) ou cargar a extensión nun proxecto propio (botón de extensións → **Extensión personalizada** → lapela **Ficheiro**). Retos:
   - O personaxe pregunta con «preguntar e agardar», recoñece a `resposta` con `recoñecer o texto [resposta]` e di algo distinto segundo a `clase recoñecida`.
   - Se a `confianza de [clase recoñecida]` é menor que 60, di «Non te entendín».
3. **(15 min) Posta en común.** Preguntas:
   - Que frases enganaban o modelo? Por que credes que fallaba?
   - Se todas as frases de «saudar» as escribe a mesma persoa, entenderá a outra?
   - Que diferenza hai entre este asistente e un que só busca a palabra «ola»?

## Para ir máis alá

- Engadir unha clase **outra_cousa** con frases que non son de ningunha das catro, para que o asistente saiba dicir que non entendeu.
- Probar *Palabras importantes (regresión loxística)* e comparar coa conta de palabras.
- Intercambiar modelos entre parellas: funciona igual o modelo doutra parella coas vosas frases?

## Avaliación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Datos | 4 clases con 15 frases variadas ou máis | Poucas frases ou moi parecidas |
| Probas | Atopa e explica fallos do modelo | Só proba frases que xa estaban |
| Mellora | Engade exemplos con intención e compara modelos | Volve adestrar sen cambiar nada |
| Programa | O personaxe contesta e usa a confianza | O personaxe contesta sempre o mesmo |
| Reflexión | Relaciona os fallos cos exemplos | Non explica os fallos |
