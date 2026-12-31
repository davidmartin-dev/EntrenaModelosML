# CyberPi (experimental)

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../cyberpi.md), val l'original.

Una CyberPi de Makeblock pot mesurar amb els seus sensors i crear les files d'un projecte de **Nombres (sensors)**. Serveix amb la placa sola o amb qualsevol combinació de mòduls: tries els que tinguis. La plataforma prepara el programa i tu el carregues amb [mBlock](https://ide.mblock.cc). No cal programar. Després, [portes el model entrenat a la placa](#portar-el-model-a-la-placa).

![Finestra «Registrar amb CyberPi»](../img/guia/ca/23-cyberpi.webp)

Necessites Chrome o Edge en un ordinador i el cable USB, que ha d'estar connectat mentre graves.

Hi ha [quatre activitats preparades](activities/cyberpi/README.md): una només amb la placa, dues amb sensors dels kits i una amb la Smart Camera.

## Registrar les dades

1. Crea les classes del projecte. El programa les porta a dins: si després les canvies, torna a descarregar-lo.
2. Prem la icona de la placa, **Registrar amb CyberPi**, marca els teus sensors i escriu quants en tens de cadascun.
3. Descarrega el **programa** (`.mblock`) i el **lector** (`lector.html`). El lector serveix per a tots els projectes.
4. A ide.mblock.cc, obre el `.mblock` des de l'ordinador i puja'l a la placa en mode **Pujar**.
5. A mBlock, desconnecta la placa o tanca la pestanya, sense treure el cable.
6. **Abans de gravar**, obre `lector.html` amb doble clic, prem **Connectar** i tria el port. La placa es pot reiniciar en connectar, i llavors perd les files que tingués.
7. A la placa:

   | Control | Què fa |
   | --- | --- |
   | **A** | Passa de pàgina a la pantalla de sensors i va a la de gravar. Des d'allà, torna als sensors |
   | **Joystick**, amunt o avall | Canvia de classe |
   | **B** | Grava 10 files, una per segon. Mantén-lo premut per aturar |
   | **Joystick**, a la dreta | Envia una altra vegada totes les files, per si el lector avisa que en falta alguna |

8. Al lector, prem **Desar CSV**. Al projecte, prem **Importar** i tria aquest fitxer. Cada fila va a la seva classe.

**Comprova els sensors abans de gravar.** Un sensor que no està connectat marca 0, igual que un que mesura 0, i la placa no els pot distingir. Toca'ls o tapa'ls i mira si en canvia el valor. Si posa `FALLA`, aquella placa no pot llegir el sensor: descarrega el programa sense ell.

**Les files repetides es descarten en importar.** Amb sensors que gairebé no canvien (temperatura, humitat) en poden quedar poques. Varia una mica la situació mentre graves.

## Què mesura cada sensor

Cada fila resumeix un segon. Els sensors ràpids es llegeixen 50 vegades, i els altres es reparteixen el temps que queda.

| Sensor | Columnes |
| --- | --- |
| Acceleròmetre | Per a cada eix: mitjana, variació, mínim i màxim (`acel_x_media`, `acel_x_var`...), en m/s². I la força total: `acel_fuerza_media` i `acel_fuerza_var` |
| Giroscopi | Per a cada eix: `giro_x_media` i `giro_x_var`... |
| Inclinació | `cabeceo` i `balanceo`, en graus |
| Llum i volum de la placa | `luz_placa`, `volumen_media` i `volumen_max` (de 0 a 100) |
| Distància, ultrasons, llum, temperatura, humitat del sòl, flama, lliscador | Una columna amb la mitjana |
| Humiture | `aire_temp` y `aire_humedad` |
| Gas (MQ2), imant, presència, botó, tàctil | 1 si ha passat alguna cosa durant aquell segon |
| So | `sonido_media` y `sonido_max` |
| Joystick, angle, color, línia, moviment i sensor de ciències | Una columna per dada |
| Smart Camera | Si veu el color après (`cam_visto`), on (`cam_x`, `cam_y`) i la seva mida (`cam_ancho`, `cam_alto`). No desa fotos |
| mBot2 | Velocitat de cada roda |

Amb dos mòduls iguals, les columnes del segon acaben en `_2`. El màxim són 60 columnes.

Amb la Smart Camera, a la pantalla de sensors posa al davant un objecte d'un color viu i prem **B** perquè l'aprengui.

## Portar el model a la placa

La placa mesura amb els seus sensors i respon sola, sense ordinador ni internet. Cal el mòdul experimental **CyberPi (mBlock)** (`cyberpi_mblock`), que instal·la l'administració a *Administració > Mòduls*.

1. Entrena amb qualsevol algorisme de nombres. **Arbre de decisió** i **Bosc aleatori** són els que menys ocupen.
2. A **4. Baixades**, busca **CyberPi (mBlock)**, tria **Python** i descarrega el `.mblock`. Per programar amb blocs, ves a [Amb blocs](#amb-blocs).
3. Obre'l a ide.mblock.cc i puja'l a la placa en mode **Pujar**. Els sensors han de ser els mateixos que en gravar.
4. Cada segon, la pantalla mostra la classe i els percentatges, i els llums canvien de color amb la classe. Si el percentatge no arriba al 60 %, posa `NO LO SE`.

Mantén premut **A** per veure els sensors en directe, i prem **A** una altra vegada per continuar. Amb la Smart Camera, ensenya-li allà el color amb **B**.

### Canviar el que fa

Al principi del programa hi ha la part que pot canviar l'alumnat:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Tapado":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] és el que s'acaba de mesurar
```

`al_empezar` s'executa en canviar de classe, i `en_cada_medida`, cada segon. `"?"` és «no ho sé». Si hi ha un error en aquesta part, la pantalla el mostra i el programa torna a començar al cap de cinc segons.

### Amb blocs

Tria **Blocs** en descarregar. El `.zip` porta l'extensió (`emml_modelo.mext`), el model com a text (`model.txt`), un programa d'exemple i un LEEME amb els noms de les classes i les columnes.

1. **Una vegada per compte de Makeblock:** a [ext.mblock.cc](https://ext.mblock.cc), prem **Import data**, tria `emml_modelo.mext` i prem **Preview**. L'extensió és la mateixa per a tots els models.
2. Tria la CyberPi i el mode **Pujar**. En començar, posa **fer servir el model** i enganxa-hi tot el text de `model.txt`. El bloc queda molt ample: és normal.
3. En un **per sempre**, posa **mesurar i decidir** i **mostrar la resposta a la pantalla**. Puja'l.

| Bloc | Per a què serveix |
| --- | --- |
| **fer servir el model** | Llegeix el model i espera que responguin els seus sensors |
| **mesurar i decidir** | Mesura un segon i tria la classe |
| **classe reconeguda**, **la classe és…?** | La resposta. `?` és «no ho sé» |
| **acaba de començar…?** | Cert només en la mesura en què canvia la classe |
| **seguretat**, **percentatge de…** | De 0 a 100 |
| **valor mesurat de…** | El que ha mesurat aquella columna |
| **seguretat mínima** | Amb menys, la resposta és «no ho sé». Comença en 60 |
| **mostrar la resposta**, **enviar la mesura pel cable** | A la pantalla, o cap a `lector.html` |

Si tornes a entrenar, enganxa el text nou: la resta del programa serveix igual. Mentre l'extensió no estigui publicada, cal carregar-la a cada projecte i no funciona sense el compte en què es va instal·lar. `exemple.mblock` s'obre bé a la finestra de **Preview**. El text pot ocupar 24 KB com a màxim. Un arbre ocupa menys d'1 KB.

### Comprovar que respon igual que la plataforma

Obre `lector.html`, connecta la placa i deixa-la mesurar. El CSV porta la classe que ha triat la placa, sense tenir en compte la seguretat mínima. Amb blocs, cal **enviar la mesura pel cable**. Puja'l a **3. Proves**: el model ha d'encertar el 100 % de les files, perquè la «clase» és la resposta de la placa.

### Límits

- El programa sencer ocupa 60 KB com a màxim. Si no hi cap, la baixada ho diu. Un bosc de 50 arbres amb 450 files molt barrejades ocupa uns 50 KB. **Veïns més propers** desa totes les files i és el que abans s'omple.
- Si canvies els noms o l'ordre de les columnes, no es pot descarregar.
- Respon entre un i dos segons després del que passa.

## Què s'ha provat en una placa real

Amb el firmware 44.01.016: el cable, i els mòduls de distància, llum, temperatura, Humiture, humitat del sòl, flama, imant, joystick, lliscador i MQ2. Els altres es llegeixen com indica la documentació de Makeblock, però estan per provar. El programa de Python amb el model també està provat a la placa. Els blocs, també, a mBlock al web.
