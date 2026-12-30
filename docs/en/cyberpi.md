# CyberPi (experimental)

> English version of [cyberpi.md](../cyberpi.md). If the two differ, the Spanish version applies.

A Makeblock CyberPi can measure with its sensors and create the rows of a **Numbers (sensors)** project. It works with the board alone or with any combination of modules: you choose the ones you have. The platform prepares the program and you load it with [mBlock](https://ide.mblock.cc). No programming is needed. Afterwards, [you take the trained model to the board](#taking-the-model-to-the-board).

![The “Record with CyberPi” window, in Spanish](../img/manual/30-cyberpi.png)

You need Chrome or Edge on a computer and the USB cable, which must stay connected while you record.

There are [four activities ready to use](activities/cyberpi/README.md): one with the board alone, two with sensors from the kits and one with the Smart Camera.

## Recording the data

1. Create the project's classes. The program carries them inside: if you change them later, download it again.
2. Press the board icon, **Record with CyberPi**, tick your sensors and type how many you have of each.
3. Download the **program** (`.mblock`) and the **reader** (`lector.html`). The same reader works for every project.
4. At ide.mblock.cc, open the `.mblock` from your computer and upload it to the board in **Upload** mode.
5. In mBlock, disconnect the board or close the tab, without unplugging the cable.
6. **Before recording**, open `lector.html` with a double click, press **Connect** and choose the port. The board may restart when connecting, and a restart loses any rows it had.
7. On the board:

   | Control | What it does |
   | --- | --- |
   | **A** | Next page on the sensors screen, then the recording screen. From there, back to the sensors |
   | **Joystick**, up or down | Changes the class |
   | **B** | Records 10 rows, one per second. Hold it to stop |
   | **Joystick**, right | Sends all the rows again, in case the reader says some are missing |

8. In the reader, press **Save CSV**. In the project, press **Import** and choose that file. Each row goes to its class.

**Check the sensors before recording.** A sensor that is not connected shows 0, like one that measures 0, and the board cannot tell them apart. Touch or cover them and see whether the value changes. If it says `FAILS`, that board cannot read the sensor: download the program without it.

**Repeated rows are discarded on import.** Sensors that hardly change (temperature, humidity) may leave few rows. Vary the situation a little while you record.

## What each sensor measures

Each row sums up one second. Fast sensors are read 50 times, and the others share the remaining time.

| Sensor | Columns |
| --- | --- |
| Accelerometer | For each axis: mean, variation, minimum and maximum (`acel_x_media`, `acel_x_var`...), in m/s². And the total force: `acel_fuerza_media` and `acel_fuerza_var` |
| Gyroscope | For each axis: `giro_x_media` and `giro_x_var`... |
| Tilt | `cabeceo` (pitch) and `balanceo` (roll), in degrees |
| Board light and volume | `luz_placa`, `volumen_media` and `volumen_max` (0 to 100) |
| Distance, ultrasonic, light, temperature, soil moisture, flame, slider | One column with the mean |
| Humiture | `aire_temp` and `aire_humedad` |
| Gas (MQ2), magnet, presence, button, touch | 1 if something happened during that second |
| Sound | `sonido_media` and `sonido_max` |
| Joystick, angle, colour, line, movement and science sensor | One column per value |
| Smart Camera | Whether it sees the learned colour (`cam_visto`), where (`cam_x`, `cam_y`) and its size (`cam_ancho`, `cam_alto`). It does not store photos |
| mBot2 | Speed of each wheel |

With two identical modules, the columns of the second one end in `_2`. The maximum is 60 columns.

With the Smart Camera, on the sensors screen hold a brightly coloured object in front of it and press **B** so that it learns the colour.

## Taking the model to the board

The board measures with its sensors and answers on its own, without a computer or internet. It needs the experimental module **CyberPi (mBlock)** (`cyberpi_mblock`), which the administrator installs in *Administration > Modules*.

1. Train with any of the numbers algorithms. **Decision tree** and **Random forest** take the least space.
2. In **4. Downloads**, find **CyberPi (mBlock)**, choose **Python** and download the `.mblock`. To program with blocks, go to [With blocks](#with-blocks).
3. Open it at ide.mblock.cc and upload it to the board in **Upload** mode. The sensors must be the same as when recording.
4. Every second, the screen shows the class and the percentages, and the lights change colour with the class. If the percentage is below 60 %, it says `NOT SURE`.

Hold **A** to see the sensors live, and press **A** again to continue. With the Smart Camera, teach it the colour there with **B**.

### Changing what it does

The part that students can change is at the start of the program:

```python
SEGURIDAD = 60

def al_empezar(clase):
    if clase == "Covered":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)

def en_cada_medida(clase, seguridad, valores):
    pass          # valores["distancia"] is what has just been measured
```

`al_empezar` runs when the class changes, and `en_cada_medida` every second. `"?"` means “I don't know”. If there is an error in that part, the screen shows it and the program starts again after five seconds.

### With blocks

Choose **Blocks** when downloading. The `.zip` has the extension (`emml_modelo.mext`), the model as text (`model.txt`), an example program and a LEEME with the names of the classes and the columns.

1. **Once per Makeblock account:** at [ext.mblock.cc](https://ext.mblock.cc), press **Import data**, choose `emml_modelo.mext` and press **Preview**. The extension is the same for every model.
2. Choose the CyberPi and **Upload** mode. At the start, put **use the model** and paste all the text of `model.txt` into it. The block becomes very wide: that is normal.
3. In a **forever**, put **measure and decide** and **show the answer on the screen**. Upload it.

| Block | What it is for |
| --- | --- |
| **use the model** | Reads the model and waits for its sensors to answer |
| **measure and decide** | Measures for one second and chooses the class |
| **recognised class**, **is the class…?** | The answer. `?` means “I don't know” |
| **has … just started?** | True only in the measurement in which the class changes |
| **confidence**, **percentage of…** | From 0 to 100 |
| **measured value of…** | What that column measured |
| **minimum confidence** | Below it, the answer is “I don't know”. It starts at 60 |
| **show the answer**, **send the measurement over the cable** | On the screen, or to `lector.html` |

If you train again, paste the new text: the rest of the program still works. Until the extension is published, it has to be loaded in each project and does not work without the account where it was installed. `example.mblock` opens correctly in the **Preview** window. The text can take 24 KB at most. A tree takes less than 1 KB.

### Checking that it answers like the platform

Open `lector.html`, connect the board and let it measure. The CSV has the class the board chose, ignoring the minimum confidence. With blocks, you need **send the measurement over the cable**. Upload it in **3. Tests**: the model must get 100 % of the rows right, because the “class” is the board's answer.

### Limits

- The whole program takes 60 KB at most. If it does not fit, the download says so. A forest of 50 trees with 450 very mixed rows takes about 50 KB. **Nearest neighbours** stores every row and fills up first.
- If you change the names or the order of the columns, it cannot be downloaded.
- It answers one to two seconds after something happens.

## What has been tested on a real board

With firmware 44.01.016: the cable, and the distance, light, temperature, Humiture, soil moisture, flame, magnetic, joystick, slider and MQ2 modules. The others are read as Makeblock's documentation says, but are untested. The Python program with the model has also been tested on the board. So have the blocks, in mBlock on the web.
