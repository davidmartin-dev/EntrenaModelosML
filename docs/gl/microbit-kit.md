# Kit de micro:bit V2 (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../kit-microbit.md), vale o orixinal.

A micro:bit V2, coa súa placa de expansión e os módulos do kit escolar, pode medir e crear as filas dun proxecto de **Números (sensores)**. Non fai falta programar. Pódense mesturar os módulos do kit cos sensores que xa leva a placa.

![Xanela «Rexistrar co kit de micro:bit»](../img/guia/gl/26-kit-microbit.webp)

Necesitas un ordenador con Chrome ou Edge, un cable USB de datos e as pilas da placa de expansión. Se só vas usar os sensores da propia placa, tamén serve [Rexistrar con micro:bit](microbit.md).

Hai [cinco actividades preparadas](activities/kit-microbit/README.md) para ESO e Bacharelato.

## Rexistrar os datos

1. Crea as clases do proxecto. O programa lévaas dentro: se despois as cambias, volve descargalo.
2. Preme a icona da placa con «+kit», **Rexistrar co kit de micro:bit**, marca os módulos e os sensores, e descarga o `.zip`. Descomprímeo.
3. Abre `conexiones.html` e conecta cada módulo como di a táboa, coa placa de expansión apagada e sen o cable USB. Pódese imprimir.
4. Acende a placa de expansión coas súas pilas.
5. En [makecode.microbit.org](https://makecode.microbit.org), preme **Importar > Importar ficheiro**, elixe o `.mkcd` e descárgao á placa. Despois **pecha esa lapela**: se segue aberta, queda cos datos do cable.
6. Abre `lector.html` con dobre clic e preme **Conectar**. Usa cada sensor e mira se cambia na gráfica.
7. Elixe a clase e grava. Cada gravación son 10 filas, unha por segundo. Pódese facer desde a páxina ou cos botóns:

   | Botón | Que fai |
   | --- | --- |
   | **B** | Cambia de clase. A pantalla ensina o seu número |
   | **A** | Grava 10 filas. Se o premes outra vez, para |
   | **A+B**, dúas veces seguidas | Borra o gardado na placa |

8. Preme **Gardar CSV**. No proxecto, preme **Importar** e elixe ese ficheiro. Cada fila vai á súa clase.

## Medir lonxe do ordenador

Coas pilas abonda. As filas gárdanse na placa e seguen aí aínda que se apague. Ao volver, conecta o cable e abre `lector.html`: aparecen soas. Tamén están no ficheiro `MY_DATA.HTM` da unidade MICROBIT.

- A xanela de descarga di cantas filas caben, máis ou menos: unhas 1.900 con nove columnas.
- **Cargar outro programa na placa borra as filas.** Gárdaas antes.

## Onde vai cada módulo

Coa pantalla acesa, a micro:bit deixa libres tres pins analóxicos (P0, P1 e P2) e cinco dixitais (P16, P15, P14, P13 e P8). O programa repárteos por orde. Se non caben todos, a xanela dío.

- O sinal vai ao pin da táboa, **VCC a 3V3** e **GND a GND**. Non uses 5 V: pode estragar a micro:bit.
- **Pon as pilas** tamén cando a placa estea conectada por USB. Nas probas, os módulos só medían ben con elas.
- Usa a mesma alimentación ao gravar e ao recoñecer.

## Que mide cada módulo

Cada fila resume un segundo, con 50 lecturas (10 nos ultrasóns).

| Módulo | Pins | Columnas |
| --- | --- | --- |
| Joystick (sen o seu botón) | 2 analóxicos | Por cada eixe: media, variación, mínimo e máximo (`joystick_x_media`...) |
| Humidade da terra, luz LDR, temperatura NTC, luz ambiente, ultravioleta, nivel de auga, vapor, potenciómetro | 1 analóxico | `_media` e `_var`, de 0 a 1023 (`tierra_media`, `ldr_var`...) |
| Vibración e forza | 1 analóxico | `_media`, `_var` e `_max`, de 0 a 1023 (`vibracion_max`, `apriete_media`...) |
| Ultrasóns | 2 dixitais | `eco_media`, `eco_min` e `eco_max`, en centímetros, e `eco_cambio`: negativo se algo se achega. Sen eco, 400 |
| Reed, barreira, táctil, Hall, segueliñas, obstáculo, presenza, final de carreira | 1 dixital | `_si`: tanto por cento do segundo con sinal. `_cambios`: cantas veces cambiou |

Os sensores da placa dan as mesmas columnas que en [Rexistrar con micro:bit](microbit.md).

- **A placa non sabe se un módulo está conectado.** Un pin solto dá números que bailan. Compróbaos na gráfica antes de gravar.
- **Nalgúns módulos de si ou non o sinal vai ao revés** (100 cando non pasa nada). Ao modelo dálle igual.
- **Un módulo de si ou non, só, non necesita un modelo:** abonda cun «se... entón». Úsao xunto a outros sensores.
- **Faltan a propósito** a temperatura LM35 e o gas MQ-2, que piden máis de 3,3 V, a chama, por seguridade, e o micrófono do kit, porque o da placa é mellor.

## Recoñecer sons

**Micrófono, por tons (grave ou agudo)** está entre os sensores da propia placa e non gasta pins. Cada segundo mide que parte do que soa é grave e que parte é aguda. Non grava nin garda o son: na placa e no CSV só quedan estes números, de 0 a 100.

| Columnas | Que din |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` y `tonos_muy_agudos` | Tanto por cento do son en cada zona. Os cortes están preto de 400, 750, 1400, 2200 e 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Forza media, máxima e variación, en decibelios da placa (non son os dun sonómetro) |
| `tonos_sonando` | Tanto por cento do segundo que soa case tan forte coma o máximo: pouco nunha palmada, moito nun asubío longo |

Para que funcione ben:

- **Elixe sons distintos entre si**, como palmada, asubío, voz e silencio. Para palabras están [as palabras propias](microbit.md#as-vosas-propias-palabras), que son outro tipo de proxecto.
- **Repite o son durante toda a gravación.** Son 10 filas, unha por segundo: dá unha palmada ou máis en cada segundo.
- **Grava 30 filas ou máis por clase**, preto e lonxe, e con máis dunha persoa.
- **Engade unha clase «ruído de clase»** co que se oe normalmente: cadeiras, pasos e xente falando. Sen ela, a placa confunde o ruído con algún dos sons.
- **A resposta chega entre un e dous segundos despois.** Un son moi curto pode quedar partido entre dúas medidas.
- **O simulador de MakeCode dá 0 nestas columnas.** Próbao na placa.

## Levar o modelo á placa

A placa mide, decide e move as saídas do kit soa, sen ordenador nin internet. Fan falta dous módulos experimentais, que instala a administración en *Administración > Módulos*: **Árbore para o kit de micro:bit** (`numeros_kit_microbit`) e **Kit de micro:bit V2** (`kit_microbit`).

1. En **2. Xerar modelo**, adestra con **Árbore para o kit de micro:bit**. A ficha di canto ocupa na placa e avisa dos problemas dos datos. Os outros algoritmos usan decimais e non serven para esta descarga.
2. En **4. Descargas**, descarga **Kit escolar de micro:bit** e descomprímeo.
3. Abre `conexiones.html`. Deixa os sensores nos mesmos pins e engade as saídas que queiras.
4. Importa o `.mkcd` en MakeCode, descárgao á placa e acende as pilas.
5. Preme o botón **A**: a placa proba as saídas unha por unha.

A pantalla ensina o número da clase, ou «?» se a seguridade é menor do 60 %. As tres primeiras clases acenden ademais o vermello, o amarelo e o verde do semáforo.

### As saídas

Usan os pins que deixan libres os sensores, así que cambian dun proxecto a outro. A táboa de `conexiones.html` di cales son.

| Saída | Pins | Corrente (cable vermello) | Bloque |
| --- | --- | --- | --- |
| Servo | Conectores S1 a S8 da placa de expansión | VIN | **mover servo** a uns graos |
| Semáforo | 3 | Non leva | **semáforo**: unha luz |
| Tira de 30 ledes | 1 | VIN | **tira**: acender ledes dunha cor |
| Zumbador pasivo | 1 | 3V3 | **pitar**, e os bloques de música de MakeCode |

- Primeiro resérvase sitio para o semáforo, despois para o zumbador e ao final para a tira. Se unha non cabe, o seu bloque non aparece: usa menos sensores.
- **pitar** soa tamén no altofalante da placa, aínda que non haxa zumbador.
- Se o modelo usa o micrófono, a placa oe os seus propios pitidos e o ruído do servo.

### Os bloques do modelo

En **O meu modelo** están **ao comezar** e **ao rematar** unha clase, **detéctase**, **clase recoñecida**, **votos**, **medida de** unha columna, **seguridade mínima** e **cambiar de clase tras 2 medidas iguais**. Por exemplo, para abrir unha porta: **ao comezar** «preto», **mover servo** S8 a 90 graos.

### Comprobar que responde igual que a plataforma

![Páxina que ensina o que recoñece a placa](../img/guia/gl/65-placa-reconoce.webp)

1. Pecha a lapela de MakeCode, abre o `lector.html` desa descarga e conecta a placa. Verás a clase, as porcentaxes e as medidas.
2. Cambia o que miden os sensores durante un minuto e garda o CSV. Leva a clase que elixiu a placa.
3. Súbeo en **3. Probas**: o total ten que ser do 100 %. Esa porcentaxe di que as dúas contas son iguais, non que o modelo acerte.

## Se algo falla

| Que pasa | Que facer |
| --- | --- |
| A placa non contesta | Comproba que cargaches o programa do proxecto e que elixiches o seu porto |
| Non se pode abrir o porto, ou faltan moitas liñas | Pecha a lapela de MakeCode e as outras lapelas co lector |
| Un módulo non cambia na gráfica | Mira as pilas da placa de expansión e os tres cables do módulo |
| A pantalla ensina unha caveira | A memoria está chea: garda o CSV e borra a placa |
| Faltan liñas | Preme **Ler outra vez** |
| O servo ou a tira non fan nada co botón A | O seu cable vermello vai a VIN, e as pilas teñen que estar acesas |
| A placa sempre responde o mesmo | Comproba na gráfica que as medidas cambian e que cada sensor está no seu pin |

## Que se probou

O rexistro de datos, o programa co modelo e as saídas están validados nunha micro:bit real. Nela mediron ben a humidade da terra, a LDR, a vibración, a forza, os ultrasóns e o joystick. Co programa de proba anterior, o Reed non deu sinal e a NTC apenas cambiou: non está confirmado que agora vaian. Os demais módulos están sen probar un por un.

O micrófono por tons tamén está validado nunha micro:bit real. No ordenador, con gravacións de internet que o modelo non oíra, acertou de media unhas 9 de cada 10 veces entre catro sons (golpes ou palmadas, alarma ou serea, risos e silencio).
