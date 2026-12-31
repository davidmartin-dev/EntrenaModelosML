# Kit de micro:bit 2. A caixa que nota quen a toca

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../../../actividades/kit-microbit/2-caja.md), vale o orixinal.

**Nivel:** 1º-3º de ESO · **Duración:** 2 ou 3 sesións de 50 minutos · **Grupos:** de 2 ou 3 · **Sensores:** acelerómetro da placa, vibración e luz LDR · **Saídas:** semáforo e zumbador

A caixa distingue se a moven, a golpean ou a abren, e só fai saltar a alarma cando toca. Continúa a situación 5 do kit, *Sistema de alarma para una caja secreta*, que avisa cun imán e un sensor Reed.

Le antes os [pasos comúns](README.md#pasos-comúns).

## Clases e gravación

Usa unha caixa opaca con tapa. Dentro van a placa coas súas pilas, o sensor de vibración pegado ao fondo e a LDR mirando á tapa. O semáforo asoma por un burato.

| Clase | Como gravala |
| --- | --- |
| **En repouso** | Pechada e quieta. Unha quenda con alguén andando preto ou apoiándose na mesa |
| **Móvena** | Pechada e na man: levantala, xirala e levala dun sitio a outro sen parar |
| **Golpéana** | Pechada, con golpes suaves dos cotenos, un ou máis por segundo |
| **Aberta** | Tapa quitada. Unha quenda con moita luz, outra con pouca e outra metendo a man |

Grava desde o lector, co cable por un burato: coa caixa pechada non se chega aos botóns.

## Programa

```javascript
let veces = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.EnRepouso, function () {
    basic.showNumber(veces)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.Movena, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.Golpeana, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Aberta, function () {
    veces += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Comprobación

Unha persoa do grupo fai 12 accións en desorde e as demais, sen mirar, din que fixo polo semáforo e os pitidos. Despois, déixaa dez minutos nunha mesa con xente traballando: cantas falsas alarmas dá?

## Modelo ou regra?

Para saber se está aberta abonda cun sensor e un «se... entón». E para distinguir un golpe dun movemento? Mirade as dúas clases na gráfica e probade a escribir a regra.

## Para pensar

- Que pasa se alguén a abre ás escuras?
- Que é peor nesta caixa, unha falsa alarma ou un roubo sen aviso? Cambiarías a seguridade mínima?

## Para ir máis alá

- Engade o sensor Reed co imán na tapa. Comproba antes na gráfica que cambia: nas nosas probas non sempre respondeu.
- Move un pecho co servo cando a caixa está «En repouso».
