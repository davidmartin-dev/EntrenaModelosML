# Activitats amb micro:bit V2 (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/microbit/README.md), val l'original.

Cinc activitats adaptades dels [projectes amb CreateAI](https://microbit.org/projects/make-it-code-it/) de la Fundació Micro:bit. La placa recull les dades, la plataforma entrena el model i la placa el fa servir sola, sense ordinador ni internet.

| Activitat | Sensors | Classes | Nivell | Sessions |
| --- | --- | --- | --- | --- |
| [1. Temporitzador d'exercici](1-exercise-timer.md) | Acceleròmetre | Exercici, Sense exercici | 1r-2n ESO | 2 |
| [2. Temporitzador d'activitats](2-activity-timer.md) | Acceleròmetre | Caminar, Saltar, Quiet | 1r-3r ESO | 2 |
| [3. Amic contacontes](3-storytelling-friend.md) | Acceleròmetre | Saltar, Rodar, Dormir | 1r-2n ESO | 2-3 |
| [4. Interruptor de llum](4-light-switch.md) | Acceleròmetre i micròfon | Palmada, Salutació, Quiet | 2n-4t ESO | 2-3 |
| [5. Registre esportiu](5-sports-logger.md) | Acceleròmetre | Quiet, Caminar, Córrer | 3r d'ESO a Batxillerat | 3 |

Comença per la 1: té només dues classes i es comprova amb un cronòmetre. La 4 és la més difícil, perquè els gestos són curts.

**Cal:** per grup, una micro:bit V2 amb cable USB, portapiles i una corretja o una goma, i un ordinador amb internet per obrir MakeCode. L'administrador ha d'haver instal·lat els mòduls «Arbre per a micro:bit V2» i «micro:bit V2 (MakeCode)» (vegeu la [guia de micro:bit](../../microbit.md)).

## Passos comuns

1. **Crear el projecte** de tipus **Nombres (sensors)** i les classes, amb els noms exactes de la fitxa. El programa els fa servir.
2. **Descarregar el programa de registre** amb **Registrar amb micro:bit**: una placa i només els sensors de la fitxa. Importar-lo a MakeCode i carregar-lo a la placa.
3. **Gravar.** Col·loca la placa, tria la classe amb **B** i prem **A**: grava 10 files, una per segon. Fes com a mínim **3 tandes per classe**. Comença el moviment abans de prémer A, o demana a una altra persona que la premi.
4. **Passar les files.** Connecta la placa, descarrega el CSV de **MY_DATA.HTM** i importa'l al projecte. Desa el fitxer.
5. **Gravar les files de prova.** Esborra el que hi ha desat (**A+B** dues vegades) i grava **1 tanda més per classe**, millor amb una altra persona. Descarrega aquest segon CSV, però **no l'importis**.
6. **Entrenar** amb **Arbre per a micro:bit V2**, una vegada amb un arbre i una altra amb el bosc petit. Llegeix les **Comprovacions** de la fitxa.
7. **Mesurar els encerts.** A **3. Proves**, tria el model, marca **Comparar amb un altre model** i puja el segon CSV amb **Prova un fitxer .csv**. Surt una taula amb els encerts de cada classe i, a sota, les files que falla.
8. **Portar-lo a la placa.** A **4. Baixades**, descarrega **micro:bit V2 (MakeCode)** i importa'l a MakeCode.
9. **Posar el programa.** A MakeCode, prem **JavaScript**, esborra tot el que hi ha a `main.ts`, enganxa el programa de la fitxa i torna a **Blocs**. Prem **Baixar** per carregar-lo a la placa.

Si MakeCode marca en vermell un nom com `ClaseML.Saltar`, la classe del projecte es diu d'una altra manera. Escriu `ClaseML.` i tria el nom correcte de la llista. Els accents i els espais desapareixen: «Sense exercici» és `ClaseML.SenseExercici`.

**Si el model falla,** mira quines classes confon, esborra les files mal gravades i grava més d'aquestes classes. Després, entrena, descarrega i enganxa el programa una altra vegada.

## Comparar amb CreateAI

[micro:bit CreateAI](https://createai.microbit.org) fa el mateix amb una xarxa neuronal i només amb l'acceleròmetre. Comparar les dues eines és una bona activitat per acabar, i ajuda a millorar aquesta plataforma.

CreateAI necessita Chrome o Edge, i [una placa amb Bluetooth o dues plaques sense](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Fes servir les mateixes classes, la mateixa persona, la mateixa posició de la placa i el mateix nombre de segons gravats en totes dues.
2. Entrena en totes dues i carrega cada model a la placa, un després de l'altre.
3. Escriu una llista desordenada amb 10 repeticions de cada classe. Una persona la llegeix, una altra fa el moviment durant 3 segons i una altra apunta el que respon la placa.
4. Repeteix la mateixa llista amb l'altre model.

| Classe | Encerts amb EntrenaModelosML | «No ho sé» | Encerts amb CreateAI | Sense resposta |
| --- | --- | --- | --- | --- |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |

Amb 10 repeticions, una diferència d'un o dos encerts pot ser casualitat.

Per a la posada en comú: quina respon abans? Quina explica per què decideix? On es queden les dades en cadascuna?

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Dades | 30 files o més per classe, variades i amb la placa sempre igual | Poques files o totes iguals |
| Prova | Mesura amb files que el model no ha vist i explica els errors | Només mira el percentatge de la fitxa |
| Programa | Funciona a la placa i té un canvi propi | Fa servir el programa sense canvis |
| Reflexió | Explica què no pot reconèixer el model i per què | Diu que falla, sense explicar per què |
