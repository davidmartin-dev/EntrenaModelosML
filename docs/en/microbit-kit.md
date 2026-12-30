# micro:bit V2 kit (experimental)

> English version of [kit-microbit.md](../kit-microbit.md). If the two differ, the Spanish version applies.

The micro:bit V2, with its expansion board and the modules of the school kit, can measure and create the rows of a **Numbers (sensors)** project. No programming is needed. You can mix the modules of the kit with the sensors already on the board.

You need a computer with Chrome or Edge, a USB data cable and the batteries of the expansion board. If you only want the board's own sensors, [Record with micro:bit](microbit.md) also works.

## Recording the data

1. Create the classes of the project. The program carries them inside: if you change them later, download it again.
2. Press **Record with the micro:bit kit**, tick the modules and sensors, and download the `.zip`. Unzip it.
3. Open `conexiones.html` and connect each module as the table says, with the expansion board switched off and without the USB cable. It can be printed.
4. Switch on the expansion board with its batteries.
5. In [makecode.microbit.org](https://makecode.microbit.org), press **Import > Import File**, choose the `.mkcd` and download it to the board. Then **close that tab**: if it stays open, it keeps the data from the cable.
6. Double-click `lector.html` and press **Connect**. Use each sensor and check that it changes on the graph.
7. Choose the class and record. Each recording is 10 rows, one per second. You can do it from the page or with the buttons:

   | Button | What it does |
   | --- | --- |
   | **B** | Changes the class. The display shows its number |
   | **A** | Records 10 rows. Press it again to stop |
   | **A+B**, twice in a row | Erases what is stored on the board |

8. Press **Save CSV**. In the project, press **Import** and choose that file. Each row goes to its class.

## Measuring away from the computer

The batteries are enough. The rows are stored on the board and stay there even if it is switched off. When you are back, connect the cable and open `lector.html`: they appear on their own. They are also in the `MY_DATA.HTM` file of the MICROBIT drive.

- The download window says roughly how many rows fit: about 1,900 with nine columns.
- **Loading another program on the board erases the rows.** Save them first.

## Where each module goes

With the display on, the micro:bit leaves three analogue pins (P0, P1 and P2) and five digital ones (P16, P15, P14, P13 and P8) free. The program assigns them in order. If they do not all fit, the window says so.

- The signal goes to the pin in the table, **VCC to 3V3** and **GND to GND**. Do not use 5 V: it can damage the micro:bit.
- **Put the batteries in** also when the board is connected over USB. In our tests, the modules only measured well with them.
- Use the same power supply when recording and when recognising.

## What each module measures

Each row summarises one second, with 50 readings (10 for the ultrasonic sensor).

| Module | Pins | Columns |
| --- | --- | --- |
| Joystick (without its button) | 2 analogue | For each axis: mean, variation, minimum and maximum (`joystick_x_media`...) |
| Soil moisture, LDR light, NTC temperature, ambient light, ultraviolet, water level, steam, potentiometer | 1 analogue | `_media` (mean) and `_var` (variation), from 0 to 1023 (`tierra_media`, `ldr_var`...) |
| Vibration and force | 1 analogue | `_media`, `_var` and `_max`, from 0 to 1023 (`vibracion_max`, `apriete_media`...) |
| Ultrasonic | 2 digital | `eco_media`, `eco_min` and `eco_max`, in centimetres, and `eco_cambio`: negative if something gets closer. Without an echo, 400 |
| Reed, light barrier, touch, Hall, line follower, obstacle, presence, limit switch | 1 digital | `_si`: percentage of the second with a signal. `_cambios`: how many times it changed |

The board's sensors give the same columns as in [Record with micro:bit](microbit.md).

- **The board does not know whether a module is connected.** A loose pin gives jumpy numbers. Check them on the graph before recording.
- **In some yes-or-no modules the signal is reversed** (100 when nothing happens). The model does not mind.
- **A yes-or-no module on its own does not need a model:** an “if... then” is enough. Use it together with other sensors.
- **Left out on purpose:** the LM35 temperature and MQ-2 gas sensors, which need more than 3.3 V; the flame sensor, for safety; and the kit's microphone, because the board's own is better.

## If something goes wrong

| What happens | What to do |
| --- | --- |
| The board does not answer | Check that you have loaded the project's program and chosen its port |
| The port cannot be opened, or many lines are missing | Close the MakeCode tab and any other tab with the reader |
| A module does not change on the graph | Check the batteries of the expansion board and the module's three wires |
| The display shows a skull | The memory is full: save the CSV and erase the board |
| Lines are missing | Press **Read again** |

## What has been tested

The program works in the MakeCode simulator together with the reader. It has not been tested yet on a real micro:bit. Earlier, with a test program, soil moisture, LDR, vibration, force, ultrasonic and joystick measured well on a real board. The Reed gave no signal and the NTC barely changed: this program reads the Reed in a different way, and both need checking. The other modules are untested.
