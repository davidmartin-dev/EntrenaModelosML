/** {{enum}} */
enum PalabraML {
{{miembros}}
}

//% color=#b3408e icon="\uf130" block="{{categoria}}" weight=94
namespace palabrasML {
    //% shim=palabrasML::iniciar
    function iniciar(): void { return }
    //% shim=palabrasML::ponerUmbral
    function ponerUmbral(umbral: number): void { return }
    //% shim=palabrasML::oidas
    function oidas(palabra: number): number { return 0 }
    //% shim=palabrasML::seguridad
    function seguridad(palabra: number): number { return 0 }

    /** 1: µs por trama; 2: µs de la red; 3: cortes; 5: muestras */
    //% shim=palabrasML::medida blockHidden=1
    export function medida(cual: number): number { return 0 }

    let programas: (() => void)[]
    let ocupado: boolean[]

    function escuchar() {
        if (programas) return
        programas = []
        ocupado = []
        for (let i = 0; i < {{cuantas}}; i++) {
            programas.push(null)
            ocupado.push(false)
        }
        iniciar()
        control.inBackground(function () {
            while (true) {
                for (let i = 0; i < programas.length; i++) {
                    // Si los bloques de esa palabra aún no han acabado, no se repiten.
                    if (oidas(i) > 0 && programas[i] && !ocupado[i]) lanzar(i)
                }
                basic.pause(20)
            }
        })
    }

    function lanzar(i: number) {
        ocupado[i] = true
        control.inBackground(function () {
            programas[i]()
            ocupado[i] = false
        })
    }

    /** {{ayuda.oir}} */
    //% block="{{bloque.oir}}" blockId=emml_palabras_al_oir weight=90
    //% handlerStatement=0
    export function alOir(palabra: PalabraML, hacer: () => void) {
        escuchar()
        programas[palabra] = hacer
    }

    /** {{ayuda.minima}} */
    //% block="{{bloque.minima}}" blockId=emml_palabras_minima weight=80
    //% porcentaje.min=50 porcentaje.max=99 porcentaje.defl={{seguridad}}
    export function seguridadMinima(porcentaje: number) {
        ponerUmbral(porcentaje)
    }

    /** {{ayuda.seguridad}} */
    //% block="{{bloque.seguridad}}" blockId=emml_palabras_seguridad weight=70
    export function seguridadDe(palabra: PalabraML): number {
        escuchar()
        return seguridad(palabra)
    }
}
