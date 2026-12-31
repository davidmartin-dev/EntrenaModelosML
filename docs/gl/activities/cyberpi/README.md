# Actividades con CyberPi (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/cyberpi/README.md), vale o orixinal.

Catro actividades para a CyberPi de Makeblock. A placa recolle os datos, a plataforma adestra o modelo e a placa úsao soa, sen ordenador nin internet. Cada ficha trae o programa con bloques e en Python: elixe un.

| Actividade | Material | Clases | Nivel | Sesións |
| --- | --- | --- | --- | --- |
| [1. Temporizador de exercicio](1-exercise-timer.md) | Só a placa | Exercicio, Descanso | 1º-2º ESO | 2 |
| [2. A caixa vixiada](2-guarded-box.md) | Distancia e luz | Pechada, Aberta, Man dentro | 1º-3º ESO | 2 |
| [3. Rego a planta?](3-watering.md) | Humidade do solo e luz | Regar, Esperar, Non regar | 2º-4º ESO | 2-3 |
| [4. Ordes cun obxecto de cor](4-colour-commands.md) | Smart Camera | Esquerda, Dereita, Preto, Nada | 3º ESO a Bacharelato | 3 |

Empeza pola 1, que non necesita ningún módulo. A 4 está **sen probar cunha Smart Camera real**: próbaa ti antes de levala á clase.

**Tes outros sensores?** Cambia os da ficha. O programa de rexistro e o modelo adáptanse sós aos que elixas. Usa un que cambie claramente entre unha clase e outra.

**Fai falta:** por grupo, unha CyberPi con cable USB, os módulos da ficha e un ordenador con Chrome ou Edge e internet para abrir mBlock. Para usar a placa sen cable, unha batería. A administración debe ter instalado o módulo «CyberPi (mBlock)» (ver a [guía de CyberPi](../../cyberpi.md)).

**Para programar con bloques**, o profesorado instala antes a extensión cunha conta de Makeblock (ver [Con bloques](../../cyberpi.md#con-bloques)). Mentres non estea publicada, só funciona coa conta que a instalou. Con Python non fai falta ningunha conta para abrir o proxecto.

## Pasos comúns

1. **Crear o proxecto** de tipo **Números (sensores)** e as clases, cos nomes exactos da ficha. O programa úsaos.
2. **Descargar o rexistro** con **Rexistrar con CyberPi**: marca só os sensores da ficha. Descarga tamén `lector.html`.
3. **Subir o rexistro** desde ide.mblock.cc, en modo **Subir**. Desconecta a placa en mBlock, sen quitar o cable, e conéctaa en `lector.html`.
4. **Comprobar os sensores** na pantalla. Un sensor sen conectar marca 0: tócao ou tápao e mira se cambia.
5. **Gravar.** Elixe a clase co joystick e preme **B**: grava 10 filas, unha por segundo. Fai polo menos **3 quendas por clase**, e cambia algo en cada unha. As filas repetidas descártanse ao importar.
6. **Importar.** Garda o CSV no lector e impórtao no proxecto.
7. **Gravar as filas de proba.** Desconecta o cable e volve conectalo para que a placa empece de cero, recarga a páxina do lector, conecta e grava **1 quenda máis por clase**, mellor con outra persoa. Garda este segundo CSV, pero **non o importes**.
8. **Adestrar** con **Árbore de decisión** e con **Bosque aleatorio**.
9. **Medir os acertos.** En **3. Probas**, elixe un modelo, marca **Comparar con outro modelo** e sube o segundo CSV. Sae unha táboa cos acertos de cada clase.
10. **Levalo á placa.** En **4. Descargas**, busca **CyberPi (mBlock)** e elixe **Python** ou **Bloques**.
    - **Python:** abre o `.mblock` e cambia `al_empezar` e `en_cada_medida` polas da ficha. Non toques o resto.
    - **Bloques:** abre mBlock coa extensión, monta o programa da ficha e pega o texto de `modelo.txt` en **usar o modelo**.

Se a placa mostra ben a clase pero o teu programa non fai nada, mira como escribiches o nome. En Python vai sen acentos, como sae na pantalla.

**Se o modelo falla,** mira que clases confunde e grava máis filas desas. Despois, adestra e leva o modelo outra vez á placa.

## Avaliación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 25 filas distintas ou máis por clase, con situacións variadas | Poucas filas ou case iguais |
| Proba | Mide con filas que o modelo non viu e explica os fallos | Só mira a porcentaxe da ficha |
| Programa | Funciona na placa e ten un cambio propio | Usa o programa sen cambios |
| Reflexión | Explica que non pode recoñecer o modelo e por que | Di que falla, sen explicar por que |
