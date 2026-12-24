# Activity 4. What am I doing? A movement detector

> English version of [04-movimientos-sensores.md](../../actividades/04-movimientos-sensores.md). If the two differ, the Spanish version is the reference.

**Level:** 3rd-4th ESO, Bachillerato and vocational training (ages 14-18) · **Duration:** 3 sessions of 50 minutes · **Grouping:** groups of 3 · **Project type:** numbers (sensors)

Each group measures with an accelerometer how a person moves (still, walking, running or jumping), trains a decision tree that recognises it and takes it to the board, which says live which movement it is seeing. Unlike images or sounds, here the data are **numbers that the students themselves decide to measure**: what to summarise from each second is part of the problem.

## Objectives

- Understand that a model learns from measurements, and that choosing what to measure (the *columns*) matters as much as the algorithm.
- Read a decision tree: which question it asks at each step and why.
- Relate the importance of each column to what happens physically.
- Take a model to a microcontroller and test it with real data.

## Preparation

- One **Numbers (sensors)** project per group.
- Per group: an **ESP32** board (or Raspberry Pi Pico) with **MicroPython**, an **MPU6050** accelerometer, wires, a USB cable and a USB power bank or a long cable. A computer with [Thonny](https://thonny.org).
- The measuring program [`ejemplos/numeros_movimiento/medir.py`](../../../ejemplos/numeros_movimiento/medir.py). Every second it writes a row with 5 numbers: the mean of each axis (`media_x`, `media_y`, `media_z`), how much the acceleration varies (`variacion`) and its highest value (`pico`).
- **Without boards:** the [`ejemplos/numeros_movimiento`](../../../ejemplos/numeros_movimiento) dataset has 40 rows per class with the same columns. The data are **simulated**: they are fine for sessions 1 and 2, but not for drawing conclusions about real movements. Import them by dragging the four `.csv` files into the editor, one into each class.

MPU6050 wiring: VCC to 3V3, GND to GND, SDA to pin 21 and SCL to pin 22 of the ESP32 (on the Pico, SDA to GP0 and SCL to GP1, changing the `I2C_BUS` line in `medir.py`).

Project instructions (copy and paste; class names can be in your language):

```markdown
## Challenge: what am I doing?

Create four classes: **still**, **walking**, **running** and **jumping**.

1. Fasten the board to your waist, always the same way (same position and orientation).
2. With `medir.py` in Thonny, measure **at least 30 seconds of each movement**. Each second is one row.
3. Paste the rows into their class. The first line in the shell has the column names: set them with *Change the column names*.
4. Train with *Decision tree* and look at the tree in the model sheet. Write down which question it asks first.
5. Download it for **MicroPython** and make the board say live what you are doing.
```

## Session 1: measuring

1. **(10 min) Warm-up.** Ask: how does a sports watch know you are running? Draw on the board what an accelerometer would measure standing still (gravity, 9.8 m/s², downwards) and when jumping (big ups and downs). Introduce the five columns: not every measurement is kept, but a **summary of each second**.
2. **(10 min) Set-up.** Each group wires the MPU6050, opens `medir.py` in Thonny and runs it with the board still on the table. `media_z` should be close to 9.8 (or -9.8, depending on how the sensor sits) and `variacion` small.
3. **(20 min) Measuring.** One person in the group wears the board at the waist; another controls Thonny; the third notes what is measured and when. For each movement: run, move for 30-40 seconds, stop, copy the rows and paste them into their class. Drop the first and last rows, when the person wasn't moving yet.
4. **(10 min) First look.** In the editor, compare the rows of *still* and *jumping*. Which column changes most? Write a prediction: "the model will mostly use the column...".

## Session 2: training and understanding

1. **(10 min) Train.** In **2. Build model**, with *Decision tree*. It takes a second. Open the model sheet.
2. **(15 min) Read the tree.** The sheet draws the tree: each box is a question like "variacion ≤ 1.2?". Follow it with one row of each class. Questions:
   - Which question does it ask first? Does it match your prediction?
   - What does the **importance of each column** say? Is there one at 0 %? Why doesn't it help?
3. **(10 min) Compare algorithms.** Also train *Random forest* and *Nearest neighbours*. Compare the hits and the confusion matrix. Which two movements are mixed up most? Does that make sense physically?
4. **(15 min) Test.** In **3. Tests**, type made-up rows: what does it take for the model to say *running*? Also test rows measured again with the board (with several lines, each one is tested).

## Session 3: the detector on the board

1. **(15 min) Download.** In **4. Downloads → MicroPython**, download the .zip and follow the **Instructions**: copy the model module and `main.py` to the board with Thonny. Copy `medir.py` too.
2. **(10 min) Live sensors.** In `main.py`, change the line `leer_sensores = None` to:

   ```python
   from medir import leer_sensores
   ```

   That way `main.py` uses the same function that measured the data: rows are computed the same way when learning and when recognising. Run `main.py`: every second it writes the movement and its confidence.
3. **(15 min) Put it to the test.** With the board at the waist (and the power bank, if there is one), each group tests the four movements and others it didn't measure: climbing stairs, sitting down, dancing. What does it say? With what confidence?
4. **(10 min) Class discussion.**
   - If you put the board upside down or in a pocket, is it still right? Why?
   - Does one group's model work with a person from another group?
   - Which column would you add to tell *climbing stairs* from *walking*?
   - A sports watch does exactly this. What data about you is it storing?

## Going further

- Add a new class (*stairs*, *cycling*) and measure it.
- Change the summary: measure 2 seconds instead of 1 (`MEDIDAS = 100`), or add a column (for example, the lowest value). Everything has to be measured again, because the columns change.
- Turn on an LED or move a servo according to the recognised movement.
- With Arduino instead of MicroPython: the **ESP32-S3** target with the input "The board's sensors" generates `sensores.h`, with a `leerSensores()` function to complete with the same calculation.

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Data | 4 classes with 30 rows or more, always measured the same way | Few rows or board in different positions |
| Understanding | Explains the tree's questions and the columns' importance | Reads the hit percentage without interpreting it |
| Comparison | Compares algorithms with the confusion matrix | Tries a single algorithm |
| Board | The detector works live on the board | Only tests on the website |
| Reflection | Relates the errors to physics and to how it was measured | Doesn't explain the errors |
