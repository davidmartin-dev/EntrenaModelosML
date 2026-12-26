//% color=#b3408e icon="\uf130" block="{{palabra.categoria}}" weight=94
namespace palabraML {
    //% shim=palabraML::iniciar
    function iniciar(umbral: number): void { return }
    //% shim=palabraML::oidas
    function oidas(): number { return 0 }

    /** 0: seguridad máxima desde la última pregunta; 1: µs por trama; 2: µs de la red; 3: cortes; 4: fuerza del sonido; 5: muestras */
    //% shim=palabraML::medida blockHidden=1
    export function medida(cual: number): number { return 0 }

    let programa: () => void

    /** {{ayuda.palabra}} */
    //% block="{{bloque.palabra}}" blockId=emml_al_oir
    //% seguridad.min=50 seguridad.max=99 seguridad.defl={{palabra.seguridad}} handlerStatement=0
    export function alOir(seguridad: number, hacer: () => void) {
        const nuevo = !programa
        programa = hacer
        iniciar(seguridad)
        if (!nuevo) return
        control.inBackground(function () {
            while (true) {
                if (oidas() > 0) {
                    programa()
                    // Lo que oiga mientras el programa trabaja no se repite después.
                    oidas()
                }
                basic.pause(20)
            }
        })
    }
}
