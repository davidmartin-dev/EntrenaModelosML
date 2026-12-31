# Kit de micro:bit 1. O testo que avisa

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-microbit/1-maceta.md), vale o orixinal.

**Nivel:** 1º-3º de ESO · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** humidade de terra e luz LDR · **Saída:** semáforo

O testo mira a terra e a luz á vez e avisa co semáforo. Continúa a situación 6 do kit, *La maceta inteligente*, que decide cando regar cun limiar.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

Prepara tres vasos de terra: seca, húmida e moi mollada. Así non hai que agardar días. Para o sol, usa unha lanterna ou a xanela.

| Clase | Como gravala |
| --- | --- |
| **Ben** | Terra húmida ou moi mollada, coa luz da aula. Unha quenda á sombra |
| **Necesita auga** | Terra seca. Unha quenda coa luz da aula, outra á sombra e outra coa lanterna |
| **Demasiado sol** | Terra húmida e a lanterna ou o sol sobre a LDR, máis preto e máis lonxe |

- Saca e volve cravar o sensor entre unha quenda e outra, sen mollar a parte dos cables. Con todo quieto, as filas saen iguais e descártanse.
- Mira na gráfica se o número sobe ou baixa ao mollar a terra. Depende do módulo.
- Limpa e seca o sensor ao rematar: estrágase se vive na terra mollada.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Ben, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.NecesitaAuga, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.DemasiadoSol, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

Con **cambiar de clase tras 3 medidas iguais**, unha sombra que pasa non cambia o aviso.

## Comprobación

Prepara 12 situacións en desorde: 4 de cada clase, con outra terra ou outra planta. Apunta o que esperabas e o que di o semáforo.

## Modelo ou regra?

Escribide as regras con dous limiares: un para a terra e outro para a luz. Comparádeas coas preguntas da árbore. Que debe dicir o testo con terra seca e moito sol? Na ficha decidímolo nós. Onde está escrito no modelo?

## Para pensar

- Serve o mesmo modelo para un cacto?
- Quen decidiu que é «demasiado» sol, o modelo ou quen gravou as filas?

## Para ir máis alá

- Usa o servo para xirar un parasol de cartón con «Demasiado sol».
- Mira na ficha que sensor pesa máis e proba a quitar o outro.
