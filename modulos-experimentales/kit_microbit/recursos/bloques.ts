/** {{enum}} */
enum ClaseML {
{{miembros}}
}

/** {{enum_medida}} */
enum MedidaML {
{{medidas}}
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
        fila: number[]       // lo último que se ha medido
        saludo: boolean      // el ordenador ha pedido las clases y las columnas
        id: number           // cada medida lleva el suyo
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
            this.fila = []
            this.saludo = true
            this.id = Math.randomRange(1, 16000000)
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

    // --- Por el cable: el mismo lenguaje que el programa de registrar datos ---

    function enviarSaludo() {
        serial.writeString("\nEMML|K|" + modeloML.clases().join(",") + "\nEMML|COL|" + cabecera() + "\n")
    }

    // La fila lleva la clase más votada, aunque sea poco segura: sirve para compararla en «Pruebas».
    // Cada una es un bloque con su cabecera, y así el lector puede conectarse en cualquier momento.
    function enviarMedida(mejor: number, partes: number[]) {
        const e = estado(), valores = e.fila.join(",")
        e.id++
        const marca = "EMML|" + e.id + "|"
        serial.writeString("EMML|V|" + valores + "\n")
        serial.writeString("EMML|P|" + partes.map(p => "" + p / 10000).join(",") + "\n")
        serial.writeString(marca + "0|" + cabecera() + "\n")
        serial.writeString(marca + "1|" + modeloML.clases()[mejor] + "," + valores + "\n")
        serial.writeString(marca + "FIN|1\n")
        serial.writeString("EMML|H|placa=mb;modelo=1;clase=" + (e.actual == ClaseML.NoLoSe ? -1 : e.actual)
            + ";seguridad=" + e.seguridad + ";falta=\n")
    }

    function cabecera(): string {
        return {{cabecera}}
    }

    // --- Medir y decidir ---

    function reconocer(fila: number[], t0: number) {
        const e = estado()
        e.fila = fila
        const votos = modeloML.votos(fila)
        let mejor = 0, total = 0
        for (let i = 0; i < votos.length; i++) {
            total += votos[i]
            if (votos[i] > votos[mejor]) mejor = i
        }
        const partes = votos.map(v => Math.idiv(v * 10000, total))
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
        enviarMedida(mejor, partes)
    }

    function arrancar() {
        const e = estado()
        if (e.arrancado) return
        e.arrancado = true
        kitML.preparar()
        salidasML.preparar()
        serial.setRxBufferSize(64)
        serial.onDataReceived("\n", function () {
            if (serial.readString().indexOf("?") >= 0) e.saludo = true
        })
        control.inBackground(function () {
            while (true) {
                const t0 = control.millis()
                if (e.saludo) {
                    e.saludo = false
                    enviarSaludo()
                }
                reconocer(medidaML.medirSegundo(), t0)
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

    /** {{ayuda.medida}} */
    //% block="{{bloque.medida}}" blockId=emml_medida weight=70
    export function valorDe(medida: MedidaML): number {
        arrancar()
        const e = estado()
        return e.fila.length ? e.fila[medida] : 0
    }
}
