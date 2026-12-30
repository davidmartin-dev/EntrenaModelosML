# Activities with the Arduino UNO R4 WiFi kit (experimental)

> English version of [README.md](../../../actividades/kit-arduino/README.md). If the two differ, the Spanish version is the reference.

Four activities for the school kit. The board measures with the kit's modules, the platform trains the model and the board uses it on its own, without a computer or internet.

| Activity | Sensors | Classes | Level | Sessions | Kit learning situation |
| --- | --- | --- | --- | --- | --- |
| [1. The cube that knows itself](1-cube.md) | Accelerometer | Face 1 to Face 6, Shake | Ages 12-15 | 2-3 | 6, El cubo inteligente |
| [2. How is the classroom?](2-classroom.md) | Light and sound by pitch | Empty, Quiet work, Group work, Break | Ages 13-16 | 2-3 | 2, Medidor de luz del aula |
| [3. Is the machine all right?](3-machine.md) | Accelerometer and sound by pitch | Stopped, Normal, Unbalanced | Ages 15-18 | 3 | New |
| [4. What is that sound?](4-sounds.md) | Sound by pitch | Clap, Whistle, Voice, Silence, Classroom noise | Ages 14-18 | 2-3 | New |

Start with number 1: it uses a single sensor and you can check it at a glance.

The kit's learning situations are on the [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html) page (in Spanish). There, students write the rules; here, a model learns them. Comparing both solutions is the best question on each sheet.

**You need:** per group, the kit, a USB data cable and a computer with the Arduino IDE and Chrome or Edge. To use the board without a cable, a USB power bank. The administrator must have installed the “Tree for the Arduino kit” (`numeros_kit_arduino`) and “Arduino UNO R4 WiFi kit” (`kit_arduino`) modules (see the [kit guide](../../arduino-kit.md)).

## Common steps

1. **Create the project**, of type **Numbers (sensors)**, and the classes, with the names and in the order on the sheet. The program uses them.
2. **Download the recorder** with **Record with the Arduino kit**: tick only the sensors on the sheet, plus the potentiometer, the push button and the screen if you have them.
3. **Connect** each module as `conexiones.html` says, with the board unplugged, and upload the program.
4. **Check the sensors** on the chart in `lector.html`: if you move or cover one, it has to change.
5. **Record.** Choose the class and record: it is 10 rows, one per second. Do at least **3 rounds per class** and change something in each one.
6. **Import.** Save the CSV in the reader and import it into the project. Repeated rows are discarded.
7. **Record the test rows.** Press **Erase the board** and record **1 more round per class**, preferably with another person. Save this second CSV, but **do not import it**.
8. **Train** with **Tree for the Arduino kit**, once with one tree and once with the forest.
9. **Measure the hits.** In **3. Tests**, choose a model, tick **Compare with another model** and upload the second CSV. A table shows the hits for each class.
10. **See how it decides** on the model card: which measurement does it ask about first?
11. **Take it to the board.** In **4. Downloads**, download **School Arduino kit (UNO R4 WiFi)**. In “your part” of the program, replace `alEmpezar` and `enCadaMedida` with the ones on the sheet. Do not touch the rest.

If the IDE says that a name such as `CLASE_SHAKE` does not exist, the class in the project has another name. The right names are on the `enum` line of the program, without accents or spaces.

**If the model fails,** see which classes it confuses and record more rows of those. Then train and take the model to the board again.

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Data | 25 or more different rows per class, with varied situations | Few rows or nearly identical |
| Test | Measures with rows the model has not seen and explains the mistakes | Only looks at the percentage on the model card |
| Program | Works on the board and has a change of their own | Uses the program unchanged |
| Reflection | Compares the model with an “if... then” rule and says when each one is better | Says it fails, without explaining why |
