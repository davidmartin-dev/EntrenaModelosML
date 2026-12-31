# micro:bit 2. Temporitzador d'activitats

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/microbit/2-temporizador-actividades.md), val l'original.

**Nivell:** 1r-3r d'ESO · **Durada:** 2 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** acceleròmetre

La placa va al turmell i compta quant de temps camines, saltes i estàs quiet. Adaptada d'[AI activity timer](https://microbit.org/projects/make-it-code-it/ai-activity-timer/), de la Fundació Micro:bit.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Caminar** | Una tanda a poc a poc, una altra normal i una altra de pressa |
| **Saltar** | Salts seguits durant els 10 segons. Descansa entre tandes |
| **Quiet** | Dret, assegut i movent una mica el peu |

Placa a la part interior del turmell dret, amb el botó B cap amunt.

## Programa

```javascript
let caminar = 0
let saltar = 0
let quiet = 0
miModelo.seguridadMinima(60)
miModelo.medidasIguales(2)
miModelo.alEmpezar(ClaseML.Caminar, function () {
    basic.showIcon(IconNames.Triangle)
})
miModelo.alTerminar(ClaseML.Caminar, function (durada) {
    basic.clearScreen()
    caminar += durada
})
miModelo.alEmpezar(ClaseML.Saltar, function () {
    basic.showIcon(IconNames.Diamond)
})
miModelo.alTerminar(ClaseML.Saltar, function (durada) {
    basic.clearScreen()
    saltar += durada
})
miModelo.alEmpezar(ClaseML.Quiet, function () {
    basic.showIcon(IconNames.Asleep)
})
miModelo.alTerminar(ClaseML.Quiet, function (durada) {
    basic.clearScreen()
    quiet += durada
})
input.onButtonPressed(Button.A, function () {
    basic.showNumber(Math.round(caminar / 1000))
})
input.onButtonPressed(Button.B, function () {
    basic.showNumber(Math.round(saltar / 1000))
})
input.onButtonPressed(Button.AB, function () {
    basic.showNumber(Math.round(quiet / 1000))
})
```

- **A** mostra els segons caminant, **B** els de salts i **A+B** els d'estar quiet.
- El temps que la placa respon «no ho sé» no se suma a cap classe.

## Comprovació

Reinicia la placa, salta 30 segons, queda't quiet 5 i prem B. Repeteix-ho caminant, amb A. Amb quina activitat s'equivoca més? Compara-ho amb la matriu de confusió de la fitxa.

## Per pensar

- Quines files s'assemblen més entre si, les de caminar o les de saltar? Mira-ho a les columnes `var_x`, `var_y` i `var_z`.
- Intenta enganyar el model: salta amb l'altre peu, mou la cama assegut. Quins exemples li falten?

## Per anar més enllà

- Afegeix la classe **Pujar escales**, entrena una altra vegada i mostra el seu temps en tocar el logo.
- Entrena un arbre i un bosc petit, i compara'ls a **3. Proves** amb les mateixes files.
