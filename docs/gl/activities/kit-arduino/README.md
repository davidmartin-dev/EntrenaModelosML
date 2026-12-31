# Actividades co kit de Arduino UNO R4 WiFi (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-arduino/README.md), vale o orixinal.

Catro actividades para o kit escolar. A placa mide cos módulos do kit, a plataforma adestra o modelo e a placa úsao soa, sen ordenador nin internet.

| Actividade | Sensores | Clases | Nivel | Sesións | Situación do kit |
| --- | --- | --- | --- | --- | --- |
| [1. O cubo que se recoñece](1-cube.md) | Acelerómetro | Cara 1 a Cara 6, Axitar | 1º-3º ESO | 2-3 | 6, El cubo inteligente |
| [2. Como está a aula?](2-classroom.md) | Luz e son por tons | Baleira, En silencio, En grupos, Recreo | 2º-4º ESO | 2-3 | 2, Medidor de luz del aula |
| [3. Está ben a máquina?](3-machine.md) | Acelerómetro e son por tons | Parada, Normal, Desequilibrada | 4º ESO a Bacharelato | 3 | Nova |
| [4. Que soa?](4-sounds.md) | Son por tons | Palmada, Asubío, Voz, Silencio, Ruído de clase | 3º ESO a Bacharelato | 2-3 | Nova |

Empeza pola 1: usa un só sensor e compróbase a simple vista.

As situacións do kit son as da páxina [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html), en castelán. Alí o alumnado escribe as regras; aquí apréndeas un modelo. Comparar as dúas solucións é a mellor pregunta de cada ficha.

**Fai falta:** por grupo, o kit, un cable USB de datos e un ordenador co IDE de Arduino e Chrome ou Edge. Para usar a placa sen cable, unha batería USB. A administración debe ter instalados os módulos «Árbore para o kit de Arduino» e «Kit de Arduino UNO R4 WiFi» (ver a [guía do kit](../../arduino-kit.md)).

## Pasos comúns

1. **Crear o proxecto** de tipo **Números (sensores)** e as clases, cos nomes e na orde da ficha. O programa úsaos.
2. **Descargar o rexistro** con **Rexistrar co kit de Arduino**: marca só os sensores da ficha, e o potenciómetro, o pulsador e a pantalla se os tes.
3. **Conectar** cada módulo como di `conexiones.html`, coa placa sen corrente, e subir o programa.
4. **Comprobar os sensores** na gráfica de `lector.html`: se moves ou tapas un, ten que cambiar.
5. **Gravar.** Elixe a clase e grava: son 10 filas, unha por segundo. Fai polo menos **3 quendas por clase** e cambia algo en cada unha.
6. **Importar.** Garda o CSV no lector e impórtao no proxecto. As filas repetidas descártanse.
7. **Gravar as filas de proba.** Preme **Borrar a placa** e grava **1 quenda máis por clase**, mellor con outra persoa. Garda este segundo CSV, pero **non o importes**.
8. **Adestrar** con **Árbore para o kit de Arduino**, unha vez cunha árbore e outra co bosque.
9. **Medir os acertos.** En **3. Probas**, elixe un modelo, marca **Comparar con outro modelo** e sube o segundo CSV. Sae unha táboa cos acertos de cada clase.
10. **Mirar como decide** na ficha do modelo: por que medida pregunta primeiro?
11. **Levalo á placa.** En **4. Descargas**, descarga **Kit escolar de Arduino (UNO R4 WiFi)**. En «a túa parte» do programa, cambia `alEmpezar` e `enCadaMedida` polas da ficha. Non toques o resto.

Se o IDE di que un nome como `CLASE_AXITAR` non existe, a clase do proxecto chámase doutra forma. Os nomes correctos están na liña `enum` do programa, sen acentos nin espazos.

**Se o modelo falla,** mira que clases confunde e grava máis filas desas. Despois, adestra e leva o modelo outra vez á placa.

## Avaliación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 25 filas distintas ou máis por clase, con situacións variadas | Poucas filas ou case iguais |
| Proba | Mide con filas que o modelo non viu e explica os fallos | Só mira a porcentaxe da ficha |
| Programa | Funciona na placa e ten un cambio propio | Usa o programa sen cambios |
| Reflexión | Compara o modelo cunha regra «se... entón» e di cando convén cada un | Di que falla, sen explicar por que |
