# micro:bit V2 kit (experimental)

> English version of [kit-microbit.md](../kit-microbit.md). If the two differ, the Spanish version applies.

The micro:bit V2, with its expansion board and the modules of the school kit, can measure and create the rows of a **Numbers (sensors)** project. No programming is needed. You can mix the modules of the kit with the sensors already on the board.

![The “Record with the micro:bit kit” window](../img/guia/en/26-kit-microbit.webp)

You need a computer with Chrome or Edge, a USB data cable and the batteries of the expansion board. If you only want the board's own sensors, [Record with micro:bit](microbit.md) also works.

There are [five activities ready to use](activities/kit-microbit/README.md) for secondary school.

## Recording the data

1. Create the classes of the project. The program carries them inside: if you change them later, download it again.
2. Press the board icon with “+kit”, **Record with the micro:bit kit**, tick the modules and sensors, and download the `.zip`. Unzip it.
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

## Recognising sounds

**Microphone, by pitch (low or high)** is among the board's own sensors and uses no pins. Every second it measures how much of the sound is low and how much is high. It does not record or keep the sound: only these numbers, from 0 to 100, stay on the board and in the CSV.

| Columns | What they say |
| --- | --- |
| `tonos_muy_graves`, `tonos_graves`, `tonos_medios`, `tonos_altos`, `tonos_agudos` and `tonos_muy_agudos` | Percentage of the sound in each range, from very low to very high. The cut-offs are close to 400, 750, 1400, 2200 and 3200 Hz |
| `tonos_fuerza`, `tonos_fuerza_max`, `tonos_fuerza_var` | Mean and maximum strength, and its variation, in the board's own decibels (not those of a sound level meter) |
| `tonos_sonando` | Percentage of the second that sounds almost as loud as the maximum: low for a clap, high for a long beep |

To make it work well:

- **Choose sounds that are different from each other**, such as clap, whistle, voice and silence. For words, use [your own words](microbit.md#your-own-words), which is another type of project.
- **Repeat the sound during the whole recording.** It is 10 rows, one per second: clap at least once in every second.
- **Record 30 rows or more per class**, near and far, and with more than one person.
- **Add a "classroom noise" class** with what you normally hear: chairs, steps and people talking. Without it, the board takes the noise for one of the sounds.
- **The answer arrives one to two seconds later.** A very short sound can be split between two measurements.
- **The MakeCode simulator gives 0 in these columns.** Try it on the board.

## Taking the model to the board

The board measures, decides and moves the kit outputs on its own, without a computer or internet. It needs two experimental modules, which the administrator installs in *Administration > Modules*: **Tree for the micro:bit kit** (`numeros_kit_microbit`) and **micro:bit V2 kit** (`kit_microbit`).

1. In step 2, train with **Tree for the micro:bit kit**. The model details say how much room it takes on the board and warn about problems in the data. The other algorithms use decimals and do not work for this download.
2. In step 4, download **School micro:bit kit** and unzip it.
3. Open `conexiones.html`. Leave the sensors on the same pins and add the outputs you want.
4. Import the `.mkcd` into MakeCode, download it to the board and turn on the batteries.
5. Press button **A**: the board tests the outputs one by one.

The screen shows the class number, or “?” if the confidence is below 60%. The first three classes also turn on the red, yellow and green of the traffic light.

### The outputs

They use the pins the sensors leave free, so they change from one project to another. The table in `conexiones.html` says which ones.

| Output | Pins | Power (red cable) | Block |
| --- | --- | --- | --- |
| Servo | Connectors S1 to S8 on the expansion board | VIN | **move servo** to some degrees |
| Traffic light | 3 | None | **traffic light**: one light |
| Strip of 30 LEDs | 1 | VIN | **strip**: turn on LEDs in a colour |
| Passive buzzer | 1 | 3V3 | **beep**, and the MakeCode music blocks |

- Pins are reserved first for the traffic light, then for the buzzer and last for the strip. If one does not fit, its block does not appear: use fewer sensors.
- **beep** also sounds on the board's own speaker, even without a buzzer.
- If the model uses the microphone, the board hears its own beeps and the noise of the servo.

### The model blocks

**My model** has **when a class starts** and **ends**, **is detected**, **recognised class**, **votes**, **measurement of** a column, **minimum confidence** and **change class after 2 equal measurements**. For example, to open a door: **when** “near” **starts**, **move servo** S8 to 90 degrees.

### Checking that it answers like the platform

![Page showing what the board recognises](../img/guia/en/65-placa-reconoce.webp)

1. Close the MakeCode tab, open the `lector.html` of that download and connect the board. You will see the class, the percentages and the measurements.
2. Change what the sensors measure for a minute and save the CSV. It contains the class the board has chosen.
3. Upload it in step 3, the tests: the total must be 100%. That percentage says that both calculations are the same, not that the model is right.

## If something goes wrong

| What happens | What to do |
| --- | --- |
| The board does not answer | Check that you have loaded the project's program and chosen its port |
| The port cannot be opened, or many lines are missing | Close the MakeCode tab and any other tab with the reader |
| A module does not change on the graph | Check the batteries of the expansion board and the module's three wires |
| The display shows a skull | The memory is full: save the CSV and erase the board |
| Lines are missing | Press **Read again** |
| The servo or the strip does nothing with button A | Its red cable goes to VIN, and the batteries must be on |
| The board always answers the same | Check on the graph that the measurements change and that each sensor is on its pin |

## What has been tested

Recording data, the program with the model and the outputs have been validated on a real micro:bit. Soil moisture, LDR, vibration, force, ultrasonic and joystick measured well on it. With the earlier test program, the Reed gave no signal and the NTC barely changed: it is not confirmed that they work now. The other modules have not been tested one by one.

The microphone by pitch has also been validated on a real micro:bit. On the computer, with recordings from the internet that the model had not heard, it was right about 9 times out of 10 among four sounds (knocks or claps, alarm or siren, laughter and silence).
