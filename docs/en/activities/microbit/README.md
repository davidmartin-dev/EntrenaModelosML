# Activities with micro:bit V2 (experimental)

> English version of [actividades/microbit/](../../../actividades/microbit/). If the two differ, the Spanish version is the reference.

Five activities adapted from the Micro:bit Educational Foundation's [CreateAI projects](https://microbit.org/projects/make-it-code-it/). The board collects the data, the platform trains the model and the board uses it on its own, with no computer or internet.

| Activity | Sensors | Classes | Level (Spanish system) | Sessions |
| --- | --- | --- | --- | --- |
| [1. Exercise timer](1-exercise-timer.md) | Accelerometer | Exercise, No exercise | 1st-2nd ESO (ages 12-14) | 2 |
| [2. Activity timer](2-activity-timer.md) | Accelerometer | Walking, Jumping, Still | 1st-3rd ESO (ages 12-15) | 2 |
| [3. Storytelling friend](3-storytelling-friend.md) | Accelerometer | Jumping, Rolling, Sleeping | 1st-2nd ESO (ages 12-14) | 2-3 |
| [4. Light switch](4-light-switch.md) | Accelerometer and microphone | Clapping, Waving, Still | 2nd-4th ESO (ages 13-16) | 2-3 |
| [5. Sports logger](5-sports-logger.md) | Accelerometer | Still, Walking, Running | 3rd ESO to Bachillerato (ages 14-18) | 3 |

Start with number 1: it has only two classes and is checked with a stopwatch. Number 4 is the hardest, because the gestures are short.

**You need:** per group, a micro:bit V2 with a USB cable, a battery pack and a strap or elastic band, and a computer with internet to open MakeCode. The administrator must have installed the modules “Tree for micro:bit V2” and “micro:bit V2 (MakeCode)” (see the [micro:bit guide](../../microbit.md)).

## Common steps

1. **Create the project**, of type **Numbers (sensors)**, and the classes, with the exact names of the activity. The program uses them.
2. **Download the recording program** with **Record with micro:bit**: one board and only the sensors of the activity. Import it in MakeCode and load it onto the board.
3. **Record.** Put the board in place, choose the class with **B** and press **A**: it records 10 rows, one per second. Do at least **3 runs per class**. Start moving before pressing A, or ask someone else to press it.
4. **Transfer the rows.** Connect the board, download the CSV from **MY_DATA.HTM** and import it into the project. Keep the file.
5. **Record the test rows.** Delete what is stored (**A+B** twice) and record **1 more run per class**, ideally with another person. Download this second CSV, but **do not import it**.
6. **Train** with **Tree for micro:bit V2**, once with a tree and once with the small forest. Read the **Checks** on the model card.
7. **Measure the hits.** In **3. Tests**, choose the model, tick **Compare with another model** and upload the second CSV with **Test a .csv file**. A table shows the hits of each class and, below it, the rows it gets wrong.
8. **Take it to the board.** In **4. Downloads**, download **micro:bit V2 (MakeCode)** and import it in MakeCode.
9. **Add the program.** In MakeCode, press **JavaScript**, delete everything in `main.ts`, paste the program of the activity and go back to **Blocks**. Press **Download** to load it onto the board.

If MakeCode marks a name such as `ClaseML.Jumping` in red, the class in the project has another name. Type `ClaseML.` and choose the right name from the list. Accents and spaces disappear: “No exercise” is `ClaseML.NoExercise`.

**If the model fails,** look at which classes it confuses, delete the badly recorded rows and record more of those classes. Then train, download and paste the program again.

## Comparing with CreateAI

[micro:bit CreateAI](https://createai.microbit.org) does the same with a neural network and only with the accelerometer. Comparing the two tools is a good final activity, and it helps to improve this platform.

CreateAI needs Chrome or Edge, and [one board with Bluetooth or two boards without it](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Use the same classes, the same person, the same position of the board and the same number of recorded seconds in both.
2. Train in both and load each model onto the board, one after the other.
3. Write a shuffled list with 10 repetitions of each class. One person reads it, another makes the movement for 3 seconds and another writes down what the board answers.
4. Repeat the same list with the other model.

| Class | Hits with EntrenaModelosML | “I don't know” | Hits with CreateAI | No answer |
| --- | --- | --- | --- | --- |
| | out of 10 | | out of 10 | |
| | out of 10 | | out of 10 | |
| | out of 10 | | out of 10 | |

With 10 repetitions, a difference of one or two hits may be chance.

For the discussion: which one answers sooner? Which one explains why it decides? Where are the data kept in each one?

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Data | 30 rows or more per class, varied and with the board always in the same position | Few rows or all alike |
| Testing | Measures with rows the model has not seen and explains the errors | Only looks at the percentage on the card |
| Program | Works on the board and has a change of their own | Uses the program unchanged |
| Reflection | Explains what the model cannot recognise and why | Says it fails, without explaining why |
