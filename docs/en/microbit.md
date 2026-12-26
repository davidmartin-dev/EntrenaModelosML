# Recording data with the micro:bit V2 (experimental)

A micro:bit V2 can measure with its sensors and create the rows of a **Numbers (sensors)** project. The platform prepares the program for the board and you load it with [MakeCode](https://makecode.microbit.org). No coding is needed.

![The “Record with micro:bit” window, in Spanish](../img/manual/28-microbit.png)

## With one board

1. Create the project's classes (for example, *Still*, *Walking* and *Jumping*). The program includes them: if you change them later, download it again.
2. Press **Record with micro:bit**, choose the sensors and press **Download program**.
3. At makecode.microbit.org, press **Import**, **Import File** and choose the `.mkcd` file. Then load the program onto the board with **Download**.
4. On the board:

   | Button | What it does |
   | --- | --- |
   | **B** | Changes the class. The display shows its number |
   | **A** | Records 10 rows, one per second. If it is already recording, it stops |
   | **A+B**, twice in a row | Deletes everything stored. The first time it shows “?” |

   The LED in the corner blinks with each row. A tick means it has finished, and a skull means the memory is full.
5. Unplug the board and plug it in again. On the **MICROBIT** drive, open **MY_DATA.HTM** and download the CSV.
6. In the project, press **Import** and choose the CSV. Each row goes to its class.

**Download the CSV before loading another program:** loading a program deletes the stored data.

## With two boards

One board measures and the other, connected to the computer, stores. The measuring board can be worn or attached to an object, and its buttons are free to be used as sensors.

1. Choose **Two boards** and a different radio group for each pair in the classroom.
2. Download both programs and load each one onto its board.
3. Record with the buttons of the storing board. A cross on its display means nothing is arriving from the other one.
4. Download the CSV from the storing board, as above. The rows are also sent over USB: in MakeCode, **Show data Device** and the button that saves the raw text. That `.txt` file can be imported too.

## What each sensor measures

Each row sums up one second with 50 readings, in whole numbers.

| Sensor | Columns |
| --- | --- |
| Accelerometer | For each axis: mean, variation, minimum and maximum (`media_x`, `var_x`, `min_x`, `max_x`...). And the total strength: `fuerza_media` and `fuerza_var`. In thousandths of g: a still board reads about 1000 of strength |
| Microphone | `sonido_media` and `sonido_max` (volume, 0 to 255) and `golpes` (times the volume jumps up). It does not recognise words: for that there is the [wake word](#the-wake-word) |
| Light | `luz` (0 to 255), measured with the display. It only notices strong light: with normal room light it may read 0 |
| Temperature | `temperatura` of the processor, in °C. Usually a little higher than the air |
| Compass | `campo_x`, `campo_y` and `campo_z` (magnetic field, in µT). The board may ask you to calibrate it: tilt it until the display is full |
| Buttons | `boton_a` and `boton_b`: 1 if pressed during that second |
| Logo | `logo`: 1 if touched during that second |

## Training a model for the board

The **Tree for micro:bit V2** algorithm is a separate experimental module: the administrator installs its `.zip` in *Administration > Modules*. It then appears in **2. Build model** in numbers projects.

- **One tree** is drawn in the model details and can be read. **A small forest** combines 10 trees that vote and is usually right more often with gestures.
- The model uses whole numbers, like the board, so that both give the same answer.

Before learning it checks the rows, and it writes the result in the model details, under **Checks**:

| What it looks at | Warns | Stops |
| --- | --- | --- |
| Size | More than 45 KB | More than 100 KB (an empty program leaves about 173 KB free) |
| Rows per class | Fewer than 20, or one class with more than three times another | Fewer than 5 |
| Columns | More than 18, or one that never changes | If they are not those of a micro:bit |
| Values | | With decimals or impossible for the sensor |
| Place | If the model relies on light, temperature or the compass and there are other sensors | |

The size is an estimate, fitted with the official compiler. The model can be used in **Tests** and also downloaded for TurboWarp, App Inventor, Python and HTML.

## Taking the model to the board

The **micro:bit V2 (MakeCode)** exporter is another experimental module: the administrator installs its `.zip` in *Administration > Modules*. It only appears for models trained with the algorithm above.

1. In **4. Downloads**, choose the model and download **micro:bit V2 (MakeCode)**.
2. In makecode.microbit.org, press **Import**, **Import File** and choose the `.mkcd`. Connect the board and press **Download**.
3. Use the board as you did when recording the rows. The screen shows the number of the class, or “?” if the model is not sure.

![The project open in MakeCode](../img/manual/29-microbit-makecode.png)

The board measures for one second, decides and measures again, with no computer or internet. The blocks are in the **My model** group:

| Block | What it is for |
| --- | --- |
| **when** a class **starts** | Do something when the board starts recognising it |
| **when** a class **ends** | Do something when it stops recognising it. Gives the **duration** in milliseconds |
| a class **is detected** | Use it inside an “if” |
| **recognised class** and **votes** | Show them, send them by radio or save them |
| **minimum confidence** | With fewer votes, the answer is **I don't know**. It starts at 60 out of 100 |
| **change class after 2 equal measurements** | Avoid changes caused by a single second. The board takes longer to answer |
| **write each measurement to USB** | See the class, the confidence and the columns, and compare the answer with the one in **Tests** |

- “I don't know” appears when the votes are split. With something it has never seen, the model can be wrong and very confident: also record a class with other things.
- If you train again, download the project again. The blocks you have added are not copied to the new one.
- If the model uses the microphone, the board hears itself when the program plays a sound.

### The wake word

When you download **micro:bit V2 (MakeCode)** you can choose the **wake word** “música” (Spanish for “music”). The project then includes the block **on hearing “música”**, in the **Word** group. It works at the same time as your model and without the internet.

- The word comes already trained, with Spanish speakers, and cannot be swapped for another one.
- **It is not always right.** In the test with one board it heard 18 out of 20. With recordings of other voices it heard between 80 and 85 out of 100, and it heard the word by mistake about once per hour of speech. Do not use it for anything important.
- If it does not hear the word, lower the minimum confidence or move closer to the board. If it goes off by itself, raise it to 80.
- The board listens all the time, but it does not store or send the sound.
- It uses almost a third of the processor and about 50 KB. The first download takes longer, because MakeCode has to compile that part over the internet.
- In the simulator the block does nothing: you have to try it on the board.

The network was trained with [Multilingual Spoken Words](https://mlcommons.org/datasets/multilingual-spoken-words/), by MLCommons (CC-BY 4.0).

There are [five ready-made activities](activities/microbit/README.md), adapted from the CreateAI ones, with their program ready to paste.

## Tips

- Choose only the sensors you need. With fewer columns, more rows fit and the model is easier to understand.
- Always use the same sensors in a project: every row must have the same columns.
- The platform discards repeated rows. With sensors that change little, such as temperature alone, few will remain.
- Record each class several times, with different people and the board placed the same way.
- The micro:bit V1 does not work: it has no data logging, microphone or touch logo.

## Your own CSV with a “class” column

**Import** accepts any CSV with a header and a column called `class` (or `clase`, `classe`, `Klasse`, `klasea`, `etiqueta` or `label`) in any position. Classes that do not exist are created.
