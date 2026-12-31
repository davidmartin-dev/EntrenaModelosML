# Actividades co kit de micro:bit V2 (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-microbit/README.md), vale o orixinal.

Cinco actividades para o kit escolar. A placa mide cos módulos do kit e cos seus propios sensores, a plataforma adestra o modelo e a placa move as saídas do kit soa, sen ordenador nin internet.

| Actividade | Sensores | Clases | Nivel | Sesións | Situación do kit |
| --- | --- | --- | --- | --- | --- |
| [1. O testo que avisa](1-plant-pot.md) | Humidade de terra e luz LDR | Ben, Necesita auga, Demasiado sol | 1º-3º ESO | 2-3 | 6, La maceta inteligente |
| [2. A caixa que nota quen a toca](2-box.md) | Acelerómetro, vibración e luz LDR | En repouso, Móvena, Golpéana, Aberta | 1º-3º ESO | 2-3 | 5, Alarma para una caja secreta |
| [3. Aparcar mellor](3-parking.md) | Ultrasóns | Quieto, Achégase amodo, Achégase á présa, Afástase | 2º-4º ESO | 2 | 9, Aparcar con el oído |
| [4. Xestos co joystick](4-joystick.md) | Joystick | Quieto, Círculo, Zigzag, Sacudida | 1º-4º ESO | 2 | 10, Atrapa la moneda |
| [5. Sons da aula](5-sounds.md) | Micrófono da placa, por tons | Palmada, Asubío, Voz, Silencio, Ruído de clase | 3º ESO a Bacharelato | 2-3 | Nova |

Empeza pola 4, que só necesita un módulo e se grava en poucos minutos. Para a 5 abonda coa placa, aínda que a tira de ledes a fai máis vistosa.

As situacións do kit son as da páxina [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html), en castelán e pensadas para 6º de Primaria. Alí o alumnado escribe as regras; aquí apréndeas un modelo, e por iso estas fichas son para ESO e Bacharelato. Comparar as dúas solucións é a mellor pregunta de cada ficha.

**Fai falta:** por grupo, o kit coas pilas da placa de expansión, un cable USB de datos e un ordenador con Chrome ou Edge e internet para abrir MakeCode. A administración debe ter instalados os módulos «Árbore para o kit de micro:bit» e «Kit de micro:bit V2» (ver a [guía do kit](../../microbit-kit.md)).

## Pasos comúns

1. **Crear o proxecto** de tipo **Números (sensores)** e as clases, cos nomes exactos da ficha. O programa úsaos.
2. **Descargar o rexistro** con **Rexistrar co kit de micro:bit**: marca só os sensores da ficha.
3. **Conectar** cada módulo como di `conexiones.html`, coa placa de expansión apagada e sen o cable USB. Despois, acende as pilas, importa o `.mkcd` en MakeCode, descárgao á placa e pecha esa lapela.
4. **Comprobar os sensores** na gráfica de `lector.html`: se usas un, ten que cambiar.
5. **Gravar.** Elixe a clase con **B** e preme **A**, ou faino desde o lector: grava 10 filas, unha por segundo. Fai polo menos **3 quendas por clase** e cambia algo en cada unha.
6. **Importar.** Garda o CSV no lector e impórtao no proxecto. As filas repetidas descártanse.
7. **Gravar as filas de proba.** Preme **Borrar a placa** e grava **1 quenda máis por clase**, mellor con outra persoa. Garda este segundo CSV, pero **non o importes**.
8. **Adestrar** con **Árbore para o kit de micro:bit**, unha vez cunha árbore e outra co bosque.
9. **Medir os acertos.** En **3. Probas**, elixe un modelo, marca **Comparar con outro modelo** e sube o segundo CSV. Sae unha táboa cos acertos de cada clase.
10. **Mirar como decide** na ficha do modelo: por que medida pregunta primeiro?
11. **Levalo á placa.** En **4. Descargas**, descarga **Kit escolar de micro:bit (V2, MakeCode)** e importa o seu `.mkcd`. A súa folla `conexiones.html` di onde vai cada saída. Preme **A** na placa para probalas.
12. **Poñer o programa.** En MakeCode, preme **JavaScript**, borra todo o que hai en `main.ts`, pega o programa da ficha e volve a **Bloques**. Preme **Descargar** para cargalo na placa.

Se MakeCode marca en vermello un nome como `ClaseML.Quieto`, a clase do proxecto chámase doutra forma. Escribe `ClaseML.` e elixe o nome correcto da lista. Os acentos e os espazos desaparecen: «Necesita auga» é `ClaseML.NecesitaAuga`.

**Se o modelo falla,** mira que clases confunde e grava máis filas desas. Despois, adestra, descarga e pega o programa outra vez.

## Avaliación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 25 filas distintas ou máis por clase, con situacións variadas | Poucas filas ou case iguais |
| Proba | Mide con filas que o modelo non viu e explica os fallos | Só mira a porcentaxe da ficha |
| Programa | Funciona na placa e ten un cambio propio | Usa o programa sen cambios |
| Reflexión | Compara o modelo cunha regra «se... entón» e di cando convén cada un | Di que falla, sen explicar por que |
