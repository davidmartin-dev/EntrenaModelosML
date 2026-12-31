# micro:bit 5. Registre esportiu

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/microbit/5-registro-deportivo.md), val l'original.

**Nivell:** 3r-4t d'ESO i Batxillerat · **Durada:** 3 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** acceleròmetre

La placa apunta cada segon què està fent qui la porta. Després, les dades s'analitzen en un full de càlcul. Adaptada d'[AI sports data logger](https://microbit.org/projects/make-it-code-it/ai-sports-data-logger/), de la Fundació Micro:bit.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Quiet** | Dret, assegut i amb el braç en diferents postures |
| **Caminar** | Una tanda a poc a poc, una altra normal i una altra de pressa |
| **Córrer** | En línia recta i amb girs, al pati o al gimnàs |

Placa al canell esquerre, com un rellotge, amb el logo cap amunt.

## Programa

Abans d'enganxar-lo, afegeix l'extensió de registre: a MakeCode, **Extensions** i **datalogger**. Sense ella, el programa dona error.

```javascript
let registrant = false
let activitat = 0
miModelo.seguridadMinima(60)
datalogger.setColumnTitles("activitat")
datalogger.includeTimestamp(FlashLogTimeStampFormat.Seconds)
basic.showIcon(IconNames.No)
input.onButtonPressed(Button.A, function () {
    registrant = true
    basic.showIcon(IconNames.Yes)
})
input.onButtonPressed(Button.B, function () {
    registrant = false
    basic.showIcon(IconNames.No)
})
input.onButtonPressed(Button.AB, function () {
    registrant = false
    basic.showIcon(IconNames.Skull)
    datalogger.deleteLog()
    datalogger.setColumnTitles("activitat")
})
loops.everyInterval(1000, function () {
    if (registrant) {
        activitat = -1
        if (miModelo.seDetecta(ClaseML.Quiet)) {
            activitat = 0
        } else if (miModelo.seDetecta(ClaseML.Caminar)) {
            activitat = 1
        } else if (miModelo.seDetecta(ClaseML.Correr)) {
            activitat = 2
        }
        datalogger.log(datalogger.createCV("activitat", activitat))
    }
})
```

- **A** comença a apuntar, **B** para i **A+B** esborra les dades. A la taula, 0 és quiet, 1 caminar, 2 córrer i -1 «no ho sé».
- Carregar el programa esborra les files que hi hagués a la placa: descarrega abans el CSV amb què vas entrenar.

## Analitzar les dades

1. Connecta la placa, obre **MY_DATA.HTM** a la unitat **MICROBIT** i descarrega el CSV.
2. Obre'l en un full de càlcul. Si les activitats són a la columna B, `=CONTAR.SI(B:B;1)` dona els segons caminant.
3. Dibuixa un gràfic de l'activitat al llarg del temps.

## Comprovació

Segueix un pla amb cronòmetre: 30 segons quiet, 60 caminant i 30 corrent. Compara els segons de la taula amb el pla.

## Per pensar

- Quins segons surten com a «no ho sé»? Coincideixen amb els canvis d'activitat?
- A qui li servirien aquestes dades? Qui les hauria de poder veure?

## Per anar més enllà

- Registra una portera i una centrecampista durant un partit, amb el seu permís, i compara els seus gràfics.
- Afegeix una classe pròpia d'un esport, com **Llançar**.
