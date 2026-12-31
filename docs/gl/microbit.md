# Rexistrar datos con micro:bit V2 (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../microbit.md), vale o orixinal.

Unha micro:bit V2 pode medir cos seus sensores e crear as filas dun proxecto de **Números (sensores)**. A plataforma prepara o programa da placa e ti cárgalo con [MakeCode](https://makecode.microbit.org). Non fai falta programar.

![Xanela «Rexistrar con micro:bit»](../img/guia/gl/21-microbit-una-placa.webp)

## Cunha placa

1. Crea as clases do proxecto (por exemplo, *Quieto*, *Camiñando* e *Saltando*). O programa lévaas dentro: se despois as cambias, volve descargalo.
2. Preme a icona da placa, **Rexistrar con micro:bit**, elixe os sensores e preme **Descargar programa**.
3. En makecode.microbit.org, preme **Importar**, **Importar ficheiro** e elixe o ficheiro `.mkcd`. Despois carga o programa na placa con **Descargar**.
4. Na placa:

   | Botón | Que fai |
   | --- | --- |
   | **B** | Cambia de clase. A pantalla mostra o seu número |
   | **A** | Grava 10 filas, unha por segundo. Se xa está gravando, para |
   | **A+B**, dúas veces seguidas | Borra todo o gardado. A primeira vez mostra «?» |

   O LED da esquina pestanexa con cada fila. A marca de visto indica que rematou, e a caveira, que a memoria está chea.
5. Desconecta a placa e volve conectala. Na unidade **MICROBIT**, abre **MY_DATA.HTM** e descarga o CSV.
6. No proxecto, preme **Importar** e elixe o CSV. Cada fila vai á súa clase.

**Descarga o CSV antes de cargar outro programa:** ao cargar un programa bórranse os datos gardados.

## Con dúas placas

Unha placa mide e a outra, conectada ao ordenador, garda. A que mide pode ir na roupa ou nun obxecto, e os seus botóns quedan libres para usalos como sensores.

1. Elixe **Dúas placas** e un grupo de radio distinto para cada parella da clase.
2. Descarga os dous programas e carga cada un na súa placa.
3. Grava cos botóns da placa que garda. Un xis na súa pantalla indica que non chega nada da outra.
4. Descarga o CSV da placa que garda, como no caso anterior. As filas tamén saen por USB: en MakeCode, **Mostrar datos do dispositivo** e o botón de gardar o texto en bruto. Ese ficheiro `.txt` tamén se pode importar.

![Rexistrar con dúas micro:bit por radio](../img/guia/gl/22-microbit-dos-placas.webp)

## Que mide cada sensor

Cada fila resume un segundo con 50 lecturas, en números enteiros.

| Sensor | Columnas |
| --- | --- |
| Acelerómetro | Por cada eixe: media, variación, mínimo e máximo (`media_x`, `var_x`, `min_x`, `max_x`...). E a forza total: `fuerza_media` e `fuerza_var`. En milésimas de g: a placa quieta marca uns 1000 de forza |
| Micrófono | `sonido_media` e `sonido_max` (volume, de 0 a 255) e `golpes` (veces que o volume sobe de golpe). Non recoñece palabras: para iso está a [palabra de activación](#a-palabra-de-activación) |
| Luz | `luz` (de 0 a 255), medida coa pantalla. Só nota a luz forte: coa luz normal dunha habitación pode marcar 0 |
| Temperatura | `temperatura` do procesador, en °C. Adoita ser algo maior que a do aire |
| Compás | `campo_x`, `campo_y` e `campo_z` (campo magnético, en µT). A placa pode pedir que a calibres: inclínaa ata encher a pantalla |
| Botóns | `boton_a` e `boton_b`: 1 se se premeron durante ese segundo |
| Logo | `logo`: 1 se se tocou durante ese segundo |

## Adestrar un modelo para a placa

O algoritmo **Árbore para micro:bit V2** é un módulo experimental á parte: o administrador instálao co seu `.zip` en *Administración > Módulos*. Despois aparece en **2. Xerar modelo** dos proxectos de números.

- **Unha árbore** debúxase na ficha e pódese ler. **Un bosque pequeno** xunta 10 árbores que votan e adoita acertar máis con xestos.
- O modelo usa números enteiros, como a placa, para que as dúas respondan o mesmo.

Antes de aprender comproba as filas, e na ficha do modelo deixa escrito o resultado, en **Comprobacións**:

| Que mira | Avisa | Non segue |
| --- | --- | --- |
| Tamaño | Máis de 45 KB | Máis de 100 KB (o programa baleiro deixa libres uns 173 KB) |
| Filas por clase | Menos de 20, ou unha clase con máis do triplo que outra | Menos de 5 |
| Columnas | Máis de 18, ou algunha que nunca cambia | Se non son as dunha micro:bit |
| Valores | | Con decimais ou imposibles para o sensor |
| Sitio | Se o modelo se apoia na luz, a temperatura ou o compás e hai outros sensores | |

O tamaño é unha estimación, axustada co compilador oficial. O modelo pódese usar en **Probas** e descargar tamén para TurboWarp, App Inventor, Python e HTML.

## Levar o modelo á placa

O exportador **micro:bit V2 (MakeCode)** é outro módulo experimental: o administrador instálao co seu `.zip` en *Administración > Módulos*. Só aparece nos modelos do algoritmo anterior.

1. En **4. Descargas**, elixe o modelo e descarga **micro:bit V2 (MakeCode)**.
2. En makecode.microbit.org, preme **Importar**, **Importar ficheiro** e elixe o `.mkcd`. Conecta a placa e preme **Descargar**.
3. Usa a placa como ao gravar as filas. A pantalla mostra o número da clase, ou «?» se o modelo non está seguro.

![O proxecto aberto en MakeCode](../img/microbit-makecode.png)

A placa mide un segundo, decide e volve medir, sen ordenador nin internet. Os bloques están no grupo **O meu modelo**:

| Bloque | Para que serve |
| --- | --- |
| **ao comezar** unha clase | Facer algo cando a placa empeza a recoñecela |
| **ao rematar** unha clase | Facer algo cando deixa de recoñecela. Dá a **duración** en milisegundos |
| **detéctase** unha clase | Usalo dentro dun «se» |
| **clase recoñecida** e **votos** | Mostralos, envialos por radio ou gardalos |
| **seguridade mínima** | Con menos votos, a resposta é **non o sei**. Comeza en 60 de 100 |
| **cambiar de clase tras 2 medidas iguais** | Evitar cambios por un segundo solto. A placa tarda máis en responder |
| **escribir cada medida por USB** | Ver a clase, a seguridade e as columnas, e comparar a resposta coa de **Probas** |

- «Non o sei» aparece cando os votos están repartidos. Ante algo que nunca viu, o modelo pode equivocarse con moita seguridade: grava tamén unha clase con outras cousas.
- Se volves adestrar, descarga outra vez o proxecto. Os bloques que engadises non se copian ao novo.
- Se o modelo usa o micrófono, a placa óese a si mesma cando o programa fai soar algo.

### A palabra de activación

Ao descargar **micro:bit V2 (MakeCode)** podes elixir a **palabra de activación** «música», en castelán. O proxecto leva entón o bloque **ao oír «música»**, no grupo **Palabra**. Funciona á vez que o teu modelo e sen internet.

- A palabra xa vén adestrada e non se pode cambiar por outra. Para usar as vosas, ver [As vosas propias palabras](#as-vosas-propias-palabras).
- **Non sempre acerta.** Na proba cunha placa oíu 18 de 20. Con gravacións doutras voces oíu entre 80 e 85 de cada 100, e creu oíla arredor dunha vez por hora de fala. Non a uses para nada importante.
- Se non a oe, baixa a seguridade mínima ou achégate á placa. Se se activa soa, súbea a 80.
- A placa escoita todo o tempo, pero non garda nin envía o son.
- Usa preto dun terzo do procesador e uns 50 KB. A primeira descarga tarda máis, porque MakeCode ten que compilar esa parte por internet.
- No simulador o bloque non fai nada: hai que probalo na placa.

A rede adestrouse con [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/), de MLCommons (CC-BY 4.0).

### As vosas propias palabras

A placa pode escoitar **dunha a tres palabras gravadas polo grupo**. Fan falta outros dous módulos experimentais, que o administrador instala en *Administración > Módulos*: **Palabras para micro:bit V2** (`audio_palabras`) e **Palabras en micro:bit V2 (MakeCode)** (`microbit_palabras`). O primeiro necesita TensorFlow, como os outros algoritmos con redes.

1. Crea un proxecto de **sons** cunha clase por palabra e outra que se chame **Outras palabras**.
2. Na clase da palabra, abre o **Micrófono** e preme **Gravar palabras**. Dila varias veces, cun segundo de silencio entre unha e outra. Cada vez será un exemplo. Se xa tes unha gravación longa, marca **Gardar cada palabra da gravación como un exemplo** antes de subila.
3. En **Outras palabras**, grava con **Gravar** conversa, outras palabras e o ruído da aula: medio minuto ou máis.
4. Adestra con **Palabras para micro:bit V2** e le os avisos da ficha.
5. En **4. Descargas**, descarga **Palabras en micro:bit V2 (MakeCode)** e impórtao en MakeCode como os demais.

Que fai que funcione:

- **Palabras de tres sílabas ou máis**, que non se parezan entre elas.
- **Que grave quen vaia usar a placa**, polo menos 3 veces. As voces que non gravaron recoñécense moito peor.
- **24 gravacións ou máis** de cada palabra, cambiando un pouco a distancia e o volume.

| Bloque | Para que serve |
| --- | --- |
| **ao oír** unha palabra | Facer algo cando a placa a recoñece |
| **seguridade mínima** | Comeza en 70 de 100. Súbea se salta soa e baixa se non oe a palabra |
| **seguridade de** unha palabra **agora** | Ver como cambia mentres falas |

Para medir como vai na túa placa, fai que «ao oír» sume un a unha variable e mostre o número. Di a palabra 20 veces e mira cantas conta. Despois deixa a placa 10 minutos nunha conversa sen dicila: todo o que conte son falsas alarmas.

A rede de partida e as palabras de comparación están en castelán. Con palabras noutros idiomas pode haber máis falsas alarmas.

Hai [cinco actividades preparadas](activities/microbit/README.md), adaptadas das de CreateAI, co seu programa listo para pegar.

## Consellos

- Elixe só os sensores que fagan falta. Con menos columnas caben máis filas e o modelo é máis fácil de entender.
- Usa sempre os mesmos sensores nun proxecto: todas as filas deben ter as mesmas columnas.
- A plataforma descarta as filas repetidas. Con sensores que cambian pouco, como a temperatura soa, quedarán poucas.
- Grava cada clase varias veces, con persoas distintas e a placa colocada igual.
- Non serve a micro:bit V1: non ten rexistro de datos, micrófono nin logo táctil.

## Un CSV propio con columna «clase»

**Importar** acepta calquera CSV con cabeceira e unha columna chamada `clase` (ou `class`, `classe`, `Klasse`, `klasea`, `etiqueta` ou `label`) na posición que sexa. As clases que non existan créanse.
