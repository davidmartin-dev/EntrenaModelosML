# Activitat 4. Què estic fent? Un detector de moviments

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../actividades/04-movimientos-sensores.md), val l'original.

**Nivell:** 3r-4t d'ESO, Batxillerat i FP · **Durada:** 3 sessions de 50 minuts · **Agrupament:** grups de 3 · **Tipus de projecte:** nombres (sensors)

Cada grup mesura amb un acceleròmetre com es mou una persona (quieta, caminant, corrent o saltant), entrena un arbre de decisió que ho reconeix i el porta a la placa, que diu en directe quin moviment veu. A diferència de les imatges o els sons, aquí les dades són **nombres que el mateix alumnat decideix mesurar**: què resumir de cada segon és part del problema.

## Objectius

- Entendre que un model aprèn de mesures, i que triar què mesurar (les *columnes*) importa tant com l'algorisme.
- Llegir un arbre de decisió: quina pregunta fa a cada pas i per què.
- Relacionar la importància de cada columna amb el que passa físicament.
- Portar un model a un microcontrolador i provar-lo amb dades reals.

## Preparació

- Un projecte de tipus **Nombres (sensors)** per grup.
- Per grup: una placa **ESP32** (o Raspberry Pi Pico) amb **MicroPython**, un acceleròmetre **MPU6050**, cables, un cable USB i una bateria USB o un cable llarg. Un ordinador amb [Thonny](https://thonny.org).
- El programa de mesura [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Escriu cada segon una fila amb 5 nombres: la mitjana de cada eix (`media_x`, `media_y`, `media_z`), quant varia l'acceleració (`variacion`) i el seu valor més alt (`pico`).
- **Sense plaques:** el conjunt [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) té 40 files per classe amb les mateixes columnes. Són dades **simulades**: serveixen per fer les sessions 1 i 2, però no per treure conclusions sobre moviments reals. S'importen arrossegant els quatre `.csv` a l'editor, un a cada classe.

Connexions de l'MPU6050: VCC a 3V3, GND a GND, SDA al pin 21 i SCL al 22 de l'ESP32 (a la Pico, SDA al GP0 i SCL al GP1, canviant la línia `I2C_BUS` de `medir.py`).

Instruccions per al projecte (copiar i enganxar):

```markdown
## Repte: què estic fent?

Crea quatre classes: **quiet**, **caminant**, **corrent** i **saltant**.

1. Subjecta la placa a la cintura, sempre igual (la mateixa posició i orientació).
2. Amb `medir.py` a Thonny, mesura **com a mínim 30 segons de cada moviment**. Cada segon és una fila.
3. Enganxa les files a la seva classe. La primera línia de la consola són els noms de les columnes: posa'ls amb *Canvia els noms de les columnes*.
4. Entrena amb *Arbre de decisió* i mira l'arbre a la fitxa del model. Apunta quina pregunta fa primer.
5. Descarrega'l per a **MicroPython** i fes que la placa digui en directe què fas.
```

## Sessió 1: mesurar

1. **(10 min) Arrencada.** Pregunta: com sap un rellotge esportiu que estàs corrent? Dibuixa a la pissarra el que mesuraria un acceleròmetre dret (la gravetat, 9,8 m/s², cap avall) i en saltar (pujades i baixades grans). Presenta les cinc columnes: no es desa cada mesura, sinó un **resum de cada segon**.
2. **(10 min) Muntatge.** Cada grup connecta l'MPU6050, obre `medir.py` a Thonny i l'executa amb la placa quieta sobre la taula. Ha de sortir `media_z` a prop de 9,8 (o de -9,8, segons com estigui el sensor) i una `variacion` petita.
3. **(20 min) Mesurar.** Una persona del grup porta la placa subjecta a la cintura; una altra controla Thonny; la tercera apunta què es mesura i quan. Per a cada moviment: executar, moure's 30-40 segons, aturar, copiar les files i enganxar-les a la seva classe. Descarteu les primeres i les últimes files, quan encara no es movia.
4. **(10 min) Primer cop d'ull.** A l'editor, compareu les files de *quiet* i de *saltant*. Quina columna canvia més? Escriviu una predicció: «el model farà servir sobretot la columna...».

## Sessió 2: entrenar i entendre

1. **(10 min) Entrenar.** A **2. Generar el model**, amb *Arbre de decisió*. Triga un segon. Obriu la fitxa.
2. **(15 min) Llegir l'arbre.** La fitxa dibuixa l'arbre: cada caixa és una pregunta del tipus «variacion ≤ 1,2?». Recorreu-lo amb una fila de cada classe. Preguntes:
   - Quina pregunta fa primer? Coincideix amb la vostra predicció?
   - Què diu la **importància de cada columna**? N'hi ha alguna amb 0 %? Per què no ajuda?
3. **(10 min) Comparar algorismes.** Entreneu també *Bosc aleatori* i *Veïns més propers*. Compareu els encerts i la matriu de confusió. Quins dos moviments es confonen més? Té sentit físicament?
4. **(15 min) Provar.** A **3. Proves**, escriviu files inventades: què cal perquè el model digui *corrent*? Proveu també files mesurades de nou amb la placa (amb diverses línies se'n prova cada una).

## Sessió 3: el detector a la placa

1. **(15 min) Descarregar.** A **4. Baixades → MicroPython**, descarregueu el .zip i seguiu les **Instruccions**: copiar a la placa amb Thonny el mòdul del model i `main.py`. Copieu també `medir.py`.
2. **(10 min) Sensors en directe.** A `main.py`, canvieu la línia `leer_sensores = None` per:

   ```python
   from medir import leer_sensores
   ```

   Així `main.py` fa servir la mateixa funció que va mesurar les dades: les files es calculen igual en aprendre i en reconèixer. Executeu `main.py`: cada segon escriu el moviment i la seva confiança.
3. **(15 min) Posar-lo a prova.** Amb la placa a la cintura (i la bateria USB, si n'hi ha), cada grup prova els quatre moviments i altres que no ha mesurat: pujar escales, seure, ballar. Què diu? Amb quina confiança?
4. **(10 min) Posada en comú.**
   - Si poseu la placa del revés o a la butxaca, continua encertant? Per què?
   - El model d'un grup funciona amb la persona d'un altre grup?
   - Quina columna afegiríeu per distingir *pujar escales* de *caminant*?
   - Un rellotge esportiu fa això mateix. Quines dades teves està desant?

## Per anar més enllà

- Afegir una classe nova (*escales*, *bici*) i mesurar-la.
- Canviar el resum: mesurar 2 segons en lloc d'1 (`MEDIDAS = 100`), o afegir una columna (per exemple, el valor més baix). Cal tornar a mesurar-ho tot, perquè les columnes canvien.
- Encendre un LED o moure un servo segons el moviment reconegut.
- Amb Arduino en lloc de MicroPython: la destinació **ESP32-S3** amb l'entrada «Els sensors de la placa» genera `sensores.h`, amb una funció `leerSensores()` per completar amb el mateix càlcul.

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Dades | 4 classes amb 30 files o més, mesurades sempre igual | Poques files o placa en posicions diferents |
| Comprensió | Explica les preguntes de l'arbre i la importància de les columnes | Llegeix el percentatge d'encerts sense interpretar-lo |
| Comparació | Compara algorismes amb la matriu de confusió | Prova un sol algorisme |
| Placa | El detector funciona en directe amb la placa | Només prova al web |
| Reflexió | Relaciona els errors amb la física i amb com es va mesurar | No explica els errors |
