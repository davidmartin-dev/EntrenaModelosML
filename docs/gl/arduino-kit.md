# Kit de Arduino UNO R4 WiFi (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../kit-arduino.md), vale o orixinal.

A Arduino UNO R4 WiFi, coa placa de expansión e os módulos do kit escolar, pode medir e crear as filas dun proxecto de **Números (sensores)**. Non fai falta programar. As filas gárdanse na placa, así que se pode medir lonxe do ordenador.

![Xanela «Rexistrar co kit de Arduino»](../img/guia/gl/24-kit-arduino.webp)

Necesitas un ordenador co [IDE de Arduino](https://www.arduino.cc/en/software), Chrome ou Edge e un cable USB de datos.

Hai [catro actividades preparadas](activities/kit-arduino/README.md) para ESO e Bacharelato.

## Rexistrar os datos

1. Crea as clases do proxecto. O programa lévaas dentro: se despois as cambias, volve descargalo.
2. Preme a icona da placa con «+kit», **Rexistrar co kit de Arduino**, marca os sensores que teñas e descarga o `.zip`. Descomprímeo.
3. Abre `conexiones.html` e conecta cada módulo no seu porto, coa placa sen corrente. Pódese imprimir.
4. Instala as bibliotecas da lista, abre `datos_kit_arduino.ino` e súbeo á placa. Pecha o Monitor Serie.
5. Abre `lector.html` con dobre clic e preme **Conectar**. Toca ou tapa cada sensor e mira se cambia na gráfica.
6. Elixe a clase e grava. Cada gravación son 10 filas, unha por segundo. Pódese facer desde a páxina ou na placa:

   | Módulo | Que fai |
   | --- | --- |
   | **Potenciómetro** (A1) | Elixe a clase |
   | **Pulsador** (D2) | Grava 10 filas. Se o premes outra vez, para |
   | **Pantalla OLED** (I2C) | Ensina a clase, as filas gardadas e as medidas |
   | **Led** (D3) e **zumbador** (D5) | Avisan ao comezar e ao rematar |

7. Preme **Gardar CSV**. No proxecto, preme **Importar** e elixe ese ficheiro. Cada fila vai á súa clase.

Os módulos da táboa son opcionais. Se non tes o potenciómetro ou o pulsador, **desmárcaos** ao descargar: un pulsador sen conectar pode dar pulsacións falsas. A matriz da propia placa ensina o número da clase, e un xis se falta un sensor.

![Lector de datos da placa](../img/guia/gl/25-lector-placa.webp)

## Medir lonxe do ordenador

Alimenta a placa cunha batería USB e grava co potenciómetro e o pulsador. Ao volver, conecta o cable e abre `lector.html`: as filas aparecen soas. Despois de gardar o CSV, preme **Borrar a placa** para facer sitio.

- As filas seguen na placa aínda que se apague ou se quite o cable.
- Co acelerómetro caben 272. Cos cinco sensores, 177. A xanela de descarga di cantas caben cos que elixas.
- Se sobes un programa con outros sensores ou outras clases, as filas anteriores bórranse ao empezar a gravar. Gárdaas antes.

## Que mide cada sensor

Cada fila resume un segundo, con 50 lecturas.

| Sensor | Porto | Columnas |
| --- | --- | --- |
| Acelerómetro | I2C | Por cada eixe: media, variación, mínimo e máximo (`eje_x_media`, `eje_x_var`...), en m/s². E a forza total: `eje_total_media` e `eje_total_var` |
| Son | A2 | `ruido_media`, `ruido_var` e `ruido_max`, de 0 a 1023: canto sobe e baixa o sinal cada 20 milésimas de segundo |
| Son por tons | A2 | Dez columnas `bandas_`, explicadas [máis abaixo](#recoñecer-sons) |
| Luz | A0 | `brillo_media` e `brillo_var`, de 0 a 1023 |
| Temperatura e humidade | D4 | `ambiente_temp` (°C) y `ambiente_humedad` (%) |
| Presión | I2C | `presion_aire` (hPa) |

- **O son (ruído) é só o nivel.** Di se hai silencio ou balbordo. Para saber que soa, usa o son por tons.
- **Se non contesta o acelerómetro, a presión ou a temperatura,** a placa dío e non grava. Coa luz e o son non pode sabelo: compróbaos na gráfica.
- **As filas repetidas descártanse ao importar.** A temperatura, a humidade e a presión cambian a modo: úsaas xunto a outros sensores.

## Recoñecer sons

**Son por tons (grave ou agudo)** usa o mesmo módulo de son, en A2. Cada segundo mide que parte do que soa é grave e que parte é aguda. Non grava nin garda o son: na placa e no CSV só quedan estes números.

| Columnas | Que din |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` y `bandas_muy_agudos` | Tanto por cento do son en cada zona. Suman 100. Os cortes están preto de 400, 750, 1400, 2300 e 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Forza media, máxima e variación, en decibelios da placa (non son os dun sonómetro) |
| `bandas_sonando` | Tanto por cento do segundo que soa case tan forte coma o máximo: pouco nunha palmada, moito nun asubío longo |

Para que funcione ben:

- **Elixe sons distintos entre si**, como palmada, asubío, voz e silencio. Dúas palabras non se distinguen.
- **Repite o son durante toda a gravación.** Son 10 filas, unha por segundo: dá unha palmada ou máis en cada segundo.
- **Grava 30 filas ou máis por clase**, preto e lonxe, e con máis dunha persoa.
- **Engade unha clase «ruído de clase»** co que se oe normalmente: cadeiras, pasos e xente falando. Sen ela, a placa confunde o ruído con algún dos sons.
- **A resposta chega entre un e dous segundos despois.** Un son moi curto pode quedar partido entre dúas medidas.

Con este sensor o programa do modelo non pita ao cambiar de clase, porque se oiría a si mesmo. Usa o led.

## Levar o modelo á placa

A placa mide e responde soa, sen ordenador nin internet. Fan falta dous módulos experimentais, que instala a administración en *Administración > Módulos*: **Árbore para o kit de Arduino** (`numeros_kit_arduino`) e **Kit de Arduino UNO R4 WiFi** (`kit_arduino`).

1. En **2. Xerar modelo**, adestra con **Árbore para o kit de Arduino**. A ficha di canto ocupa na placa e avisa dos problemas dos datos. Tamén serven os outros algoritmos de números.
2. En **4. Descargas**, descarga **Kit de Arduino UNO R4 WiFi** e descomprímeo.
3. Cos mesmos módulos conectados, sobe á placa o programa `kit_….ino`. Usa as mesmas bibliotecas que para rexistrar.

Cada segundo, a matriz ensina o número da clase, ou un signo de interrogación se a seguridade é menor do 60 %. A pantalla ensina o nome e as porcentaxes. Cando a clase cambia, o led acéndese e o zumbador pita.

### Cambiar o que fai

Ao principio do programa está **a túa parte**:

| Que | Para que |
| --- | --- |
| `SEGURIDAD` | Porcentaxe por debaixo da cal a resposta é «non o sei» |
| `alEmpezar(clase)` | Execútase unha vez cando cambia a clase. Cada clase ten o seu sitio: `led(true)`, `led(false)`, `pitar(2)` |
| `enCadaMedida(clase, seguridad)` | Execútase cada segundo. `valorDe("brillo_media")` dá o que mediu un sensor |

### Comprobar que responde igual que a plataforma

![Páxina que ensina o que recoñece a placa](../img/guia/gl/65-placa-reconoce.webp)

1. Abre o `lector.html` desa descarga e conecta a placa. Verás a clase, as porcentaxes e as medidas.
2. Move a placa ou cambia o que mide durante un minuto e garda o CSV. Leva a clase que elixiu a placa.
3. Súbeo en **3. Probas**: o total ten que ser do 100 %. Esa porcentaxe di que as dúas contas son iguais, non que o modelo acerte.

## Se algo falla

| Que pasa | Que facer |
| --- | --- |
| A placa non contesta | Comproba que subiches o programa do proxecto e que elixiches o seu porto |
| Non se pode abrir o porto | Pecha o Monitor Serie e as outras lapelas co lector |
| Falta unha biblioteca ao subir o programa | Instálaa desde *Ferramentas > Xestionar bibliotecas*, coas súas dependencias |
| A matriz ensina un xis | Non contesta un sensor. A pantalla e o lector din cal |
| A placa sempre responde o mesmo | Comproba na gráfica que as medidas cambian e que cada módulo está no seu porto |
| Faltan liñas | Preme **Ler outra vez** |

## Que se probou

O rexistro de datos e o programa co modelo están validados nunha Arduino real. Nunha placa simulada, o modelo dá as mesmas respostas que a plataforma cos cinco algoritmos. Na placa contestan a luz, o son, o potenciómetro, o pulsador, o acelerómetro e a pantalla, e a memoria consérvase. A temperatura e humidade e a presión están por probar.

O son por tons está validado nunha Arduino real, e na simulada recoñece o mesmo que a plataforma. No ordenador, con gravacións de internet que o modelo non oíra e o micrófono imitado, acertou de media unhas 9 de cada 10 veces entre catro sons (golpes ou palmadas, alarma ou serea, risos e silencio).
