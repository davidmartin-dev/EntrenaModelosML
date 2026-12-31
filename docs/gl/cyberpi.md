# CyberPi (experimental)

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../cyberpi.md), vale o orixinal.

Unha CyberPi de Makeblock pode medir cos seus sensores e crear as filas dun proxecto de **Números (sensores)**. Serve coa placa soa ou con calquera combinación de módulos: elixes os que teñas. A plataforma prepara o programa e ti cárgalo con [mBlock](https://ide.mblock.cc). Non fai falta programar. Despois, [levas o modelo adestrado á placa](#levar-o-modelo-á-placa).

![Xanela «Rexistrar con CyberPi»](../img/guia/gl/23-cyberpi.webp)

Necesitas Chrome ou Edge nun ordenador e o cable USB, que ten que estar conectado mentres gravas.

Hai [catro actividades preparadas](activities/cyberpi/README.md): unha só coa placa, dúas con sensores dos kits e unha coa Smart Camera.

## Rexistrar os datos

1. Crea as clases do proxecto. O programa lévaas dentro: se despois as cambias, volve descargalo.
2. Preme a icona da placa, **Rexistrar con CyberPi**, marca os teus sensores e escribe cantos tes de cada un.
3. Descarga o **programa** (`.mblock`) e o **lector** (`lector.html`). O lector serve para todos os proxectos.
4. En ide.mblock.cc, abre o `.mblock` desde o ordenador e súbeo á placa en modo **Subir**.
5. En mBlock, desconecta a placa ou pecha a lapela, sen quitar o cable.
6. **Antes de gravar**, abre `lector.html` con dobre clic, preme **Conectar** e elixe o porto. A placa pode reiniciarse ao conectar, e entón perde as filas que tivese.
7. Na placa:

   | Control | Que fai |
   | --- | --- |
   | **A** | Pasa de páxina na pantalla de sensores e vai á de gravar. Desde alí, volve aos sensores |
   | **Joystick**, arriba ou abaixo | Cambia de clase |
   | **B** | Grava 10 filas, unha por segundo. Manteno premido para parar |
   | **Joystick**, á dereita | Envía outra vez todas as filas, por se o lector avisa de que falta algunha |

8. No lector, preme **Gardar CSV**. No proxecto, preme **Importar** e elixe ese ficheiro. Cada fila vai á súa clase.

**Comproba os sensores antes de gravar.** Un sensor que non está conectado marca 0, igual ca un que mide 0, e a placa non pode distinguilos. Tócaos ou tápaos e mira se cambia o seu valor. Se pon `FALLA`, esa placa non pode ler o sensor: descarga o programa sen el.

**As filas repetidas descártanse ao importar.** Con sensores que case non cambian (temperatura, humidade) poden quedar poucas. Varía un pouco a situación mentres gravas.

## Que mide cada sensor

Cada fila resume un segundo. Os sensores rápidos lense 50 veces, e os demais repártense o tempo que queda.

| Sensor | Columnas |
| --- | --- |
| Acelerómetro | Por cada eixe: media, variación, mínimo e máximo (`acel_x_media`, `acel_x_var`...), en m/s². E a forza total: `acel_fuerza_media` e `acel_fuerza_var` |
| Xiroscopio | Por cada eixe: `giro_x_media` e `giro_x_var`... |
| Inclinación | `cabeceo` e `balanceo`, en graos |
| Luz e volume da placa | `luz_placa`, `volumen_media` e `volumen_max` (de 0 a 100) |
| Distancia, ultrasóns, luz, temperatura, humidade do solo, chama, deslizador | Unha columna coa media |
| Humiture | `aire_temp` y `aire_humedad` |
| Gas (MQ2), imán, presenza, botón, táctil | 1 se pasou algo durante ese segundo |
| Son | `sonido_media` y `sonido_max` |
| Joystick, ángulo, cor, liña, movemento e sensor de ciencias | Unha columna por dato |
| Smart Camera | Se ve a cor aprendida (`cam_visto`), onde (`cam_x`, `cam_y`) e o seu tamaño (`cam_ancho`, `cam_alto`). Non garda fotos |
| mBot2 | Velocidade de cada roda |

Con dous módulos iguais, as columnas do segundo acaban en `_2`. O máximo son 60 columnas.

Coa Smart Camera, na pantalla de sensores pon diante un obxecto dunha cor viva e preme **B** para que a aprenda.

## Levar o modelo á placa

A placa mide cos seus sensores e responde soa, sen ordenador nin internet. Fai falta o módulo experimental **CyberPi (mBlock)** (`cyberpi_mblock`), que instala a administración en *Administración > Módulos*.

1. Adestra con calquera algoritmo de números. **Árbore de decisión** e **Bosque aleatorio** son os que menos ocupan.
2. En **4. Descargas**, busca **CyberPi (mBlock)**, elixe **Python** e descarga o `.mblock`. Para programar con bloques, vai a [Con bloques](#con-bloques).
3. Ábreo en ide.mblock.cc e súbeo á placa en modo **Subir**. Os sensores teñen que ser os mesmos que ao gravar.
4. Cada segundo, a pantalla mostra a clase e as porcentaxes, e as luces cambian de cor coa clase. Se a porcentaxe non chega ao 60 %, pon `NO LO SE`.

Mantén premido **A** para ver os sensores en directo, e preme **A** outra vez para seguir. Coa Smart Camera, ensínalle aí a cor con **B**.

### Cambiar o que fai

Ao principio do programa está a parte que pode cambiar o alumnado:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] é o que se acaba de medir
```

`al_empezar` execútase ao cambiar de clase, e `en_cada_medida`, cada segundo. `"?"` é «non o sei». Se hai un erro nesa parte, a pantalla móstrao e o programa empeza de novo aos cinco segundos.

### Con bloques

Elixe **Bloques** ao descargar. O `.zip` leva a extensión (`emml_modelo.mext`), o modelo como texto (`modelo.txt`), un programa de exemplo e un LEEME cos nomes das clases e das columnas.

1. **Unha vez por conta de Makeblock:** en [ext.mblock.cc](https://ext.mblock.cc), preme **Import data**, elixe `emml_modelo.mext` e preme **Preview**. A extensión é a mesma para todos os modelos.
2. Elixe a CyberPi e o modo **Subir**. Ao empezar, pon **usar o modelo** e pega dentro todo o texto de `modelo.txt`. O bloque queda moi ancho: é normal.
3. Nun **por sempre**, pon **medir e decidir** e **mostrar a resposta na pantalla**. Súbeo.

| Bloque | Para que serve |
| --- | --- |
| **usar o modelo** | Le o modelo e espera a que respondan os seus sensores |
| **medir e decidir** | Mide un segundo e elixe a clase |
| **clase recoñecida**, **a clase é…?** | A resposta. `?` é «non o sei» |
| **acaba de empezar…?** | Verdadeiro só na medida na que cambia a clase |
| **seguridade**, **porcentaxe de…** | De 0 a 100 |
| **valor medido de…** | O que mediu esa columna |
| **seguridade mínima** | Con menos, a resposta é «non o sei». Comeza en 60 |
| **mostrar a resposta**, **enviar a medida polo cable** | Na pantalla, ou cara a `lector.html` |

Se volves adestrar, pega o texto novo: o resto do programa serve igual. Mentres a extensión non estea publicada, hai que cargala en cada proxecto e non funciona sen a conta na que se instalou. `exemplo.mblock` ábrese ben na xanela de **Preview**. O texto pode ocupar 24 KB como máximo. Unha árbore ocupa menos de 1 KB.

### Comprobar que responde igual que a plataforma

Abre `lector.html`, conecta a placa e déixaa medir. O CSV leva a clase que elixiu a placa, sen ter en conta a seguridade mínima. Con bloques, fai falta **enviar a medida polo cable**. Súbeo en **3. Probas**: o modelo ten que acertar o 100 % das filas, porque a «clase» é a resposta da placa.

### Límites

- O programa enteiro ocupa 60 KB como máximo. Se non cabe, a descarga dío. Un bosque de 50 árbores con 450 filas moi mesturadas ocupa uns 50 KB. **Veciños máis próximos** garda todas as filas e é o que antes se enche.
- Se cambias os nomes ou a orde das columnas, non se pode descargar.
- Responde entre un e dous segundos despois do que ocorre.

## Que se probou nunha placa real

Co firmware 44.01.016: o cable, e os módulos de distancia, luz, temperatura, Humiture, humidade do solo, chama, imán, joystick, deslizador e MQ2. Os demais lense como indica a documentación de Makeblock, pero están por probar. O programa de Python co modelo tamén está probado na placa. Os bloques, tamén, en mBlock na web.
