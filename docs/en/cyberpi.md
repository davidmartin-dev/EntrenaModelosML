# Recording data with CyberPi (experimental)

> English version of [cyberpi.md](../cyberpi.md). If the two differ, the Spanish version applies.

A Makeblock CyberPi can measure with its sensors and create the rows of a **Numbers (sensors)** project. It works with the board alone or with any combination of modules: you choose the ones you have. The platform prepares the program and you load it with [mBlock](https://ide.mblock.cc). No programming is needed.

![The “Record with CyberPi” window, in Spanish](../img/manual/30-cyberpi.png)

You need Chrome or Edge on a computer and the USB cable, which must stay connected while you record.

## Steps

1. Create the project's classes. The program carries them inside: if you change them later, download it again.
2. Press **Record with CyberPi**, tick your sensors and type how many you have of each.
3. Download the **program** (`.mblock`) and the **reader** (`lector.html`). The same reader works for every project.
4. At ide.mblock.cc, open the `.mblock` from your computer and upload it to the board in **Upload** mode.
5. In mBlock, disconnect the board or close the tab, without unplugging the cable.
6. **Before recording**, open `lector.html` with a double click, press **Connect** and choose the port. The board restarts when connecting, and a restart loses any rows it had.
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

## What has been tested on a real board

With firmware 44.01.016: the cable, and the distance, light, temperature, Humiture, soil moisture, flame, magnetic, joystick, slider and MQ2 modules. The others are read as Makeblock's documentation says, but are untested.
