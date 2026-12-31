# Kit de micro:bit V2 (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../kit-microbit.md), val l'original.

La micro:bit V2, amb la seva placa d'expansió i els mòduls del kit escolar, pot mesurar i crear les files d'un projecte de **Nombres (sensors)**. No cal programar. Es poden barrejar els mòduls del kit amb els sensors que ja porta la placa.

![Finestra «Registrar amb el kit de micro:bit»](../img/guia/ca/26-kit-microbit.webp)

Necessites un ordinador amb Chrome o Edge, un cable USB de dades i les piles de la placa d'expansió. Si només faràs servir els sensors de la mateixa placa, també serveix [Registrar amb micro:bit](microbit.md).

Hi ha [cinc activitats preparades](activities/kit-microbit/README.md) per a ESO i Batxillerat.

## Registrar les dades

1. Crea les classes del projecte. El programa les porta a dins: si després les canvies, torna a descarregar-lo.
2. Prem la icona de la placa amb «+kit», **Registrar amb el kit de micro:bit**, marca els mòduls i els sensors, i descarrega el `.zip`. Descomprimeix-lo.
3. Obre `conexiones.html` i connecta cada mòdul com diu la taula, amb la placa d'expansió apagada i sense el cable USB. Es pot imprimir.
4. Encén la placa d'expansió amb les seves piles.
5. A [makecode.microbit.org](https://makecode.microbit.org), prem **Importa > Importa un fitxer**, tria el `.mkcd` i baixa'l a la placa. Després **tanca aquella pestanya**: si continua oberta, es queda amb les dades del cable.
6. Obre `lector.html` amb doble clic i prem **Connectar**. Fes servir cada sensor i mira si canvia a la gràfica.
7. Tria la classe i grava. Cada enregistrament són 10 files, una per segon. Es pot fer des de la pàgina o amb els botons:

   | Botó | Què fa |
   | --- | --- |
   | **B** | Canvia de classe. La pantalla n'ensenya el número |
   | **A** | Grava 10 files. Si el prems una altra vegada, s'atura |
   | **A+B**, dues vegades seguides | Esborra el que hi ha desat a la placa |

8. Prem **Desar CSV**. Al projecte, prem **Importar** i tria aquest fitxer. Cada fila va a la seva classe.

## Mesurar lluny de l'ordinador

Amb les piles n'hi ha prou. Les files es desen a la placa i hi continuen encara que s'apagui. En tornar, connecta el cable i obre `lector.html`: apareixen soles. També són al fitxer `MY_DATA.HTM` de la unitat MICROBIT.

- La finestra de baixada diu quantes files hi caben, més o menys: unes 1.900 amb nou columnes.
- **Carregar un altre programa a la placa esborra les files.** Desa-les abans.

## On va cada mòdul

Amb la pantalla encesa, la micro:bit deixa lliures tres pins analògics (P0, P1 i P2) i cinc de digitals (P16, P15, P14, P13 i P8). El programa els reparteix per ordre. Si no hi caben tots, la finestra ho diu.

- El senyal va al pin de la taula, **VCC a 3V3** i **GND a GND**. No facis servir 5 V: pot espatllar la micro:bit.
- **Posa les piles** també quan la placa estigui connectada per USB. En les proves, els mòduls només mesuraven bé amb elles.
- Fes servir la mateixa alimentació en gravar i en reconèixer.

## Què mesura cada mòdul

Cada fila resumeix un segon, amb 50 lectures (10 en els ultrasons).

| Mòdul | Pins | Columnes |
| --- | --- | --- |
| Joystick (sense el seu botó) | 2 analògics | Per a cada eix: mitjana, variació, mínim i màxim (`joystick_x_media`...) |
| Humitat de la terra, llum LDR, temperatura NTC, llum ambient, ultraviolada, nivell d'aigua, vapor, potenciòmetre | 1 analògic | `_media` i `_var`, de 0 a 1023 (`tierra_media`, `ldr_var`...) |
| Vibració i força | 1 analògic | `_media`, `_var` i `_max`, de 0 a 1023 (`vibracion_max`, `apriete_media`...) |
| Ultrasons | 2 digitals | `eco_media`, `eco_min` i `eco_max`, en centímetres, i `eco_cambio`: negatiu si alguna cosa s'acosta. Sense eco, 400 |
| Reed, barrera, tàctil, Hall, segueix-línies, obstacle, presència, final de cursa | 1 digital | `_si`: tant per cent del segon amb senyal. `_cambios`: quantes vegades ha canviat |

Els sensors de la placa donen les mateixes columnes que a [Registrar amb micro:bit](microbit.md).

- **La placa no sap si un mòdul està connectat.** Un pin solt dona nombres que ballen. Comprova'ls a la gràfica abans de gravar.
- **En alguns mòduls de sí o no el senyal va al revés** (100 quan no passa res). Al model tant li fa.
- **Un mòdul de sí o no, sol, no necessita un model:** n'hi ha prou amb un «si... aleshores». Fes-lo servir amb altres sensors.
- **Hi falten expressament** la temperatura LM35 i el gas MQ-2, que demanen més de 3,3 V, la flama, per seguretat, i el micròfon del kit, perquè el de la placa és millor.

## Reconèixer sons

**Micròfon, per tons (greu o agut)** és entre els sensors de la mateixa placa i no gasta pins. Cada segon mesura quina part del que sona és greu i quina part és aguda. No grava ni desa el so: a la placa i al CSV només queden aquests nombres, de 0 a 100.

| Columnes | Què diuen |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Tant per cent del so a cada zona. Els talls són a prop de 400, 750, 1400, 2200 i 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Força mitjana, màxima i variació, en decibels de la placa (no són els d'un sonòmetre) |
| `tonos_sonando` | Tant per cent del segon que sona gairebé tan fort com el màxim: poc en una palmada, molt en un xiulet llarg |

Perquè funcioni bé:

- **Tria sons diferents entre si**, com palmada, xiulet, veu i silenci. Per a paraules hi ha [les paraules pròpies](microbit.md#les-vostres-pròpies-paraules), que són un altre tipus de projecte.
- **Repeteix el so durant tot l'enregistrament.** Són 10 files, una per segon: fes una palmada o més a cada segon.
- **Grava 30 files o més per classe**, a prop i lluny, i amb més d'una persona.
- **Afegeix una classe «soroll de classe»** amb el que se sent normalment: cadires, passos i gent parlant. Sense ella, la placa confon el soroll amb algun dels sons.
- **La resposta arriba entre un i dos segons després.** Un so molt curt pot quedar partit entre dues mesures.
- **El simulador de MakeCode dona 0 en aquestes columnes.** Prova-ho a la placa.

## Portar el model a la placa

La placa mesura, decideix i mou les sortides del kit sola, sense ordinador ni internet. Calen dos mòduls experimentals, que instal·la l'administració a *Administració > Mòduls*: **Arbre per al kit de micro:bit** (`numeros_kit_microbit`) i **Kit de micro:bit V2** (`kit_microbit`).

1. A **2. Generar el model**, entrena amb **Arbre per al kit de micro:bit**. La fitxa diu quant ocupa a la placa i avisa dels problemes de les dades. Els altres algorismes fan servir decimals i no serveixen per a aquesta baixada.
2. A **4. Baixades**, descarrega **Kit escolar de micro:bit** i descomprimeix-lo.
3. Obre `conexiones.html`. Deixa els sensors als mateixos pins i afegeix-hi les sortides que vulguis.
4. Importa el `.mkcd` a MakeCode, baixa'l a la placa i encén les piles.
5. Prem el botó **A**: la placa prova les sortides una per una.

La pantalla ensenya el número de la classe, o «?» si la seguretat és menor del 60 %. Les tres primeres classes encenen a més el vermell, el groc i el verd del semàfor.

### Les sortides

Fan servir els pins que deixen lliures els sensors, així que canvien d'un projecte a un altre. La taula de `conexiones.html` diu quins són.

| Sortida | Pins | Corrent (cable vermell) | Bloc |
| --- | --- | --- | --- |
| Servo | Connectors S1 a S8 de la placa d'expansió | VIN | **moure servo** a uns graus |
| Semàfor | 3 | No en porta | **semàfor**: una llum |
| Tira de 30 leds | 1 | VIN | **tira**: encendre leds d'un color |
| Brunzidor passiu | 1 | 3V3 | **xiular**, i els blocs de música de MakeCode |

- Primer es reserva lloc per al semàfor, després per al brunzidor i al final per a la tira. Si una no hi cap, el seu bloc no apareix: fes servir menys sensors.
- **xiular** sona també a l'altaveu de la placa, encara que no hi hagi brunzidor.
- Si el model fa servir el micròfon, la placa sent els seus propis xiulets i el soroll del servo.

### Els blocs del model

A **El meu model** hi ha **en començar** i **en acabar** una classe, **es detecta**, **classe reconeguda**, **vots**, **mesura de** una columna, **seguretat mínima** i **canviar de classe després de 2 mesures iguals**. Per exemple, per obrir una porta: **en començar** «a prop», **moure servo** S8 a 90 graus.

### Comprovar que respon igual que la plataforma

![Pàgina que ensenya el que reconeix la placa](../img/guia/ca/65-placa-reconoce.webp)

1. Tanca la pestanya de MakeCode, obre el `lector.html` d'aquella baixada i connecta la placa. Veuràs la classe, els percentatges i les mesures.
2. Canvia el que mesuren els sensors durant un minut i desa el CSV. Porta la classe que ha triat la placa.
3. Puja'l a **3. Proves**: el total ha de ser del 100 %. Aquest percentatge diu que els dos comptes són iguals, no que el model encerti.

## Si alguna cosa falla

| Què passa | Què cal fer |
| --- | --- |
| La placa no contesta | Comprova que has carregat el programa del projecte i que has triat el seu port |
| No es pot obrir el port, o falten moltes línies | Tanca la pestanya de MakeCode i les altres pestanyes amb el lector |
| Un mòdul no canvia a la gràfica | Mira les piles de la placa d'expansió i els tres cables del mòdul |
| La pantalla ensenya una calavera | La memòria és plena: desa el CSV i esborra la placa |
| Falten línies | Prem **Llegir una altra vegada** |
| El servo o la tira no fan res amb el botó A | El seu cable vermell va a VIN, i les piles han d'estar enceses |
| La placa sempre respon el mateix | Comprova a la gràfica que les mesures canvien i que cada sensor és al seu pin |

## Què s'ha provat

El registre de dades, el programa amb el model i les sortides estan validats en una micro:bit real. Hi van mesurar bé la humitat de la terra, l'LDR, la vibració, la força, els ultrasons i el joystick. Amb el programa de prova anterior, el Reed no va donar senyal i l'NTC gairebé no va canviar: no està confirmat que ara vagin. Els altres mòduls estan sense provar un per un.

El micròfon per tons també està validat en una micro:bit real. A l'ordinador, amb enregistraments d'internet que el model no havia sentit, va encertar de mitjana unes 9 de cada 10 vegades entre quatre sons (cops o palmades, alarma o sirena, rialles i silenci).
