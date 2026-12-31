# Activitats amb CyberPi (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/cyberpi/README.md), val l'original.

Quatre activitats per a la CyberPi de Makeblock. La placa recull les dades, la plataforma entrena el model i la placa el fa servir sola, sense ordinador ni internet. Cada fitxa porta el programa amb blocs i en Python: tria'n un.

| Activitat | Material | Classes | Nivell | Sessions |
| --- | --- | --- | --- | --- |
| [1. Temporitzador d'exercici](1-exercise-timer.md) | Només la placa | Exercici, Descans | 1r-2n ESO | 2 |
| [2. La caixa vigilada](2-guarded-box.md) | Distància i llum | Tancada, Oberta, Mà dins | 1r-3r ESO | 2 |
| [3. Rego la planta?](3-watering.md) | Humitat del sòl i llum | Regar, Esperar, No regar | 2n-4t ESO | 2-3 |
| [4. Ordres amb un objecte de color](4-colour-commands.md) | Smart Camera | Esquerra, Dreta, A prop, Res | 3r d'ESO a Batxillerat | 3 |

Comença per la 1, que no necessita cap mòdul. La 4 està **sense provar amb una Smart Camera real**: prova-la tu abans de portar-la a classe.

**Tens altres sensors?** Canvia els de la fitxa. El programa de registre i el model s'adapten sols als que triïs. Fes-ne servir un que canviï clarament entre una classe i una altra.

**Cal:** per grup, una CyberPi amb cable USB, els mòduls de la fitxa i un ordinador amb Chrome o Edge i internet per obrir mBlock. Per fer servir la placa sense cable, una bateria. L'administració ha d'haver instal·lat el mòdul «CyberPi (mBlock)» (vegeu la [guia de CyberPi](../../cyberpi.md)).

**Per programar amb blocs**, el professorat instal·la abans l'extensió amb un compte de Makeblock (vegeu [Amb blocs](../../cyberpi.md#amb-blocs)). Mentre no estigui publicada, només funciona amb el compte que la va instal·lar. Amb Python no cal cap compte per obrir el projecte.

## Passos comuns

1. **Crear el projecte** de tipus **Nombres (sensors)** i les classes, amb els noms exactes de la fitxa. El programa els fa servir.
2. **Descarregar el registre** amb **Registrar amb CyberPi**: marca només els sensors de la fitxa. Descarrega també `lector.html`.
3. **Pujar el registre** des d'ide.mblock.cc, en mode **Pujar**. Desconnecta la placa a mBlock, sense treure el cable, i connecta-la a `lector.html`.
4. **Comprovar els sensors** a la pantalla. Un sensor sense connectar marca 0: toca'l o tapa'l i mira si canvia.
5. **Gravar.** Tria la classe amb el joystick i prem **B**: grava 10 files, una per segon. Fes com a mínim **3 tandes per classe**, i canvia alguna cosa en cadascuna. Les files repetides es descarten en importar.
6. **Importar.** Desa el CSV al lector i importa'l al projecte.
7. **Gravar les files de prova.** Desconnecta el cable i torna'l a connectar perquè la placa comenci de zero, recarrega la pàgina del lector, connecta i grava **1 tanda més per classe**, millor amb una altra persona. Desa aquest segon CSV, però **no l'importis**.
8. **Entrenar** amb **Arbre de decisió** i amb **Bosc aleatori**.
9. **Mesurar els encerts.** A **3. Proves**, tria un model, marca **Comparar amb un altre model** i puja el segon CSV. Surt una taula amb els encerts de cada classe.
10. **Portar-lo a la placa.** A **4. Baixades**, busca **CyberPi (mBlock)** i tria **Python** o **Blocs**.
    - **Python:** obre el `.mblock` i canvia `al_empezar` i `en_cada_medida` per les de la fitxa. No toquis la resta.
    - **Blocs:** obre mBlock amb l'extensió, munta el programa de la fitxa i enganxa el text de `model.txt` a **fer servir el model**.

Si la placa mostra bé la classe però el teu programa no fa res, mira com has escrit el nom. En Python va sense accents, com surt a la pantalla.

**Si el model falla,** mira quines classes confon i grava més files d'aquestes. Després, entrena i porta el model una altra vegada a la placa.

## Avaluació

| Criteri | Assolit | En procés |
| --- | --- | --- |
| Dades | 25 files diferents o més per classe, amb situacions variades | Poques files o gairebé iguals |
| Prova | Mesura amb files que el model no ha vist i explica els errors | Només mira el percentatge de la fitxa |
| Programa | Funciona a la placa i té un canvi propi | Fa servir el programa sense canvis |
| Reflexió | Explica què no pot reconèixer el model i per què | Diu que falla, sense explicar per què |
