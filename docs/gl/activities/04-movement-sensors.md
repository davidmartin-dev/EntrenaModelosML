# Actividade 4. Que estou facendo? Un detector de movementos

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../actividades/04-movimientos-sensores.md), vale o orixinal.

**Nivel:** 3º-4º de ESO, Bacharelato e FP · **Duración:** 3 sesións de 50 minutos · **Agrupamento:** grupos de 3 · **Tipo de proxecto:** números (sensores)

Cada grupo mide cun acelerómetro como se move unha persoa (quieta, camiñando, correndo ou saltando), adestra unha árbore de decisión que o recoñece e lévaa á placa, que di en directo que movemento está vendo. A diferenza das imaxes ou os sons, aquí os datos son **números que o propio alumnado decide medir**: que resumir de cada segundo é parte do problema.

## Obxectivos

- Entender que un modelo aprende de medidas, e que elixir que medir (as *columnas*) importa tanto como o algoritmo.
- Ler unha árbore de decisión: que pregunta fai en cada paso e por que.
- Relacionar a importancia de cada columna co que pasa fisicamente.
- Levar un modelo a un microcontrolador e probalo con datos reais.

## Preparación

- Un proxecto de tipo **Números (sensores)** por grupo.
- Por grupo: unha placa **ESP32** (ou Raspberry Pi Pico) con **MicroPython**, un acelerómetro **MPU6050**, cables, un cable USB e unha batería USB ou un cable longo. Un ordenador con [Thonny](https://thonny.org).
- O programa de medida [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Escribe cada segundo unha fila con 5 números: a media de cada eixe (`media_x`, `media_y`, `media_z`), canto varía a aceleración (`variacion`) e o seu valor máis alto (`pico`).
- **Sen placas:** o conxunto [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) ten 40 filas por clase coas mesmas columnas. Son datos **simulados**: serven para facer as sesións 1 e 2, pero non para sacar conclusións sobre movementos reais. Impórtanse arrastrando os catro `.csv` ao editor, un en cada clase.

Conexións do MPU6050: VCC a 3V3, GND a GND, SDA ao pin 21 e SCL ao 22 do ESP32 (na Pico, SDA ao GP0 e SCL ao GP1, cambiando a liña `I2C_BUS` de `medir.py`).

Instrucións para o proxecto (copiar e pegar):

```markdown
## Reto: que estou facendo?

Crea catro clases: **quieto**, **camiñando**, **correndo** e **saltando**.

1. Suxeita a placa á cintura, sempre igual (a mesma posición e orientación).
2. Con `medir.py` en Thonny, mide **polo menos 30 segundos de cada movemento**. Cada segundo é unha fila.
3. Pega as filas na súa clase. A primeira liña da consola son os nomes das columnas: ponos con *Cambiar os nomes das columnas*.
4. Adestra con *Árbore de decisión* e mira a árbore na ficha do modelo. Apunta que pregunta fai primeiro.
5. Descárgao para **MicroPython** e fai que a placa diga en directo que estás facendo.
```

## Sesión 1: medir

1. **(10 min) Arranque.** Pregunta: como sabe un reloxo deportivo que estás correndo? Debuxa no encerado o que mediría un acelerómetro de pé (a gravidade, 9,8 m/s², cara abaixo) e ao saltar (subidas e baixadas grandes). Presenta as cinco columnas: non se garda cada medida, senón un **resumo de cada segundo**.
2. **(10 min) Montaxe.** Cada grupo conecta o MPU6050, abre `medir.py` en Thonny e execútao coa placa quieta sobre a mesa. Debe saír `media_z` preto de 9,8 (ou de -9,8, segundo como estea o sensor) e unha `variacion` pequena.
3. **(20 min) Medir.** Unha persoa do grupo leva a placa suxeita á cintura; outra controla Thonny; a terceira apunta que se mide e cando. Para cada movemento: executar, moverse 30-40 segundos, parar, copiar as filas e pegalas na súa clase. Descartade as primeiras e últimas filas, cando aínda non se movía.
4. **(10 min) Primeira ollada.** No editor, comparade as filas de *quieto* e de *saltando*. Que columna cambia máis? Escribide unha predición: «o modelo usará sobre todo a columna...».

## Sesión 2: adestrar e entender

1. **(10 min) Adestrar.** En **2. Xerar modelo**, con *Árbore de decisión*. Tarda un segundo. Abride a ficha.
2. **(15 min) Ler a árbore.** A ficha debuxa a árbore: cada caixa é unha pregunta do tipo «variacion ≤ 1,2?». Percorrédea cunha fila de cada clase. Preguntas:
   - Que pregunta fai primeiro? Coincide coa vosa predición?
   - Que di a **importancia de cada columna**? Hai algunha con 0 %? Por que non axuda?
3. **(10 min) Comparar algoritmos.** Adestrade tamén *Bosque aleatorio* e *Veciños máis próximos*. Comparade os acertos e a matriz de confusión. Que dous movementos se confunden máis? Ten sentido fisicamente?
4. **(15 min) Probar.** En **3. Probas**, escribide filas inventadas: que fai falta para que o modelo diga *correndo*? Probade tamén filas medidas de novo coa placa (con varias liñas próbase cada unha).

## Sesión 3: o detector na placa

1. **(15 min) Descargar.** En **4. Descargas → MicroPython**, descargade o .zip e seguide as **Instrucións**: copiar á placa con Thonny o módulo do modelo e `main.py`. Copiade tamén `medir.py`.
2. **(10 min) Sensores en directo.** En `main.py`, cambiade a liña `leer_sensores = None` por:

   ```python
   from medir import leer_sensores
   ```

   Así `main.py` usa a mesma función que mediu os datos: as filas calcúlanse igual ao aprender e ao recoñecer. Executade `main.py`: cada segundo escribe o movemento e a súa confianza.
3. **(15 min) Poñelo a proba.** Coa placa na cintura (e a batería USB, se a hai), cada grupo proba os catro movementos e outros que non mediu: subir escaleiras, sentar, bailar. Que di? Con que confianza?
4. **(10 min) Posta en común.**
   - Se colocades a placa ao revés ou no peto, segue acertando? Por que?
   - O modelo dun grupo funciona coa persoa doutro grupo?
   - Que columna engadiriades para distinguir *subir escaleiras* de *camiñando*?
   - Un reloxo deportivo fai isto mesmo. Que datos sobre ti está gardando?

## Para ir máis alá

- Engadir unha clase nova (*escaleiras*, *bici*) e medila.
- Cambiar o resumo: medir 2 segundos en vez de 1 (`MEDIDAS = 100`), ou engadir unha columna (por exemplo, o valor máis baixo). Hai que volver medir todo, porque as columnas cambian.
- Acender un LED ou mover un servo segundo o movemento recoñecido.
- Con Arduino en lugar de MicroPython: o destino **ESP32-S3** coa entrada «Os sensores da placa» xera `sensores.h`, cunha función `leerSensores()` para completar co mesmo cálculo.

## Avaliación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Datos | 4 clases con 30 filas ou máis, medidas sempre igual | Poucas filas ou placa en posicións distintas |
| Comprensión | Explica as preguntas da árbore e a importancia das columnas | Le a porcentaxe de acertos sen interpretala |
| Comparación | Compara algoritmos coa matriz de confusión | Proba un só algoritmo |
| Placa | O detector funciona en directo coa placa | Só proba na web |
| Reflexión | Relaciona os erros coa física e con como se mediu | Non explica os erros |
