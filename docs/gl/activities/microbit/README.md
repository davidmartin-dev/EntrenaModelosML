# Actividades con micro:bit V2 (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/microbit/README.md), vale o orixinal.

Cinco actividades adaptadas dos [proxectos con CreateAI](https://microbit.org/projects/make-it-code-it/) da Fundación Micro:bit. A placa recolle os datos, a plataforma adestra o modelo e a placa úsao soa, sen ordenador nin internet.

| Actividade | Sensores | Clases | Nivel | Sesións |
| --- | --- | --- | --- | --- |
| [1. Temporizador de exercicio](1-exercise-timer.md) | Acelerómetro | Exercicio, Sen exercicio | 1º-2º ESO | 2 |
| [2. Temporizador de actividades](2-activity-timer.md) | Acelerómetro | Camiñar, Saltar, Quieto | 1º-3º ESO | 2 |
| [3. Amigo contacontos](3-storytelling-friend.md) | Acelerómetro | Saltar, Rodar, Durmir | 1º-2º ESO | 2-3 |
| [4. Interruptor de luz](4-light-switch.md) | Acelerómetro e micrófono | Palmada, Saúdo, Quieto | 2º-4º ESO | 2-3 |
| [5. Rexistro deportivo](5-sports-logger.md) | Acelerómetro | Quieto, Camiñar, Correr | 3º ESO a Bacharelato | 3 |

Empeza pola 1: ten só dúas clases e compróbase cun cronómetro. A 4 é a máis difícil, porque os xestos son curtos.

**Fai falta:** por grupo, unha micro:bit V2 con cable USB, portapilas e unha correa ou unha goma, e un ordenador con internet para abrir MakeCode. O administrador debe ter instalados os módulos «Árbore para micro:bit V2» e «micro:bit V2 (MakeCode)» (ver a [guía de micro:bit](../../microbit.md)).

## Pasos comúns

1. **Crear o proxecto** de tipo **Números (sensores)** e as clases, cos nomes exactos da ficha. O programa úsaos.
2. **Descargar o programa de rexistro** con **Rexistrar con micro:bit**: unha placa e só os sensores da ficha. Importalo en MakeCode e cargalo na placa.
3. **Gravar.** Coloca a placa, elixe a clase con **B** e preme **A**: grava 10 filas, unha por segundo. Fai polo menos **3 quendas por clase**. Empeza o movemento antes de premer A, ou pide a outra persoa que a prema.
4. **Pasar as filas.** Conecta a placa, descarga o CSV de **MY_DATA.HTM** e impórtao no proxecto. Garda o ficheiro.
5. **Gravar as filas de proba.** Borra o gardado (**A+B** dúas veces) e grava **1 quenda máis por clase**, mellor con outra persoa. Descarga este segundo CSV, pero **non o importes**.
6. **Adestrar** con **Árbore para micro:bit V2**, unha vez cunha árbore e outra co bosque pequeno. Le as **Comprobacións** da ficha.
7. **Medir os acertos.** En **3. Probas**, elixe o modelo, marca **Comparar con outro modelo** e sube o segundo CSV con **Probar un ficheiro .csv**. Sae unha táboa cos acertos de cada clase e, debaixo, as filas que falla.
8. **Levalo á placa.** En **4. Descargas**, descarga **micro:bit V2 (MakeCode)** e impórtao en MakeCode.
9. **Poñer o programa.** En MakeCode, preme **JavaScript**, borra todo o que hai en `main.ts`, pega o programa da ficha e volve a **Bloques**. Preme **Descargar** para cargalo na placa.

Se MakeCode marca en vermello un nome como `ClaseML.Saltar`, a clase do proxecto chámase doutra forma. Escribe `ClaseML.` e elixe o nome correcto da lista. Os acentos e os espazos desaparecen: «Sen exercicio» é `ClaseML.SenExercicio`.

**Se o modelo falla,** mira que clases confunde, borra as filas mal gravadas e grava máis desas clases. Despois, adestra, descarga e pega o programa outra vez.

## Comparar con CreateAI

[micro:bit CreateAI](https://createai.microbit.org) fai o mesmo cunha rede neuronal e só co acelerómetro. Comparar as dúas ferramentas é unha boa actividade para rematar, e axuda a mellorar esta plataforma.

CreateAI necesita Chrome ou Edge, e [unha placa con Bluetooth ou dúas placas sen el](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Usa as mesmas clases, a mesma persoa, a mesma posición da placa e o mesmo número de segundos gravados nas dúas.
2. Adestra nas dúas e carga cada modelo na placa, un despois do outro.
3. Escribe unha lista desordenada con 10 repeticións de cada clase. Unha persoa lea, outra fai o movemento durante 3 segundos e outra apunta o que responde a placa.
4. Repite a mesma lista co outro modelo.

| Clase | Acertos con EntrenaModelosML | «Non o sei» | Acertos con CreateAI | Sen resposta |
| --- | --- | --- | --- | --- |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |

Con 10 repeticións, unha diferenza dun ou dous acertos pode ser casualidade.

Para a posta en común: cal responde antes? Cal explica por que decide? Onde quedan os datos en cada unha?

## Avaliación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 30 filas ou máis por clase, variadas e coa placa sempre igual | Poucas filas ou todas iguais |
| Proba | Mide con filas que o modelo non viu e explica os fallos | Só mira a porcentaxe da ficha |
| Programa | Funciona na placa e ten un cambio propio | Usa o programa sen cambios |
| Reflexión | Explica que non pode recoñecer o modelo e por que | Di que falla, sen explicar por que |
