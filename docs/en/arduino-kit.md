# Arduino UNO R4 WiFi kit (experimental)

> English version of [kit-arduino.md](../kit-arduino.md). If the two differ, the Spanish version applies.

The Arduino UNO R4 WiFi, with the expansion board and the modules of the school kit, can measure and create the rows of a **Numbers (sensors)** project. No programming is needed. The rows are stored on the board, so you can measure away from the computer.

![The “Record with the Arduino kit” window, in Spanish](../img/manual/31-kit-arduino.png)

You need a computer with the [Arduino IDE](https://www.arduino.cc/en/software), Chrome or Edge, and a USB data cable.

## Recording the data

1. Create the project's classes. The program carries them inside: if you change them later, download it again.
2. Press **Record with the Arduino kit**, tick the sensors you have and download the `.zip`. Unzip it.
3. Open `conexiones.html` and connect each module to its port, with the board unpowered. It can be printed.
4. Install the libraries in the list, open `datos_kit_arduino.ino` and upload it to the board. Close the Serial Monitor.
5. Double-click `lector.html` and press **Connect**. Touch or cover each sensor and see whether it changes on the chart.
6. Choose the class and record. Each recording is 10 rows, one per second. You can do it from the page or on the board:

   | Module | What it does |
   | --- | --- |
   | **Potentiometer** (A1) | Chooses the class |
   | **Push button** (D2) | Records 10 rows. Press it again to stop |
   | **OLED screen** (I2C) | Shows the class, the stored rows and the measurements |
   | **LED** (D3) and **buzzer** (D5) | Signal the start and the end |

7. Press **Save CSV**. In the project, press **Import** and choose that file. Each row goes to its class.

The modules in the table are optional. If you do not have the potentiometer or the push button, **untick them** when downloading: an unconnected button can give false presses. The matrix on the board itself shows the number of the class, and a cross if a sensor is missing.

## Measuring away from the computer

Power the board with a USB battery and record with the potentiometer and the push button. When you are back, connect the cable and open `lector.html`: the rows appear on their own. After saving the CSV, press **Erase the board** to make room.

- The rows stay on the board even if it is switched off or unplugged.
- With the accelerometer, 272 fit. With all five sensors, 177. The download window says how many fit with the ones you choose.
- If you upload a program with other sensors or other classes, the previous rows are erased when you start recording. Save them first.

## What each sensor measures

Each row sums up one second, with 50 readings.

| Sensor | Port | Columns |
| --- | --- | --- |
| Accelerometer | I2C | For each axis: mean, variation, minimum and maximum (`eje_x_media`, `eje_x_var`...), in m/s². And the total force: `eje_total_media` and `eje_total_var` |
| Sound | A2 | `ruido_media`, `ruido_var` and `ruido_max`, from 0 to 1023: how much the signal goes up and down every 20 milliseconds |
| Light | A0 | `brillo_media` and `brillo_var`, from 0 to 1023 |
| Temperature and humidity | D4 | `ambiente_temp` (°C) and `ambiente_humedad` (%) |
| Pressure | I2C | `presion_aire` (hPa) |

- **Sound is only the noise level.** It can tell apart silence, claps or a steady noise, not words.
- **If the accelerometer, the pressure or the temperature sensor does not answer,** the board says so and does not record. It cannot tell with light and sound: check them on the chart.
- **Repeated rows are discarded when importing.** Temperature, humidity and pressure change slowly: use them together with other sensors.

## If something fails

| What happens | What to do |
| --- | --- |
| The board does not answer | Check that you have uploaded the project's program and chosen its port |
| The port cannot be opened | Close the Serial Monitor and any other tab with the reader |
| A library is missing when uploading | Install it from *Tools > Manage Libraries*, with its dependencies |
| Lines are missing | Press **Read again** |

## What has been tested

This program has been compiled for the board and run on a simulated board. On a real Arduino, an earlier program has confirmed that the light, sound, potentiometer, push button, accelerometer and screen answer, and that the memory is kept. Temperature and humidity, and pressure, are still to be tested.
