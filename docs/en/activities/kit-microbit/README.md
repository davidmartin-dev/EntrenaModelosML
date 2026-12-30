# Activities with the micro:bit V2 kit (experimental)

> English version of [README.md](../../../actividades/kit-microbit/README.md). If the two differ, the Spanish version is the reference.

Five activities for the school kit. The board measures with the kit's modules and its own sensors, the platform trains the model and the board drives the kit's outputs on its own, without a computer or internet.

| Activity | Sensors | Classes | Level | Sessions | Kit learning situation |
| --- | --- | --- | --- | --- | --- |
| [1. The plant pot that warns you](1-plant-pot.md) | Soil moisture and LDR light | Fine, Needs water, Too much sun | Ages 12-15 | 2-3 | 6, La maceta inteligente |
| [2. The box that knows who touches it](2-box.md) | Accelerometer, vibration and LDR light | At rest, Moved, Knocked, Open | Ages 12-15 | 2-3 | 5, Alarma para una caja secreta |
| [3. Better parking](3-parking.md) | Ultrasonic | Still, Coming slowly, Coming fast, Going away | Ages 13-16 | 2 | 9, Aparcar con el oído |
| [4. Joystick gestures](4-joystick.md) | Joystick | Still, Circle, Zigzag, Shake | Ages 12-16 | 2 | 10, Atrapa la moneda |
| [5. Classroom sounds](5-sounds.md) | Board's microphone, by pitch | Clap, Whistle, Voice, Silence, Classroom noise | Ages 14-18 | 2-3 | New |

Start with number 4, which needs just one module and is recorded in a few minutes. For number 5 the board is enough, although the LED strip looks better.

The kit's learning situations are on the [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html) page (in Spanish), designed for the last year of primary school. There, students write the rules; here, a model learns them, which is why these sheets are for secondary school. Comparing both solutions is the best question on each sheet.

**You need:** per group, the kit with the batteries of the expansion board, a USB data cable and a computer with Chrome or Edge and internet to open MakeCode. The administrator must have installed the “Tree for the micro:bit kit” (`numeros_kit_microbit`) and “micro:bit V2 kit” (`kit_microbit`) modules (see the [kit guide](../../microbit-kit.md)).

## Common steps

1. **Create the project**, of type **Numbers (sensors)**, and the classes, with the exact names on the sheet. The program uses them.
2. **Download the recorder** with **Record with the micro:bit kit**: tick only the sensors on the sheet.
3. **Connect** each module as `conexiones.html` says, with the expansion board off and the USB cable unplugged. Then turn the batteries on, import the `.mkcd` into MakeCode, download it to the board and close that tab.
4. **Check the sensors** on the chart in `lector.html`: when you use one, it has to change.
5. **Record.** Choose the class with **B** and press **A**, or do it from the reader: it records 10 rows, one per second. Do at least **3 rounds per class** and change something in each one.
6. **Import.** Save the CSV in the reader and import it into the project. Repeated rows are discarded.
7. **Record the test rows.** Press **Erase the board** and record **1 more round per class**, preferably with another person. Save this second CSV, but **do not import it**.
8. **Train** with **Tree for the micro:bit kit**, once with one tree and once with the forest.
9. **Measure the hits.** In **3. Tests**, choose a model, tick **Compare with another model** and upload the second CSV. A table shows the hits for each class.
10. **See how it decides** on the model card: which measurement does it ask about first?
11. **Take it to the board.** In **4. Downloads**, download **School micro:bit kit (V2, MakeCode)** and import its `.mkcd`. Its `conexiones.html` sheet says where each output goes. Press **A** on the board to test them.
12. **Add the program.** In MakeCode, press **JavaScript**, delete everything in `main.ts`, paste the program on the sheet and go back to **Blocks**. Press **Download** to load it on the board.

If MakeCode marks a name such as `ClaseML.Still` in red, the class in the project has another name. Type `ClaseML.` and choose the right name from the list. Accents and spaces disappear: “Needs water” is `ClaseML.NeedsWater`.

**If the model fails,** see which classes it confuses and record more rows of those. Then train, download and paste the program again.

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Data | 25 or more different rows per class, with varied situations | Few rows or nearly identical |
| Test | Measures with rows the model has not seen and explains the mistakes | Only looks at the percentage on the model card |
| Program | Works on the board and has a change of their own | Uses the program unchanged |
| Reflection | Compares the model with an “if... then” rule and says when each one is better | Says it fails, without explaining why |
