# micro:bit 5. Sports logger

> English version of [5-registro-deportivo.md](../../../actividades/microbit/5-registro-deportivo.md). If the two differ, the Spanish version is the reference.

**Level:** 3rd-4th ESO and Bachillerato (ages 14-18) · **Duration:** 3 sessions of 50 minutes · **Groups:** of 2 or 3 · **Sensors:** accelerometer

Every second, the board writes down what its wearer is doing. The data are then analysed in a spreadsheet. Adapted from [AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/), by the Micro:bit Educational Foundation.

Read the [common steps](README.md#common-steps) first.

## Classes and recording

| Class | How to record it |
| --- | --- |
| **Still** | Standing, sitting and with the arm in different positions |
| **Walking** | One run slowly, one at normal speed and one fast |
| **Running** | In a straight line and with turns, in the playground or the gym |

Board on the left wrist, like a watch, with the logo on top.

## Program

Before pasting it, add the logging extension: in MakeCode, **Extensions** and **datalogger**. Without it, the program gives an error.

```javascript
let logging = false
let activity = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("activity")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    logging = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    logging = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    logging = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("activity")
})
loops.everyInterval(1000, function () {
    if (logging) {
        activity = -1
        if (miModelo.seDetecta(ClaseML.Still)) {
            activity = 0
        } else if (miModelo.seDetecta(ClaseML.Walking)) {
            activity = 1
        } else if (miModelo.seDetecta(ClaseML.Running)) {
            activity = 2
        }
        datalogger.log(datalogger.createCV("activity", activity))
    }
})
```

- **A** starts logging, **B** stops and **A+B** deletes the data. In the table, 0 is still, 1 walking, 2 running and -1 “I don't know”.
- Loading the program deletes the rows stored on the board: download the CSV you trained with first.

## Analysing the data

1. Connect the board, open **MY_DATA.HTM** on the **MICROBIT** drive and download the CSV.
2. Open it in a spreadsheet. If the activities are in column B, `=COUNTIF(B:B,1)` gives the seconds walking.
3. Draw a chart of the activity over time.

## Check

Follow a plan with a stopwatch: 30 seconds still, 60 walking and 30 running. Compare the seconds in the table with the plan.

## To think about

- Which seconds come out as “I don't know”? Do they match the changes of activity?
- Who would find these data useful? Who should be able to see them?

## Going further

- Record a goalkeeper and a midfielder during a match, with their permission, and compare their charts.
- Add a class from a sport, such as **Throwing**.
