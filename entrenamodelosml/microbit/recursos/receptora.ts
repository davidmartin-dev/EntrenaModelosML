// Placa conectada al ordenador: recibe las filas, las guarda y las escribe por USB en formato CSV.
//% color=#7a3cc8 icon="\uf0ce" block="{{categoria}}"
namespace programaML {
    //% block="{{bloque}}" blockId=emml_empezar
    export function empezar() {
        const e = registroML.estado()
        const total = {{n_columnas}}
        let fila: number[] = []
        let numero = -1, recibidos = 0, tanda = 0
        let ultima = control.millis(), hayEmisora = false
        radio.setGroup({{radio}})
        radio.onReceivedBuffer(function (b) {
            if (b.length < 19) return
            const marca = b.getNumber(NumberFormat.UInt8LE, 0)
            const trozo = marca % 4
            if (trozo * 9 >= total) return
            if (Math.idiv(marca, 4) != numero) {    // fila nueva: si a la anterior le falta un trozo, se descarta
                numero = Math.idiv(marca, 4)
                recibidos = 0
                fila = []
                for (let i = 0; i < total; i++) fila.push(0)
            }
            for (let i = 0; i < 9 && trozo * 9 + i < total; i++) {
                fila[trozo * 9 + i] = b.getNumber(NumberFormat.Int16LE, 1 + 2 * i)
            }
            recibidos++
            if (recibidos * 9 < total) return
            ultima = control.millis()
            hayEmisora = true
            if (e.quedan <= 0) return
            if (tanda != e.tanda) tanda = e.tanda    // la primera fila empezó a medirse antes de pulsar A
            else registroML.escribir(fila)
        })
        registroML.preparar()
        // Sin noticias de la otra placa durante 4 segundos: una equis.
        control.inBackground(function () {
            while (true) {
                basic.pause(1000)
                const sinSenal = control.millis() - ultima > 4000
                if (sinSenal && (hayEmisora || e.quedan > 0)) {
                    hayEmisora = false
                    e.quedan = 0
                    basic.showIcon(IconNames.No)
                }
            }
        })
    }
}
