# micro:bit 1. Temporitzador d'exercici

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/microbit/1-temporizador-ejercicio.md), val l'original.

**Nivell:** 1r-2n d'ESO · **Durada:** 2 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** acceleròmetre

La placa va al canell, sap si t'estàs movent i compta els segons d'exercici i de descans. Adaptada de [Simple AI exercise timer](https://microbit.org/projects/make-it-code-it/simple-ai-exercise-timer/), de la Fundació Micro:bit.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Exercici** | Córrer al lloc, fer salts oberts i caminar de pressa: una tanda de 10 files de cada cosa |
| **Sense exercici** | Sense moure's, dret, amb el braç recolzat i amb la mà cap amunt: una tanda de cada postura |

Placa al canell, sempre el mateix i amb el logo cap al mateix costat.

## Programa

```javascript
let exercici = 0
let descans = 0
miModelo.seguridadMinima(50)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Exercici, function () {
    basic.showIcon(IconNames.Happy)
})
miModelo.alTerminar(ClaseML.Exercici, function (durada) {
    basic.clearScreen()
    exercici += durada
})
miModelo.alEmpezar(ClaseML.SenseExercici, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.SenseExercici, function (durada) {
    basic.clearScreen()
    descans += durada
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(exercici / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(descans / 1000))
})
```

- El botó **A** mostra els segons d'exercici i el **B**, els de descans. El botó de reinici, darrere de la placa, els posa a zero.
- El temps se suma **en acabar** cada classe. Per veure el d'exercici, para abans de prémer A.
- Amb dues classes i seguretat mínima 50, la placa no respon mai «no ho sé» i no es perd temps.
- Amb 2 mesures iguals, un segon solt no talla el compte. La placa triga uns dos segons a canviar de cara.

## Comprovació

Reinicia la placa, fes exercici 30 segons amb un cronòmetre, queda't quiet 5 segons i prem A. Apunta el número i repeteix-ho tres vegades. Quant s'allunya de 30?

## Per pensar

- A la fitxa del model, quina pregunta fa primer l'arbre? Podries escriure tu aquesta regla sense aprenentatge automàtic?
- Passa la placa a una altra persona. Continua funcionant? I al turmell?
- Què passa si fas esquats i no els has gravat?

## Per anar més enllà

- Grava files d'una altra persona del grup, torna a entrenar i repeteix la comprovació.
- Fes que soni una melodia en arribar a 60 segons.
