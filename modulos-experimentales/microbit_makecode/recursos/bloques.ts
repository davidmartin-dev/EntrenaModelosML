/** {{enum}} */
enum ClaseML {
{{miembros}}
}

//% color=#7a3cc8 icon="\uf0e7" block="{{categoria}}" weight=95
namespace miModelo {
    // El estado se crea la primera vez que se usa: así no importa en qué orden
    // ejecute MakeCode los archivos del proyecto.
    class Estado {
        arrancado: boolean
        actual: number       // la clase reconocida, o -1 hasta la primera medida
        candidata: number
        seguidas: number     // medidas iguales seguidas de la candidata
        necesarias: number
        minima: number       // seguridad mínima, en %
        inicio: number
        votos: number[]
        seguridad: number
        alEmpezar: (() => void)[]
        alTerminar: ((duracion: number) => void)[]
        ocupado: boolean[]
        porUsb: boolean
        constructor() {
            this.arrancado = false
            this.actual = -1
            this.candidata = -1
            this.seguidas = 0
            this.necesarias = 1
            this.minima = {{seguridad}}
            this.inicio = 0
            this.votos = []
            this.seguridad = 0
            this.alEmpezar = []
            this.alTerminar = []
            this.ocupado = []
            for (let i = 0; i <= ClaseML.NoLoSe; i++) {
                this.alEmpezar.push(null)
                this.alTerminar.push(null)
                this.ocupado.push(false)
            }
            this.porUsb = false
        }
    }
    let guardado: Estado
    function estado(): Estado {
        if (!guardado) guardado = new Estado()
        return guardado
    }

    // Los bloques del programa se ejecutan aparte, para que la placa siga midiendo mientras tanto.
    function avisar(antes: number, duracion: number, ahora: number) {
        const e = estado()
        const terminar = antes >= 0 ? e.alTerminar[antes] : null
        const empezar = e.alEmpezar[ahora]
        if (!terminar && !empezar) return
        control.inBackground(function () {
            if (terminar) terminar(duracion)
            // Si los bloques de esa clase aún no han acabado, no se repiten a la vez.
            if (empezar && !e.ocupado[ahora]) {
                e.ocupado[ahora] = true
                empezar()
                e.ocupado[ahora] = false
            }
        })
    }

    function reconocer(fila: number[], t0: number) {
        const e = estado()
        const votos = modeloML.votos(fila)
        let mejor = 0, total = 0
        for (let i = 0; i < votos.length; i++) {
            total += votos[i]
            if (votos[i] > votos[mejor]) mejor = i
        }
        for (let i = 0; i < votos.length; i++) votos[i] = Math.idiv(votos[i] * 100, total)
        e.votos = votos
        e.seguridad = votos[mejor]
        const clase = e.seguridad < e.minima ? ClaseML.NoLoSe : mejor
        if (clase == e.candidata) e.seguidas++
        else {
            e.candidata = clase
            e.seguidas = 1
        }
        if (clase != e.actual && e.seguidas >= e.necesarias) {
            const antes = e.actual, duracion = t0 - e.inicio
            e.actual = clase
            e.inicio = t0
            avisar(antes, duracion, clase)
        }
    }

    function arrancar() {
        const e = estado()
        if (e.arrancado) return
        e.arrancado = true
        control.inBackground(function () {
            while (true) {
                const t0 = control.millis()
                const fila = medidaML.medirSegundo()
                reconocer(fila, t0)
                if (e.porUsb) serial.writeLine(nombre(e.actual) + "," + e.seguridad + "," + fila.join(","))
            }
        })
    }

    function nombre(clase: number): string {
        if (clase < 0) return ""
        return clase == ClaseML.NoLoSe ? "?" : modeloML.clases()[clase]
    }

    /** {{ayuda.empezar}} */
    //% block="{{bloque.empezar}}" blockId=emml_al_empezar weight=100
    export function alEmpezar(clase: ClaseML, hacer: () => void) {
        estado().alEmpezar[clase] = hacer
        arrancar()
    }

    /** {{ayuda.terminar}} */
    //% block="{{bloque.terminar}}" blockId=emml_al_terminar weight=95
    //% draggableParameters="reporter"
    export function alTerminar(clase: ClaseML, hacer: (duracion: number) => void) {
        estado().alTerminar[clase] = hacer
        arrancar()
    }

    /** {{ayuda.detecta}} */
    //% block="{{bloque.detecta}}" blockId=emml_se_detecta weight=90
    export function seDetecta(clase: ClaseML): boolean {
        arrancar()
        return estado().actual == clase
    }

    /** {{ayuda.nombre}} */
    //% block="{{bloque.nombre}}" blockId=emml_nombre weight=85
    export function claseReconocida(): string {
        arrancar()
        return nombre(estado().actual)
    }

    /** {{ayuda.votos}} */
    //% block="{{bloque.votos}}" blockId=emml_votos weight=80
    export function votosDe(clase: ClaseML): number {
        arrancar()
        const e = estado()
        if (!e.votos.length) return 0
        return clase == ClaseML.NoLoSe ? 100 - e.seguridad : e.votos[clase]
    }

    /** {{ayuda.seguridad}} */
    //% block="{{bloque.seguridad}}" blockId=emml_seguridad weight=60
    //% porcentaje.min=0 porcentaje.max=100 porcentaje.defl={{seguridad}}
    export function seguridadMinima(porcentaje: number) {
        estado().minima = Math.max(0, Math.min(100, porcentaje))
    }

    /** {{ayuda.medidas}} */
    //% block="{{bloque.medidas}}" blockId=emml_medidas weight=55
    //% medidas.min=1 medidas.max=5 medidas.defl=2
    export function medidasIguales(medidas: number) {
        estado().necesarias = Math.max(1, medidas)
    }

    /** {{ayuda.usb}} */
    //% block="{{bloque.usb}}" blockId=emml_usb weight=50
    export function escribirPorUsb() {
        estado().porUsb = true
        serial.writeLine({{cabecera}})
        arrancar()
    }
}
