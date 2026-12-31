# Registrar dades amb micro:bit V2 (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../microbit.md), val l'original.

Una micro:bit V2 pot mesurar amb els seus sensors i crear les files d'un projecte de **Nombres (sensors)**. La plataforma prepara el programa de la placa i tu el carregues amb [MakeCode](https://makecode.microbit.org). No cal programar.

![Finestra «Registrar amb micro:bit»](../img/guia/ca/21-microbit-una-placa.webp)

## Amb una placa

1. Crea les classes del projecte (per exemple, *Quiet*, *Caminant* i *Saltant*). El programa les porta a dins: si després les canvies, torna a descarregar-lo.
2. Prem la icona de la placa, **Registrar amb micro:bit**, tria els sensors i prem **Descarregar programa**.
3. A makecode.microbit.org, prem **Importa**, **Importa un fitxer** i tria el fitxer `.mkcd`. Després carrega el programa a la placa amb **Baixar**.
4. A la placa:

   | Botó | Què fa |
   | --- | --- |
   | **B** | Canvia de classe. La pantalla en mostra el número |
   | **A** | Grava 10 files, una per segon. Si ja està gravant, s'atura |
   | **A+B**, dues vegades seguides | Esborra tot el que hi ha desat. La primera vegada mostra «?» |

   El LED de la cantonada parpelleja amb cada fila. La marca de vist indica que ha acabat, i la calavera, que la memòria és plena.
5. Desconnecta la placa i torna a connectar-la. A la unitat **MICROBIT**, obre **MY_DATA.HTM** i descarrega el CSV.
6. Al projecte, prem **Importar** i tria el CSV. Cada fila va a la seva classe.

**Descarrega el CSV abans de carregar un altre programa:** en carregar un programa s'esborren les dades desades.

## Amb dues plaques

Una placa mesura i l'altra, connectada a l'ordinador, desa. La que mesura pot anar a la roba o en un objecte, i els seus botons queden lliures per fer-los servir com a sensors.

1. Tria **Dues plaques** i un grup de ràdio diferent per a cada parella de la classe.
2. Descarrega els dos programes i carrega cadascun a la seva placa.
3. Grava amb els botons de la placa que desa. Una creu a la seva pantalla indica que no arriba res de l'altra.
4. Descarrega el CSV de la placa que desa, com en el cas anterior. Les files també surten per USB: a MakeCode, **Mostra les dades del dispositiu** i el botó de desar el text en brut. Aquest fitxer `.txt` també es pot importar.

![Registrar amb dues micro:bit per ràdio](../img/guia/ca/22-microbit-dos-placas.webp)

## Què mesura cada sensor

Cada fila resumeix un segon amb 50 lectures, en nombres enters.

| Sensor | Columnes |
| --- | --- |
| Acceleròmetre | Per a cada eix: mitjana, variació, mínim i màxim (`media_x`, `var_x`, `min_x`, `max_x`...). I la força total: `fuerza_media` i `fuerza_var`. En mil·lèsimes de g: la placa quieta marca uns 1000 de força |
| Micròfon | `sonido_media` i `sonido_max` (volum, de 0 a 255) i `golpes` (vegades que el volum puja de cop). No reconeix paraules: per a això hi ha la [paraula d'activació](#la-paraula-dactivació) |
| Llum | `luz` (de 0 a 255), mesurada amb la pantalla. Només nota la llum forta: amb la llum normal d'una habitació pot marcar 0 |
| Temperatura | `temperatura` del processador, en °C. Sol ser una mica més alta que la de l'aire |
| Brúixola | `campo_x`, `campo_y` i `campo_z` (camp magnètic, en µT). La placa pot demanar que la calibris: inclina-la fins a omplir la pantalla |
| Botons | `boton_a` i `boton_b`: 1 si s'han premut durant aquell segon |
| Logotip | `logo`: 1 si s'ha tocat durant aquell segon |

## Entrenar un model per a la placa

L'algorisme **Arbre per a micro:bit V2** és un mòdul experimental a part: l'administrador l'instal·la amb el seu `.zip` a *Administració > Mòduls*. Després apareix a **2. Generar el model** dels projectes de nombres.

- **Un arbre** es dibuixa a la fitxa i es pot llegir. **Un bosc petit** ajunta 10 arbres que voten i sol encertar més amb gestos.
- El model fa servir nombres enters, com la placa, perquè totes dues responguin el mateix.

Abans d'aprendre comprova les files, i a la fitxa del model deixa escrit el resultat, a **Comprovacions**:

| Què mira | Avisa | No continua |
| --- | --- | --- |
| Mida | Més de 45 KB | Més de 100 KB (el programa buit deixa lliures uns 173 KB) |
| Files per classe | Menys de 20, o una classe amb més del triple que una altra | Menys de 5 |
| Columnes | Més de 18, o alguna que no canvia mai | Si no són les d'una micro:bit |
| Valors | | Amb decimals o impossibles per al sensor |
| Lloc | Si el model es basa en la llum, la temperatura o la brúixola i hi ha altres sensors | |

La mida és una estimació, ajustada amb el compilador oficial. El model es pot fer servir a **Proves** i descarregar també per a TurboWarp, App Inventor, Python i HTML.

## Portar el model a la placa

L'exportador **micro:bit V2 (MakeCode)** és un altre mòdul experimental: l'administrador l'instal·la amb el seu `.zip` a *Administració > Mòduls*. Només apareix en els models de l'algorisme anterior.

1. A **4. Baixades**, tria el model i descarrega **micro:bit V2 (MakeCode)**.
2. A makecode.microbit.org, prem **Importa**, **Importa un fitxer** i tria el `.mkcd`. Connecta la placa i prem **Baixar**.
3. Fes servir la placa com en gravar les files. La pantalla mostra el número de la classe, o «?» si el model no n'està segur.

![El projecte obert a MakeCode](../img/microbit-makecode.png)

La placa mesura un segon, decideix i torna a mesurar, sense ordinador ni internet. Els blocs són al grup **El meu model**:

| Bloc | Per a què serveix |
| --- | --- |
| **en començar** una classe | Fer alguna cosa quan la placa comença a reconèixer-la |
| **en acabar** una classe | Fer alguna cosa quan deixa de reconèixer-la. Dona la **durada** en mil·lisegons |
| **es detecta** una classe | Fer-lo servir dins d'un «si» |
| **classe reconeguda** i **vots** | Mostrar-los, enviar-los per ràdio o desar-los |
| **seguretat mínima** | Amb menys vots, la resposta és **no ho sé**. Comença en 60 de 100 |
| **canviar de classe després de 2 mesures iguals** | Evitar canvis per un segon solt. La placa triga més a respondre |
| **escriure cada mesura per USB** | Veure la classe, la seguretat i les columnes, i comparar la resposta amb la de **Proves** |

- «No ho sé» apareix quan els vots estan repartits. Davant d'una cosa que no ha vist mai, el model es pot equivocar amb molta seguretat: grava també una classe amb altres coses.
- Si tornes a entrenar, descarrega una altra vegada el projecte. Els blocs que hi hagis afegit no es copien al nou.
- Si el model fa servir el micròfon, la placa se sent a si mateixa quan el programa fa sonar alguna cosa.

### La paraula d'activació

En descarregar **micro:bit V2 (MakeCode)** pots triar la **paraula d'activació** «música», en castellà. El projecte porta llavors el bloc **en sentir «música»**, al grup **Paraula**. Funciona alhora que el teu model i sense internet.

- La paraula ja ve entrenada i no es pot canviar per una altra. Per fer servir les vostres, vegeu [Les vostres pròpies paraules](#les-vostres-pròpies-paraules).
- **No sempre l'encerta.** En la prova amb una placa va sentir 18 de 20. Amb enregistraments d'altres veus en va sentir entre 80 i 85 de cada 100, i va creure sentir-la al voltant d'una vegada per hora de parla. No la facis servir per a res important.
- Si no la sent, baixa la seguretat mínima o acosta't a la placa. Si s'activa sola, apuja-la a 80.
- La placa escolta tot el temps, però no desa ni envia el so.
- Fa servir prop d'un terç del processador i uns 50 KB. La primera baixada triga més, perquè MakeCode ha de compilar aquesta part per internet.
- Al simulador el bloc no fa res: cal provar-lo a la placa.

La xarxa es va entrenar amb [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/), de MLCommons (CC-BY 4.0).

### Les vostres pròpies paraules

La placa pot escoltar **d'una a tres paraules gravades pel grup**. Calen dos mòduls experimentals més, que l'administrador instal·la a *Administració > Mòduls*: **Paraules per a micro:bit V2** (`audio_palabras`) i **Paraules a la micro:bit V2 (MakeCode)** (`microbit_palabras`). El primer necessita TensorFlow, com els altres algorismes amb xarxes.

1. Crea un projecte de **sons** amb una classe per paraula i una altra que es digui **Altres paraules**.
2. A la classe de la paraula, obre el **Micròfon** i prem **Gravar paraules**. Digues-la diverses vegades, amb un segon de silenci entre una i l'altra. Cada vegada serà un exemple. Si ja tens un enregistrament llarg, marca **Desar cada paraula de la gravació com un exemple** abans de pujar-lo.
3. A **Altres paraules**, grava amb **Gravar** xerrada, altres paraules i el soroll de l'aula: mig minut o més.
4. Entrena amb **Paraules per a micro:bit V2** i llegeix els avisos de la fitxa.
5. A **4. Baixades**, descarrega **Paraules a la micro:bit V2 (MakeCode)** i importa-ho a MakeCode com els altres.

Què fa que funcioni:

- **Paraules de tres síl·labes o més**, que no s'assemblin entre elles.
- **Que gravi qui farà servir la placa**, com a mínim 3 vegades. Les veus que no van gravar es reconeixen molt pitjor.
- **24 enregistraments o més** de cada paraula, canviant una mica la distància i el volum.

| Bloc | Per a què serveix |
| --- | --- |
| **en sentir** una paraula | Fer alguna cosa quan la placa la reconeix |
| **seguretat mínima** | Comença en 70 de 100. Apuja-la si salta sola i baixa-la si no sent la paraula |
| **seguretat de** una paraula **ara** | Veure com canvia mentre parles |

Per mesurar com va a la teva placa, fes que «en sentir» sumi un a una variable i mostri el nombre. Digues la paraula 20 vegades i mira quantes en compta. Després deixa la placa 10 minuts en una conversa sense dir-la: tot el que compti són falses alarmes.

La xarxa de partida i les paraules de comparació són en castellà. Amb paraules en altres idiomes hi pot haver més falses alarmes.

Hi ha [cinc activitats preparades](activities/microbit/README.md), adaptades de les de CreateAI, amb el seu programa a punt per enganxar.

## Consells

- Tria només els sensors que calguin. Amb menys columnes hi caben més files i el model és més fàcil d'entendre.
- Fes servir sempre els mateixos sensors en un projecte: totes les files han de tenir les mateixes columnes.
- La plataforma descarta les files repetides. Amb sensors que canvien poc, com la temperatura sola, en quedaran poques.
- Grava cada classe diverses vegades, amb persones diferents i la placa col·locada igual.
- La micro:bit V1 no serveix: no té registre de dades, micròfon ni logotip tàctil.

## Un CSV propi amb columna «clase»

**Importar** accepta qualsevol CSV amb capçalera i una columna que es digui `clase` (o `class`, `classe`, `Klasse`, `klasea`, `etiqueta` o `label`) en la posició que sigui. Les classes que no existeixin es creen.
