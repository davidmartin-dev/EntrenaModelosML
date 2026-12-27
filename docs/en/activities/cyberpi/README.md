# Activities with CyberPi (experimental)

> English version of [actividades/cyberpi/](../../../actividades/cyberpi/). If the two differ, the Spanish version is the reference.

Four activities for the Makeblock CyberPi. The board collects the data, the platform trains the model and the board uses it on its own, without a computer or internet. Each sheet has the program with blocks and in Python: choose one.

| Activity | Equipment | Classes | Level | Sessions |
| --- | --- | --- | --- | --- |
| [1. Exercise timer](1-exercise-timer.md) | The board alone | Exercise, Rest | Ages 12-14 | 2 |
| [2. The guarded box](2-guarded-box.md) | Distance and light | Closed, Open, Hand inside | Ages 12-15 | 2 |
| [3. Do I water the plant?](3-watering.md) | Soil moisture and light | Water, Wait, Do not water | Ages 13-16 | 2-3 |
| [4. Commands with a coloured object](4-colour-commands.md) | Smart Camera | Left, Right, Near, Nothing | Ages 14-18 | 3 |

Start with number 1, which needs no modules. Number 4 is **untested with a real Smart Camera**: try it yourself before taking it to class.

**Do you have other sensors?** Swap the ones on the sheet. The recording program and the model adapt to the ones you choose. Use one that clearly changes from one class to another.

**You need:** per group, a CyberPi with a USB cable, the modules on the sheet and a computer with Chrome or Edge and internet to open mBlock. To use the board without a cable, a battery. The administrator must have installed the “CyberPi (mBlock)” module (see the [CyberPi guide](../../cyberpi.md)).

**To program with blocks**, the teacher first installs the extension with a Makeblock account (see [With blocks](../../cyberpi.md#with-blocks)). Until it is published, it only works with the account that installed it. With Python, no account is needed to open the project.

## Common steps

1. **Create the project**, of type **Numbers (sensors)**, and the classes, with the exact names on the sheet. The program uses them.
2. **Download the recorder** with **Record with CyberPi**: tick only the sensors on the sheet. Download `lector.html` too.
3. **Upload the recorder** from ide.mblock.cc, in **Upload** mode. Disconnect the board in mBlock, without unplugging the cable, and connect it in `lector.html`.
4. **Check the sensors** on the screen. A sensor that is not connected shows 0: touch or cover it and see whether it changes.
5. **Record.** Choose the class with the joystick and press **B**: it records 10 rows, one per second. Do at least **3 rounds per class**, and change something in each one. Repeated rows are discarded when importing.
6. **Import.** Save the CSV in the reader and import it into the project.
7. **Record the test rows.** Unplug the cable and plug it in again so that the board starts from scratch, reload the reader page, connect and record **1 more round per class**, preferably with another person. Save this second CSV, but **do not import it**.
8. **Train** with **Decision tree** and with **Random forest**.
9. **Measure the hits.** In **3. Tests**, choose a model, tick **Compare with another model** and upload the second CSV. A table shows the hits for each class.
10. **Take it to the board.** In **4. Downloads**, find **CyberPi (mBlock)** and choose **Python** or **Blocks**.
    - **Python:** open the `.mblock` and replace `al_empezar` and `en_cada_medida` with the ones on the sheet. Do not touch the rest.
    - **Blocks:** open mBlock with the extension, build the program on the sheet and paste the text of `model.txt` into **use the model**.

If the board shows the right class but your program does nothing, check how you typed the name. In Python it has no accents, as shown on the screen.

**If the model fails,** see which classes it confuses and record more rows of those. Then train and take the model to the board again.

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Data | 25 or more different rows per class, with varied situations | Few rows or nearly identical |
| Test | Measures with rows the model has not seen and explains the mistakes | Only looks at the percentage on the model card |
| Program | Works on the board and has a change of their own | Uses the program unchanged |
| Reflection | Explains what the model cannot recognise and why | Says it fails, without explaining why |
