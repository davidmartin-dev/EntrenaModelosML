// Placa que mide: envía una fila por segundo. Sus botones quedan libres para usarlos como sensores.
//% color=#7a3cc8 icon="\uf0ce" block="{{categoria}}"
namespace programaML {
    //% block="{{bloque}}" blockId=emml_empezar
    export function empezar() {
        radio.setGroup({{radio}})
        radio.setTransmitPower(7)
        basic.showIcon(IconNames.SmallHeart, 0)
        control.inBackground(function () {
            let numero = 0
            while (true) {
                const fila = medidaML.medirSegundo()
                numero = (numero + 1) % 64
                // 9 enteros por mensaje; el primer byte lleva el número de fila y el de trozo.
                for (let trozo = 0; trozo * 9 < fila.length; trozo++) {
                    const b = pins.createBuffer(19)
                    b.setNumber(NumberFormat.UInt8LE, 0, numero * 4 + trozo)
                    for (let i = 0; i < 9 && trozo * 9 + i < fila.length; i++) {
                        const v = Math.max(-32768, Math.min(32767, fila[trozo * 9 + i]))
                        b.setNumber(NumberFormat.Int16LE, 1 + 2 * i, v)
                    }
                    radio.sendBuffer(b)
                    basic.pause(4)
                }
                led.toggle(4, 4)
            }
        })
    }
}
