# Kit d'Arduino UNO R4 WiFi (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../kit-arduino.md), val l'original.

L'Arduino UNO R4 WiFi, amb la placa d'expansió i els mòduls del kit escolar, pot mesurar i crear les files d'un projecte de **Nombres (sensors)**. No cal programar. Les files es desen a la placa, així que es pot mesurar lluny de l'ordinador.

![Finestra «Registrar amb el kit d'Arduino»](../img/guia/ca/24-kit-arduino.webp)

Necessites un ordinador amb l'[IDE d'Arduino](https://www.arduino.cc/en/software), Chrome o Edge i un cable USB de dades.

Hi ha [quatre activitats preparades](activities/kit-arduino/README.md) per a ESO i Batxillerat.

## Registrar les dades

1. Crea les classes del projecte. El programa les porta a dins: si després les canvies, torna a descarregar-lo.
2. Prem la icona de la placa amb «+kit», **Registrar amb el kit d'Arduino**, marca els sensors que tinguis i descarrega el `.zip`. Descomprimeix-lo.
3. Obre `conexiones.html` i connecta cada mòdul al seu port, amb la placa sense corrent. Es pot imprimir.
4. Instal·la les biblioteques de la llista, obre `datos_kit_arduino.ino` i puja'l a la placa. Tanca el Monitor Sèrie.
5. Obre `lector.html` amb doble clic i prem **Connectar**. Toca o tapa cada sensor i mira si canvia a la gràfica.
6. Tria la classe i grava. Cada enregistrament són 10 files, una per segon. Es pot fer des de la pàgina o a la placa:

   | Mòdul | Què fa |
   | --- | --- |
   | **Potenciòmetre** (A1) | Tria la classe |
   | **Polsador** (D2) | Grava 10 files. Si el prems una altra vegada, s'atura |
   | **Pantalla OLED** (I2C) | Ensenya la classe, les files desades i les mesures |
   | **Led** (D3) i **brunzidor** (D5) | Avisen en començar i en acabar |

7. Prem **Desar CSV**. Al projecte, prem **Importar** i tria aquest fitxer. Cada fila va a la seva classe.

Els mòduls de la taula són opcionals. Si no tens el potenciòmetre o el polsador, **desmarca'ls** en descarregar: un polsador sense connectar pot donar pulsacions falses. La matriu de la mateixa placa ensenya el número de la classe, i una creu si falta un sensor.

![Lector de dades de la placa](../img/guia/ca/25-lector-placa.webp)

## Mesurar lluny de l'ordinador

Alimenta la placa amb una bateria USB i grava amb el potenciòmetre i el polsador. En tornar, connecta el cable i obre `lector.html`: les files apareixen soles. Després de desar el CSV, prem **Esborrar la placa** per fer lloc.

- Les files continuen a la placa encara que s'apagui o es tregui el cable.
- Amb l'acceleròmetre n'hi caben 272. Amb els cinc sensors, 177. La finestra de baixada diu quantes n'hi caben amb els que triïs.
- Si puges un programa amb altres sensors o altres classes, les files anteriors s'esborren en començar a gravar. Desa-les abans.

## Què mesura cada sensor

Cada fila resumeix un segon, amb 50 lectures.

| Sensor | Port | Columnes |
| --- | --- | --- |
| Acceleròmetre | I2C | Per a cada eix: mitjana, variació, mínim i màxim (`eje_x_media`, `eje_x_var`...), en m/s². I la força total: `eje_total_media` i `eje_total_var` |
| So | A2 | `ruido_media`, `ruido_var` i `ruido_max`, de 0 a 1023: quant puja i baixa el senyal cada 20 mil·lèsimes de segon |
| So per tons | A2 | Deu columnes `bandas_`, explicades [més avall](#reconèixer-sons) |
| Llum | A0 | `brillo_media` i `brillo_var`, de 0 a 1023 |
| Temperatura i humitat | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Pressió | I2C | `presion_aire` (hPa) |

- **El so (soroll) és només el nivell.** Diu si hi ha silenci o xivarri. Per saber què sona, fes servir el so per tons.
- **Si no contesta l'acceleròmetre, la pressió o la temperatura,** la placa ho diu i no grava. Amb la llum i el so no ho pot saber: comprova'ls a la gràfica.
- **Les files repetides es descarten en importar.** La temperatura, la humitat i la pressió canvien a poc a poc: fes-les servir amb altres sensors.

## Reconèixer sons

**So per tons (greu o agut)** fa servir el mateix mòdul de so, a A2. Cada segon mesura quina part del que sona és greu i quina part és aguda. No grava ni desa el so: a la placa i al CSV només queden aquests nombres.

| Columnes | Què diuen |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Tant per cent del so a cada zona. Sumen 100. Els talls són a prop de 400, 750, 1400, 2300 i 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Força mitjana, màxima i variació, en decibels de la placa (no són els d'un sonòmetre) |
| `bandas_sonando` | Tant per cent del segon que sona gairebé tan fort com el màxim: poc en una palmada, molt en un xiulet llarg |

Perquè funcioni bé:

- **Tria sons diferents entre si**, com palmada, xiulet, veu i silenci. Dues paraules no es distingeixen.
- **Repeteix el so durant tot l'enregistrament.** Són 10 files, una per segon: fes una palmada o més a cada segon.
- **Grava 30 files o més per classe**, a prop i lluny, i amb més d'una persona.
- **Afegeix una classe «soroll de classe»** amb el que se sent normalment: cadires, passos i gent parlant. Sense ella, la placa confon el soroll amb algun dels sons.
- **La resposta arriba entre un i dos segons després.** Un so molt curt pot quedar partit entre dues mesures.

Amb aquest sensor el programa del model no xiula en canviar de classe, perquè se sentiria a si mateix. Fes servir el led.

## Portar el model a la placa

La placa mesura i respon sola, sense ordinador ni internet. Calen dos mòduls experimentals, que instal·la l'administració a *Administració > Mòduls*: **Arbre per al kit d'Arduino** (`numeros_kit_arduino`) i **Kit d'Arduino UNO R4 WiFi** (`kit_arduino`).

1. A **2. Generar el model**, entrena amb **Arbre per al kit d'Arduino**. La fitxa diu quant ocupa a la placa i avisa dels problemes de les dades. També serveixen els altres algorismes de nombres.
2. A **4. Baixades**, descarrega **Kit d'Arduino UNO R4 WiFi** i descomprimeix-lo.
3. Amb els mateixos mòduls connectats, puja a la placa el programa `kit_….ino`. Fa servir les mateixes biblioteques que per registrar.

Cada segon, la matriu ensenya el número de la classe, o un signe d'interrogació si la seguretat és menor del 60 %. La pantalla ensenya el nom i els percentatges. Quan la classe canvia, el led s'encén i el brunzidor xiula.

### Canviar el que fa

Al principi del programa hi ha **la teva part**:

| Què | Per a què |
| --- | --- |
| `SEGURIDAD` | Percentatge per sota del qual la resposta és «no ho sé» |
| `alEmpezar(clase)` | S'executa una vegada quan canvia la classe. Cada classe té el seu lloc: `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | S'executa cada segon. `valorDe("brillo_media")` dona el que ha mesurat un sensor |

### Comprovar que respon igual que la plataforma

![Pàgina que ensenya el que reconeix la placa](../img/guia/ca/65-placa-reconoce.webp)

1. Obre el `lector.html` d'aquella baixada i connecta la placa. Veuràs la classe, els percentatges i les mesures.
2. Mou la placa o canvia el que mesura durant un minut i desa el CSV. Porta la classe que ha triat la placa.
3. Puja'l a **3. Proves**: el total ha de ser del 100 %. Aquest percentatge diu que els dos comptes són iguals, no que el model encerti.

## Si alguna cosa falla

| Què passa | Què cal fer |
| --- | --- |
| La placa no contesta | Comprova que has pujat el programa del projecte i que has triat el seu port |
| No es pot obrir el port | Tanca el Monitor Sèrie i les altres pestanyes amb el lector |
| Falta una biblioteca en pujar el programa | Instal·la-la des d'*Eines > Gestiona les biblioteques*, amb les seves dependències |
| La matriu ensenya una creu | No contesta un sensor. La pantalla i el lector diuen quin |
| La placa sempre respon el mateix | Comprova a la gràfica que les mesures canvien i que cada mòdul és al seu port |
| Falten línies | Prem **Llegir una altra vegada** |

## Què s'ha provat

El registre de dades i el programa amb el model estan validats en una Arduino real. En una placa simulada, el model dona les mateixes respostes que la plataforma amb els cinc algorismes. A la placa contesten la llum, el so, el potenciòmetre, el polsador, l'acceleròmetre i la pantalla, i la memòria es conserva. La temperatura i humitat i la pressió estan per provar.

El so per tons està validat en una Arduino real, i a la simulada reconeix el mateix que la plataforma. A l'ordinador, amb enregistraments d'internet que el model no havia sentit i el micròfon imitat, va encertar de mitjana unes 9 de cada 10 vegades entre quatre sons (cops o palmades, alarma o sirena, rialles i silenci).
