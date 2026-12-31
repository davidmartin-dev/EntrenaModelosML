# Kit de micro:bit 2. La caixa que nota qui la toca

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../../../actividades/kit-microbit/2-caja.md), val l'original.

**Nivell:** 1r-3r d'ESO · **Durada:** 2 o 3 sessions de 50 minuts · **Grups:** de 2 o 3 · **Sensors:** acceleròmetre de la placa, vibració i llum LDR · **Sortides:** semàfor i brunzidor

La caixa distingeix si la mouen, la colpegen o l'obren, i només fa saltar l'alarma quan toca. Continua la situació 5 del kit, *Sistema de alarma para una caja secreta*, que avisa amb un imant i un sensor Reed.

Llegeix abans els [passos comuns](README.md#passos-comuns).

## Classes i gravació

Fes servir una caixa opaca amb tapa. A dins hi van la placa amb les piles, el sensor de vibració enganxat al fons i la LDR mirant a la tapa. El semàfor treu el cap per un forat.

| Classe | Com gravar-la |
| --- | --- |
| **En repòs** | Tancada i quieta. Una tanda amb algú caminant a prop o recolzant-se a la taula |
| **La mouen** | Tancada i a la mà: aixecar-la, girar-la i portar-la d'un lloc a un altre sense parar |
| **La colpegen** | Tancada, amb cops suaus dels artells, un o més per segon |
| **Oberta** | Tapa treta. Una tanda amb molta llum, una altra amb poca i una altra ficant-hi la mà |

Grava des del lector, amb el cable per un forat: amb la caixa tancada no s'arriba als botons.

## Programa

```javascript
let vegades = 0
miModelo.seguridadMinima(60)
miModelo.alEmpezar(ClaseML.EnRepos, function () {
    basic.showNumber(vegades)
    salidasML.semaforo(LuzML.Verde)
})
miModelo.alEmpezar(ClaseML.LaMouen, function () {
    salidasML.semaforo(LuzML.Amarillo)
})
miModelo.alEmpezar(ClaseML.LaColpegen, function () {
    salidasML.semaforo(LuzML.Amarillo)
    salidasML.pitar(1)
})
miModelo.alEmpezar(ClaseML.Oberta, function () {
    vegades += 1
    salidasML.semaforo(LuzML.Rojo)
    salidasML.pitar(5)
})
```

## Comprovació

Una persona del grup fa 12 accions en desordre i les altres, sense mirar, diuen què ha fet pel semàfor i els xiulets. Després, deixa-la deu minuts en una taula amb gent treballant: quantes falses alarmes dona?

## Model o regla?

Per saber si està oberta n'hi ha prou amb un sensor i un «si... aleshores». I per distingir un cop d'un moviment? Mireu les dues classes al gràfic i proveu d'escriure la regla.

## Per pensar

- Què passa si algú l'obre a les fosques?
- Què és pitjor en aquesta caixa, una falsa alarma o un robatori sense avís? Canviaries la seguretat mínima?

## Per anar més enllà

- Afegeix el sensor Reed amb l'imant a la tapa. Comprova abans al gràfic que canvia: a les nostres proves no sempre va respondre.
- Mou un baldó amb el servo quan la caixa està «En repòs».
