# Arduino UNO R4 WiFi kit (experimental)

> English version of [kit-arduino.md](../kit-arduino.md). If the two differ, the Spanish version applies.

The Arduino UNO R4 WiFi, with the expansion board and the modules of the school kit, can measure and create the rows of a **Numbers (sensors)** project. No programming is needed. The rows are stored on the board, so you can measure away from the computer.

![The “Record with the Arduino kit” window](../img/guia/en/24-kit-arduino.webp)

You need a computer with the [Arduino IDE](https://www.arduino.cc/en/software), Chrome or Edge, and a USB data cable.

There are [four activities ready to use](activities/kit-arduino/README.md) for secondary school.

## Recording the data

1. Create the project's classes. The program carries them inside: if you change them later, download it again.
2. Press the board icon with “+kit”, **Record with the Arduino kit**, tick the sensors you have and download the `.zip`. Unzip it.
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

![Board data reader](../img/guia/en/25-lector-placa.webp)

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
| Sound by pitch | A2 | Ten `bandas_` columns, explained [below](#recognising-sounds) |
| Light | A0 | `brillo_media` and `brillo_var`, from 0 to 1023 |
| Temperature and humidity | D4 | `ambiente_temp` (°C) and `ambiente_humedad` (%) |
| Pressure | I2C | `presion_aire` (hPa) |

- **Sound (noise) is only the level.** It says whether it is quiet or loud. To know what is sounding, use sound by pitch.
- **If the accelerometer, the pressure or the temperature sensor does not answer,** the board says so and does not record. It cannot tell with light and sound: check them on the chart.
- **Repeated rows are discarded when importing.** Temperature, humidity and pressure change slowly: use them together with other sensors.

## Recognising sounds

**Sound by pitch (low or high)** uses the same sound module, on A2. Every second it measures how much of the sound is low and how much is high. It does not record or keep the sound: only these numbers stay on the board and in the CSV.

| Columns | What they say |
| --- | --- |
| `bandas_muy_graves`, `bandas_graves`, `bandas_medios`, `bandas_altos`, `bandas_agudos` and `bandas_muy_agudos` | Percentage of the sound in each range, from very low to very high. They add up to 100. The cut-offs are close to 400, 750, 1400, 2300 and 3300 Hz |
| `bandas_fuerza`, `bandas_fuerza_max`, `bandas_fuerza_var` | Mean and maximum strength, and its variation, in the board's own decibels (not those of a sound level meter) |
| `bandas_sonando` | Percentage of the second that sounds almost as loud as the maximum: low for a clap, high for a long beep |

To make it work well:

- **Choose sounds that are different from each other**, such as clap, whistle, voice and silence. It cannot tell two words apart.
- **Repeat the sound during the whole recording.** It is 10 rows, one per second: clap at least once in every second.
- **Record 30 rows or more per class**, near and far, and with more than one person.
- **Add a "classroom noise" class** with what you normally hear: chairs, steps and people talking. Without it, the board takes the noise for one of the sounds.
- **The answer arrives one to two seconds later.** A very short sound can be split between two measurements.

With this sensor the program with the model does not beep when the class changes, because it would hear itself. Use the LED.

## Taking the model to the board

The board measures and answers on its own, without a computer or internet. It needs two experimental modules, which the administrator installs in *Administration > Modules*: **Tree for the Arduino kit** (`numeros_kit_arduino`) and **Arduino UNO R4 WiFi kit** (`kit_arduino`).

1. In step 2, train with **Tree for the Arduino kit**. The model details say how much room it takes on the board and warn about problems in the data. The other number algorithms also work.
2. In step 4, download **Arduino UNO R4 WiFi kit** and unzip it.
3. With the same modules connected, upload the program `kit_….ino` to the board. It uses the same libraries as for recording.

Every second, the matrix shows the class number, or a question mark if the confidence is below 60%. The screen shows the name and the percentages. When the class changes, the LED lights up and the buzzer beeps.

### Changing what it does

**Your part** is at the beginning of the program:

| What | What for |
| --- | --- |
| `SEGURIDAD` | Percentage below which the answer is “I don't know” |
| `alEmpezar(clase)` | Runs once when the class changes. Each class has its place: `led(true)`, `led(false)`, `pitar(2)` (beep twice) |
| `enCadaMedida(clase, seguridad)` | Runs every second. `valorDe("brillo_media")` gives what a sensor has measured |

### Checking that it answers like the platform

![Page showing what the board recognises](../img/guia/en/65-placa-reconoce.webp)

1. Open the `lector.html` of that download and connect the board. You will see the class, the percentages and the measurements.
2. Move the board or change what it measures for a minute and save the CSV. It contains the class the board has chosen.
3. Upload it in step 3, the tests: the total must be 100%. That percentage says that both calculations are the same, not that the model is right.

## If something fails

| What happens | What to do |
| --- | --- |
| The board does not answer | Check that you have uploaded the project's program and chosen its port |
| The port cannot be opened | Close the Serial Monitor and any other tab with the reader |
| A library is missing when uploading | Install it from *Tools > Manage Libraries*, with its dependencies |
| The matrix shows a cross | A sensor does not answer. The screen and the reader say which one |
| The board always answers the same | Check on the chart that the measurements change and that each module is in its port |
| Lines are missing | Press **Read again** |

## What has been tested

Recording data and the program with the model have been validated on a real Arduino. On a simulated board, the model gives the same answers as the platform with all five algorithms. On the board, the light, sound, potentiometer, push button, accelerometer and screen answer, and the memory is kept. Temperature and humidity, and pressure, are still to be tested.

Sound by pitch has been validated on a real Arduino and, on the simulated one, recognises the same as the platform. On the computer, with recordings from the internet that the model had not heard and an imitation of the microphone, it was right about 9 times out of 10 among four sounds (knocks or claps, alarm or siren, laughter and silence).
