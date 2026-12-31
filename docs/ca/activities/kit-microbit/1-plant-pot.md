# Kit de micro:bit 1. El test que avisa

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-microbit/1-maceta.md), val l'original.

**Nivell:** 1r-3r d'ESO · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** humitat de terra i llum LDR · **Sortida:** semàfor

El test mira la terra i la llum alhora i avisa amb el semàfor. Continua la situació 6 del kit, *La maceta inteligente*, que decideix quan cal regar amb un llindar.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

Prepara tres gots de terra: seca, humida i molt mullada. Així no cal esperar dies. Per al sol, fes servir una llanterna o la finestra.

| Classe | Com gravar-la |
| --- | --- |
| **Bé** | Terra humida o molt mullada, amb la llum de l'aula. Una tanda a l'ombra |
| **Necessita aigua** | Terra seca. Una tanda amb la llum de l'aula, una altra a l'ombra i una altra amb la llanterna |
| **Massa sol** | Terra humida i la llanterna o el sol sobre la LDR, més a prop i més lluny |

- Treu i torna a clavar el sensor entre una tanda i una altra, sense mullar la part dels cables. Amb tot quiet, les files surten iguals i es descarten.
- Mira al gràfic si el número puja o baixa en mullar la terra. Depèn del mòdul.
- Neteja i eixuga el sensor en acabar: s'espatlla si viu a la terra mullada.

## Programa

```javascript
miModelo.seguridadMinima(60)
miModelo.medidasIguales(3)
miModelo.alEmpezar(ClaseML.Be, function () {
    basic.showIcon(IconNames.Happy)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.NecessitaAigua, function () {
    basic.showIcon(IconNames.Umbrella)
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(2)
})
miModelo.alEmpezar(ClaseML.MassaSol, function () {
    basic.showIcon(IconNames.Sad)
    salidasML.semaforo(LuzML.Amarillo)
})
```

Amb **canviar de classe després de 3 mesures iguals**, una ombra que passa no canvia l'avís.

## Comprovació

Prepara 12 situacions en desordre: 4 de cada classe, amb una altra terra o una altra planta. Apunta el que esperaves i el que diu el semàfor.

## Model o regla?

Escriviu les regles amb dos llindars: un per a la terra i un altre per a la llum. Compareu-les amb les preguntes de l'arbre. Què ha de dir el test amb terra seca i molt de sol? A la fitxa ho hem decidit nosaltres. On està escrit al model?

## Per pensar

- Serveix el mateix model per a un cactus?
- Qui ha decidit què és «massa» sol, el model o qui va gravar les files?

## Per anar més enllà

- Fes servir el servo per girar un para-sol de cartró amb «Massa sol».
- Mira a la fitxa quin sensor pesa més i prova de treure l'altre.
