# Guia ràpida per a l'alumnat

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../guia-alumnado.md), val l'original.

Ensenyaràs un ordinador a reconèixer coses: frases, fotos, sons o mesures de sensors. No es programa: se li donen **exemples** i n'aprèn. D'això que aprèn en diem **model**.

A la [guia visual](visual-guide.md#2-el-projecte) pots veure totes les pantalles.

## Entrar

1. Obre al navegador l'adreça que et doni el teu docent.
2. A **Entrar al meu projecte**, escriu el nom del projecte i la contrasenya. No importen les majúscules ni els accents del nom.
3. Si el teu docent t'ha donat un **codi de grup**, pots crear el teu propi projecte a **Crear un projecte nou**. Apunta bé el nom i la contrasenya: sense això no podràs tornar a entrar.

![Entrar al projecte](../img/guia/ca/01-portada.webp)

En entrar veuràs les instruccions del teu docent. Pots tornar a llegir-les amb el botó **Instruccions**.

## Els quatre passos

A dalt tens sempre els quatre passos. Pots anar i tornar entre ells quan vulguis.

### 1. Dades: reuneix exemples

![Classes i exemples](../img/guia/ca/11-datos-imagen.webp)

- Crea una **classe** per a cada cosa que vulguis reconèixer: «pedra», «paper», «tisora». En calen com a mínim dues.
- Afegeix **exemples** a cada classe:
  - en les imatges, fotos amb la **Càmera** o fitxers;
  - en els sons, enregistraments amb el **Micròfon** (cada segon és un exemple; amb **Gravar paraules**, cada paraula);
  - en els textos, frases, una per línia;
  - en els nombres, files de mesures (per exemple, d'un sensor), una per línia, o un fitxer `.csv`. Totes les files han de tenir els mateixos nombres, en el mateix ordre.
- El que no serveixi, marca-ho i envia-ho a la **Paperera**. Des d'allà es pot recuperar.

> **El truc:** busca varietat. Fotos amb fons, llums i posicions diferents; veus diferents; frases curtes i llargues. Si vols que reconegui quan no hi ha res, crea una classe «res» o «fons».

### 2. Generar el model: entrena

![Generar el model](../img/guia/ca/30-generar-modelo.webp)

1. Tria un algorisme. Comença per un de **Per començar**. A **Com aprèn?** t'explica què fa.
2. Prem **Entrenar**. Veuràs quant falta; si hi ha altres projectes entrenant, esperaràs el teu torn.
3. En acabar apareix el teu model a **Models del projecte**. Obre'n la **fitxa** (la icona de les barres) per veure fins a quin punt l'encerta, quines classes confon i com decideix.

### 3. Proves: ho ha après?

![Proves](../img/guia/ca/51-pruebas-imagen.webp)

Prova amb exemples **nous**, que el model no hagi vist: una foto diferent, una altra veu, una frase inventada, una fila mesurada de nou. Mira la classe que tria i com n'està de segur (el percentatge).

- Si s'equivoca, torna a **1. Dades**, afegeix exemples semblants als que falla i entrena una altra vegada.
- Prem **Per què?** per veure quina paraula, moment, part de la foto o mesura ha decidit. Comprova si es fixa en el que ha de fixar-se.
- Amb **Comparar amb un altre model** pots veure si el model nou és millor que l'anterior.

El que proves aquí no es desa al projecte.

### 4. Baixades: emporta-te'l

Tria el model i descarrega'l per al que vulguis fer servir: **TurboWarp**, **App Inventor**, una **placa** (ESP32, Arduino, micro:bit o CyberPi), **MicroPython**, **Python** o una **pàgina web**. El botó **Instruccions** et diu com fer-lo servir. Funciona sense internet.

![Baixades](../img/guia/ca/60-descargas.webp)

## Si alguna cosa no va

| Què passa | Què cal fer |
| --- | --- |
| «Nom o contrasenya incorrectes» | Revisa el nom del projecte. Si no la recordes, demana al teu docent que canviï la contrasenya |
| La càmera o el micròfon no s'encenen | Prem el cadenat de la barra d'adreces i permet la càmera o el micròfon |
| No em deixa entrenar | Calen dues classes amb 2 exemples o més cadascuna |
| Triga molt | Hi ha altres entrenaments davant. Mentrestant, pots continuar afegint exemples |
| Encerta poc | Més varietat en els exemples, classes més diferents entre si, o prova un altre algorisme |
