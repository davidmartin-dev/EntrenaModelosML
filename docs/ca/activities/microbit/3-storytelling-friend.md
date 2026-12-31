# micro:bit 3. Amic contacontes

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/microbit/3-amigo-cuentacuentos.md), val l'original.

**Nivell:** 1r-2n d'ESO · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 3 o 4 · **Sensors:** acceleròmetre

Un ninot de peluix porta la placa al coll i reacciona amb cares i sons al que li passa al conte: salta, roda o dorm. Adaptada d'[AI storytelling friend](https://microbit.org/projects/make-it-code-it/ai-storytelling-friend/), de la Fundació Micro:bit.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

| Classe | Com gravar-la |
| --- | --- |
| **Saltar** | El peluix fa bots seguits durant els 10 segons |
| **Rodar** | Tombarelles seguides, unes cap endavant i altres cap a un costat |
| **Dormir** | Estirat de panxa enlaire, de bocaterrosa i de costat, sense moure'l |

Placa al coll del peluix, mirant cap endavant. Fes servir **només l'acceleròmetre**: amb el micròfon, la placa sentiria els seus propis sons.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.Saltar, function () {
    basic.showIcon(IconNames.Happy)
    music.play(music.builtinPlayableSoundEffect(soundExpression.giggle), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Saltar, function (durada) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Rodar, function () {
    basic.showIcon(IconNames.Surprised)
    music.play(music.builtinPlayableSoundEffect(soundExpression.spring), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Rodar, function (durada) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.Dormir, function () {
    basic.showIcon(IconNames.Asleep)
    music.play(music.builtinPlayableSoundEffect(soundExpression.yawn), music.PlaybackMode.InBackground)
})
miModelo.alTerminar(ClaseML.Dormir, function (durada) {
    basic.clearScreen()
    music.stopAllSounds()
})
miModelo.alEmpezar(ClaseML.NoLoSe, function () {
    basic.clearScreen()
})
```

La placa respon entre un i dos segons després del moviment. Al conte, repeteix cada moviment fins que el peluix reaccioni.

## Comprovació

Una persona mou el peluix i una altra, sense mirar-lo, diu què està fent pel so. Feu 10 moviments en desordre i compteu els encerts.

## Per pensar

- Quan apareix la pantalla buida? És millor que el peluix no faci res o que s'equivoqui?
- Canvia la seguretat mínima a 40 i a 90. Què guanya i què perd el conte amb cada valor?

## Per anar més enllà

- Canvia les classes per les escenes d'un conte vostre i torna a gravar.
- Dibuixa les cares amb el bloc **mostra els LED**.
