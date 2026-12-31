# Manual del docent

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../manual-docente.md), val l'original.

EntrenaModelosML permet que el teu alumnat ensenyi un ordinador a reconèixer textos, imatges, sons o nombres de sensors. Ho fa en quatre passos:

1. Reunir exemples de cada **classe**: «gat» i «gos», «salutació» i «comiat», «sí» i «no»...
2. **Entrenar** un model amb aquests exemples.
3. **Provar-lo** amb exemples nous.
4. **Emportar-se'l** a TurboWarp, App Inventor, una placa ESP32 o Arduino, Python o una pàgina web.

Tot passa al servidor del centre: les fotos i les veus de l'alumnat no en surten.

Aquest manual explica què pot fer el docent. Per veure-ho tot d'un cop d'ull hi ha la [guia visual](visual-guide.md), amb captures de totes les pantalles. Per a l'alumnat hi ha una [guia curta](student-guide.md) que pots repartir, i a [activitats](activities/README.md) tens vint-i-dues activitats d'aula preparades.

## Índex

1. [Entrar](#1-entrar)
2. [Grups i projectes](#2-grups-i-projectes)
3. [El que fa l'alumnat](#3-el-que-fa-lalumnat)
4. [Seguir la feina de la classe](#4-seguir-la-feina-de-la-classe)
5. [Consells per a l'aula](#5-consells-per-a-laula)
6. [Preguntes freqüents](#6-preguntes-freqüents)

---

## 1. Entrar

Obre al navegador l'adreça que et doni qui administra la plataforma, per exemple `https://aula-ml.local`. A la portada, l'alumnat entra al seu projecte. Tu prem **Accés per a docents** a baix i entra amb el teu usuari i la teva contrasenya: el compte te'l crea qui administra la plataforma.

![Portada](../img/guia/ca/01-portada.webp)

![Accés per a docents](../img/guia/ca/70-acceso-docentes.webp)

- La primera vegada, canvia la contrasenya amb **Canviar la meva contrasenya**.
- Després de 5 intents fallits en 10 minuts, el compte es bloqueja una estona.
- L'idioma (castellà, català, èuscar, gallec, anglès, alemany, francès, italià o portuguès), el tema (clar, fosc o com el sistema) i els colors (monocrom o en color) es canvien a baix a la dreta. El que hi triïs es desa només en aquell navegador.
- Amb **El meu perfil** tries l'idioma i l'estil per defecte per a les teves sessions i per a l'alumnat dels teus grups (si algú en tria un altre al peu, es fa servir el seu).
- Al peu hi ha també «Quant a EntrenaModelosML» i els «Termes d'ús i privacitat», que convé llegir amb la classe.

![Estil «En color»: cada pas del projecte té el seu color](../img/guia/ca/06-estilo-color.webp)

## 2. Grups i projectes

### Grups

Un grup és una classe: «2n ESO B», «Robòtica 4t»... Crea'l escrivint el nom a **Grups** i prement **+**. En triar un grup veuràs els seus projectes i el seu **codi**.

![Grups i projectes](../img/guia/ca/71-mis-grupos.webp)

- **El codi del grup** (per exemple, `WNGBBKQL`) serveix perquè l'alumnat creï els seus propis projectes des de la portada (*Crear un projecte nou*). Si es difon fora de la classe, genera'n un altre amb el botó de les fletxes: l'anterior deixa de valer.
- **Tancar el grup**: el botó del costat fa que el codi deixi de crear projectes, per exemple quan ja hi són tots. Els projectes que hi ha continuen funcionant i es pot tornar a obrir.
- Si prefereixes crear tu tots els projectes, no donis el codi. Qui administra la plataforma fins i tot pot treure aquest formulari de la portada.

### Projectes

Cada projecte té un **nom**, un **tipus** (textos, imatges, sons o nombres) i una **contrasenya** de com a mínim 8 caràcters. L'alumnat entra amb el nom i la contrasenya, sense compte personal ni correu electrònic.

- **Un projecte per persona** si cada alumne fa el seu.
- **Un projecte per equip** si treballen en grup: tots entren amb la mateixa contrasenya alhora i veuen els canvis dels altres.

Per crear un projecte, omple **Projecte nou** i prem el botó de crear. Les **instruccions** són opcionals. S'escriuen en Markdown (títols amb `##`, llistes amb `1.` o `-`, **negreta** amb `**`) i la pestanya **Vista prèvia** mostra com quedaran. L'alumnat les veu en una finestra en entrar i després amb el botó **Instruccions**.

![Nou projecte amb instruccions](../img/guia/ca/72-nuevo-proyecto.webp)

El nom de cada projecte és un enllaç: en prémer-lo l'obres i veus el mateix que l'alumnat. Les icones de cada fila són aquestes. En deixar el ratolí sobre una icona n'apareix el nom:

| Icona | Què fa |
| --- | --- |
| Document | Veure o escriure les instruccions |
| Llapis | Canviar el nom |
| Clau | Canviar la contrasenya. Tanca les sessions obertes: útil si algú de fora la coneix |
| Disc | Canviar la quota d'espai d'aquell projecte (per defecte, la general del centre) |
| Carpeta amb fletxa | Moure el projecte a un altre grup (apareix si n'hi ha més d'un al centre). Conserva les dades, els models i la contrasenya |
| Caixa | Arxivar: el projecte queda només de lectura i ningú hi pot entrar. Es pot restaurar |
| Paperera | Esborrar del tot (només apareix en els projectes arxivats) |

A la llista hi ha un cercador i es pot triar quants projectes es veuen per pàgina.

**Importar un projecte des d'un .zip** (a baix, al grup) crea un projecte amb els exemples d'un .zip: cada carpeta del .zip és una classe. Serveix per repartir un conjunt de dades preparat o per recuperar un projecte exportat un altre curs. L'alumnat i el docent poden **exportar** un projecte a .zip des de la seva pàgina de dades.

![Importar un projecte des d'un .zip](../img/guia/ca/73-importar-proyecto.webp)

## 3. El que fa l'alumnat

En obrir un projecte veus el mateix que el teu alumnat. Els quatre passos són a dalt.

### Pas 1: Dades

![Classes i exemples d'imatges](../img/guia/ca/11-datos-imagen.webp)

- **Classes:** es creen a l'esquerra, se'ls canvia el nom amb el llapis i s'ordenen amb les fletxes. En calen com a mínim dues, amb dos exemples o més cadascuna.
- **Exemples d'imatges:** es pugen fitxers, s'arrosseguen a la pàgina o es fan fotos amb la **Càmera**. Amb **Ràfega**, es fan 4 fotos per segon mentre es manté premut.

  ![Càmera](../img/guia/ca/13-camara.webp)

- **Exemples de sons:** fitxers o el **Micròfon**. Cada segon gravat és un exemple. Amb **Gravar paraules**, o marcant **Desar cada paraula de la gravació com un exemple** abans de pujar un fitxer, cada exemple és una paraula sencera: cal deixar un segon de silenci entre una i l'altra. Convé tenir una classe «fons» amb silenci i soroll de l'aula.

  ![Classes i exemples de sons](../img/guia/ca/14-datos-sonido.webp)

- **Exemples de textos:** s'escriuen o s'enganxen frases, una per línia, o es pugen fitxers `.txt`.

  ![Classes i exemples de textos](../img/guia/ca/16-datos-texto.webp)

- **Exemples de nombres** (projectes de tipus *Nombres (sensors)*): cada exemple és una fila de mesures, per exemple d'un acceleròmetre. S'escriuen o s'enganxen, una fila per línia (separades per comes, punt i coma o espais; amb punt i coma, la coma és decimal), o es pugen fitxers `.csv`. La primera fila fixa quants nombres té cada fila; si el `.csv` porta una capçalera, dona nom a les columnes. Els noms es canvien amb el llapis del costat de **Columnes**.

  ![Classes i files de nombres](../img/guia/ca/17-datos-numeros.webp)

  Si el `.csv` té una columna `clase`, **Importar** reparteix cada fila a la seva classe. Amb plaques micro:bit V2, el botó **Registrar amb micro:bit** (experimental) prepara el programa que mesura i crea aquest fitxer: vegeu [Registrar dades amb micro:bit V2](microbit.md). **Registrar amb CyberPi** (experimental) fa el mateix amb la placa de Makeblock i els seus mòduls: vegeu [Registrar dades amb CyberPi](cyberpi.md). **Registrar amb el kit d'Arduino** (experimental) és per a l'Arduino UNO R4 WiFi amb els mòduls del kit escolar: vegeu [Kit d'Arduino](arduino-kit.md). **Registrar amb el kit de micro:bit** (experimental) barreja els mòduls del seu kit amb els sensors de la placa: vegeu [Kit de micro:bit](microbit-kit.md).

- **Moure i esborrar:** es marquen exemples i es mouen a una altra classe o s'envien a la **Paperera**. Des de la paperera es poden restaurar o esborrar del tot.

  ![Paperera del projecte](../img/guia/ca/19-papelera.webp)

- **Duplicats:** la plataforma descarta els exemples repetits.
- **Privacitat:** les fotos es desen sense dades d'ubicació ni de càmera.
- A dalt es veu l'**espai usat** del projecte i la seva quota.

### Pas 2: Generar el model

![Generar el model](../img/guia/ca/30-generar-modelo.webp)

- L'alumnat tria un **algorisme**. Els de *Per començar* funcionen bé amb pocs exemples; els *Avançats* serveixen per experimentar o per a les plaques. Cadascun explica com aprèn a **Com aprèn?** i a la finestra **Saber-ne més...**

  ![Com aprèn?, desplegat](../img/guia/ca/31-como-aprende.webp)

- **Mostrar les opcions avançades** ensenya més paràmetres: èpoques, augment de dades, exemples reservats per validar... **Valors per defecte** els torna al que es recomana.

  ![Opcions avançades d'una xarxa convolucional](../img/guia/ca/33-opciones-avanzadas.webp)

- Abans d'entrenar es veu quant trigarà i quan començarà, segons la cua del servidor.
- Mentre entrena es veu el progrés. Es pot **pausar**, **reprendre** o **cancel·lar**. Si el servidor es reinicia, l'entrenament continua sol després.

  ![Entrenant](../img/guia/ca/34-entrenando.webp)

- Cada entrenament crea un model a **Models del projecte**. Les icones de cada fila permeten veure'n la fitxa, provar-lo, descarregar-lo, canviar-li el nom o esborrar-lo.

  ![Models del projecte](../img/guia/ca/36-modelos.webp)

- La **fitxa** diu fins a quin punt l'encerta, mesurat amb exemples que el model no va veure en aprendre. Mostra també els encerts per classe i la **matriu de confusió**, que diu quines classes confon. És un bon punt de partida per parlar a classe de per què s'equivoca.

  ![Fitxa del model](../img/guia/ca/40-ficha-modelo.webp)

- En els projectes de nombres, la fitxa de l'**arbre de decisió** dibuixa l'arbre: les preguntes que fa a cada fila fins a arribar a una classe. Els arbres i els boscos mostren també la **importància de cada columna**, quant l'ha fet servir el model per decidir. És la manera més directa de veure per dins com decideix un model (vegeu l'[activitat 4](activities/04-movement-sensors.md)).

  ![Arbre de decisió a la fitxa](../img/guia/ca/41-ficha-arbol.webp)

#### Com decideix el model

La fitxa dibuixa el model per dins. En els de nombres surt sol; en els altres, prem **Dibuixa el model**.

| Dibuix | Models | Què cal mirar |
| --- | --- | --- |
| **Arbre** | Arbre de decisió | Quina pregunta fa primer i on es barregen les classes |
| **Bosc** | Bosc aleatori | En quins arbres no hi ha acord. Prem-ne un per veure'l en gran |
| **Xarxa neuronal** | Xarxa petita | Quines mesures pesen més. La línia discontínua resta |
| **Mapa de zones** | Tots els de nombres | Quines files són a prop d'una frontera |
| **Paraules** | Bayes i regressió | Si hi ha paraules que no haurien d'importar |
| **So mitjà** | Tots els de so | Si les classes es distingeixen a la vista |
| **Com està fet** | Tots | Què entra, en què es converteix, com decideix i què respon. Si hi ha una xarxa, les seves capes |

- **Com està fet** ensenya les xifres del model (pesos, capes, exemples desats). Els dibuixos de les seves targetes són inventats. Si el model no es pot llegir, per exemple perquè se'n va treure l'algorisme, surt el model teòric, sense xifres.
- **Segueix el camí d'una fila** assenyala per on passa i explica cada pas.
- **Més detall** afegeix percentatges, pesos i el compte d'una neurona, per a Batxillerat.
- **Descarrega el dibuix** dona un fitxer SVG per a un informe o una presentació. No perd qualitat en ampliar-lo.
- Els punts són files del projecte que ja hi eren en entrenar. Si les esborres després, deixen de sortir.

![Xarxa neuronal amb el compte d'una neurona](../img/guia/ca/43-red-neuronal.webp)

![Mapa de zones d'un arbre](../img/guia/ca/44-mapa-zonas.webp)

![Com està fet un model d'imatges](../img/guia/ca/48-como-esta-hecho.webp)

Els altres dibuixos són a la [guia visual](visual-guide.md#com-decideix-el-model).

A **Proves**, el botó **Per què?** de cada resultat segueix el camí d'aquella fila. Amb text, so o fotos, ensenya quina paraula, moment o part decideix. Serveix per descobrir trampes, com un model que mira el fons de la foto. Res d'això no es desa al servidor.

![Per què?, amb una foto](../img/guia/ca/56-porque-imagen.webp)

### Pas 3: Proves

Aquí es comprova el model amb exemples nous: fitxers, la càmera (foto a foto o en viu), el micròfon (un segon o en continu) o frases escrites, que també es poden provar mentre s'escriu. El que es prova no es desa al projecte.

![Proves amb una imatge](../img/guia/ca/51-pruebas-imagen.webp)

![Proves amb text](../img/guia/ca/50-pruebas-texto.webp)

En els projectes de nombres s'escriuen files noves (amb diverses línies se'n prova cada una) o es puja un `.csv`. Si el `.csv` té una columna «clase», com el que desa una micro:bit, es compten els encerts de cada classe i es mostren les files que falla.

![Proves amb files de nombres](../img/guia/ca/57-pruebas-csv.webp)

Amb **Comparar amb un altre model** es proven dos models amb les mateixes entrades, per exemple dos algorismes, o el mateix abans i després d'afegir exemples.

![Comparar dos models](../img/guia/ca/54-comparar-modelos.webp)

Fixa't en el percentatge, no només en la classe guanyadora. Si el model l'encerta però amb poca seguretat (per exemple, un 44 %), pregunta a la classe per què: hi ha entre els exemples fotos semblants a aquesta, amb la mateixa llum i el mateix enquadrament?

### Pas 4: Baixades

El model funciona fora de la plataforma i sense connexió.

![Baixades](../img/guia/ca/60-descargas.webp)

| Destinació | Per a què |
| --- | --- |
| TurboWarp | Extensió amb blocs («classe reconeguda», «confiança»...) i un projecte d'exemple |
| App Inventor | Extensió `.aix` i una app d'exemple `.aia` per al mòbil |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Projecte d'Arduino per carregar a la placa (només els models que hi caben; per exemple, MobileNet 96 per a imatges) |
| MicroPython | Mòdul de Python per a ESP32 o Raspberry Pi Pico amb MicroPython, que es carrega amb Thonny (nombres, i text amb *recompte de paraules* o *paraules importants*) |
| micro:bit V2, CyberPi i kits escolars | Experimentals. Programa per a la placa amb el model a dins. Surten si l'administració n'ha instal·lat el mòdul: vegeu [micro:bit V2](microbit.md), [CyberPi](cyberpi.md), [kit d'Arduino](arduino-kit.md) i [kit de micro:bit](microbit-kit.md) |
| Llibreria Python 3 | Per a un programa a l'ordinador o en una Raspberry Pi |
| Pàgina web (HTML) | Una pàgina que s'obre amb doble clic i prova el model amb la càmera, el micròfon o el teclat |

Cada destinació té un botó **Instruccions** amb els passos per fer-la servir. Les baixades porten un `LEEME.md` amb un resum tècnic del model.

![Instruccions de TurboWarp](../img/guia/ca/61-descargas-instrucciones.webp)

## 4. Seguir la feina de la classe

**Tauler** (a dalt) resumeix els teus grups. S'actualitza sol:

- la cua d'entrenaments dels teus projectes, amb pausar, reprendre i cancel·lar;
- els projectes amb alumnat connectat ara i l'activitat recent;
- els projectes sense activitat en 14 dies i els que més ocupen.

![Tauler de seguiment](../img/guia/ca/78-panel-docente.webp)

Des d'**Els meus grups** pots obrir qualsevol projecte per ajudar o revisar. Veus els models amb les seves fitxes i qui els va entrenar (*docent* o *alumnat*).

![Un projecte obert pel docent](../img/guia/ca/79-proyecto-docente.webp)

### Si ets director o directora del centre

Quan el servidor dona servei a diversos centres, cada centre té un compte de direcció. Amb aquest compte veus a més **El meu centre** al menú:

- **Comptes i projectes**: dones d'alta els docents del centre, els restableixes la contrasenya o en desactives el compte, i veus tots els projectes del centre.
- **Mòduls i exportadors**: pots deshabilitar al teu centre algorismes o baixades que no vulgueu fer servir (per exemple, els experimentals). Instal·lar-los o treure'ls és cosa de qui administra el servidor.
- **Caducitat i quotes**: quants dies sense ús esperen els projectes abans d'arxivar-se i esborrar-se, i quant espai fa servir el centre.
- **Còpies del centre**: una còpia amb les dades del centre per descarregar-la i guardar-la.
- **Auditoria**: qui ha fet què i quan al teu centre.

El **Tauler** i **Els meus grups** t'ensenyen tot el centre. Ningú d'un altre centre no veu res del teu, ni tu del seu. L'alumnat entra igual que sempre; dos centres poden tenir projectes amb el mateix nom.

![El meu centre, vista de la direcció](../img/guia/ca/81-centro-cuentas.webp)

## 5. Consells per a l'aula

- **Comença per textos.** S'entrena en segons i s'entén de seguida què és un exemple. Després, imatges; els sons són el més difícil.
- **Poques classes i ben diferents** al principi: 2 o 3. Després, afegir una classe semblant a una altra és un bon experiment.
- **Varietat abans que quantitat.** Vint fotos amb fons, llums i angles diferents valen més que cent d'iguals. El mateix amb veus i frases.
- **Una classe «res» o «fons».** Per a la càmera (la taula buida) i el micròfon (silenci i soroll de l'aula), perquè el model sàpiga quan no hi ha res per reconèixer.
- **Provar amb el que no s'ha vist.** A *Proves*, fes servir sempre exemples nous o d'una altra persona. La fitxa ja mesura amb exemples reservats, però veure la fallada en directe ensenya més.
- **Parleu dels biaixos.** Si totes les fotos de «gat» són d'un gat negre, què passa amb un gat blanc? Si només una persona grava les ordres de veu, funciona amb una altra?
- **La cua és compartida.** Amb 30 projectes entrenant alhora, cadascun espera el seu torn. L'estimació de temps ja ho té en compte. Per a moltes imatges, «k veïns» és gairebé instantani si abans s'ha entrenat amb MobileNet.
- **Privacitat.** Evita fotos de cares de l'alumnat si no són necessàries. Arxiva o esborra els projectes en acabar el curs; la plataforma ho pot fer sola si qui l'administra activa la caducitat.

## 6. Preguntes freqüents

**L'alumnat no recorda la contrasenya del projecte.** Canvia-la amb la icona de la clau i dona-la-hi de nou.

**La càmera o el micròfon no funcionen.** L'adreça ha de començar per `https://`. El navegador demana permís la primera vegada: si es va denegar, es canvia al cadenat de la barra d'adreces.

**Un entrenament porta molta estona «en cua».** Mira la cua al **Tauler**: hi ha altres projectes davant. Si no avança res, avisa qui administra el servidor.

**«Per entrenar calen com a mínim dues classes amb 2 exemples».** Una classe buida o amb un sol exemple no compta.

**El model encerta molt a la fitxa però falla a Proves.** Sol ser falta de varietat: els exemples de prova són diferents dels d'entrenament (una altra llum, un altre fons, una altra veu). Afegeix exemples així i torna a entrenar.

**No apareix la baixada per a la placa.** Aquell algorisme no hi cap, o el mòdul d'aquella placa no està instal·lat. Per a les plaques ESP32, entrena imatges amb *MobileNet 96 px* o amb la *xarxa convolucional petita*, i sons amb el *reconeixedor de sons (espectrograma)* o l'*empremta del so*. L'Arduino UNO R4 admet els models de nombres i els de text amb *recompte de paraules* o *paraules importants*. Les plaques de l'aula (micro:bit V2 i els kits) tenen el seu propi algorisme.

**«No queda espai al projecte».** Buida la paperera del projecte o esborra models que no facis servir. També pots pujar-ne la quota amb la icona del disc.

**Es pot fer servir a casa?** Només si el servidor està obert a internet. Ho decideix el centre (vegeu [la instal·lació](installation.md#obrir-la-plataforma-fora-del-centre-nat-i-https)).
