// Una placa: mide y guarda en su propio registro.
//% color=#7a3cc8 icon="\uf0ce" block="{{categoria}}"
namespace programaML {
    //% block="{{bloque}}" blockId=emml_empezar
    export function empezar() {
        const e = registroML.estado()
        registroML.preparar()
        // Mide en segundo plano: si lo hiciera el botón A, no se podría volver a pulsar para parar.
        control.inBackground(function () {
            while (true) {
                if (e.quedan > 0) {
                    const tanda = e.tanda
                    const fila = medidaML.medirSegundo()
                    if (e.quedan > 0 && e.tanda == tanda) registroML.escribir(fila)
                } else basic.pause(20)
            }
        })
    }
}
