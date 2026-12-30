// Mide, guarda las filas en el registro de la placa (archivo MY_DATA) y las envía por el cable a lector.html.
//% color=#7a3cc8 icon="\uf0ce" block="{{categoria}}"
namespace programaML {
    function clases(): string[] {
        return {{clases}}
    }
    function columnas(): string[] {
        return {{columnas}}
    }

    // El estado se crea la primera vez que se usa: así no importa en qué orden
    // ejecute MakeCode los archivos del proyecto.
    class Estado {
        clase: number
        quedan: number     // filas que faltan de esta grabación
        tanda: number      // cuántas veces se ha empezado a grabar
        filas: number      // las guardadas
        id: number         // número que sale de la primera fila: el lector no repite lo que ya tiene
        lleno: boolean
        ajena: boolean     // lo guardado es de un programa con otros sensores
        saludo: boolean    // el ordenador ha pedido los datos
        borrar: boolean
        ultimaAB: number
        orden: string
        constructor() {
            this.clase = 0
            this.quedan = 0
            this.tanda = 0
            this.filas = 0
            this.id = 0
            this.lleno = false
            this.ajena = false
            this.saludo = true
            this.borrar = false
            this.ultimaAB = 0
            this.orden = ""
        }
    }
    let guardado: Estado
    function estado(): Estado {
        if (!guardado) guardado = new Estado()
        return guardado
    }

    function mostrarClase() {
        basic.showNumber(estado().clase + 1, 0)
    }

    // --- Registro de la placa ---

    function cabecera() {
        flashlog.beginRow()
        for (let c of columnas()) flashlog.logData(c, "")
        flashlog.endRow()
    }

    function huella(texto: string): number {
        let h = 7
        for (let i = 0; i < texto.length; i++) h = (h * 31 + texto.charCodeAt(i)) % 16777213
        return h
    }

    function abrirRegistro() {
        const e = estado()
        flashlog.setTimeStamp(FlashLogTimeStampFormat.None)
        flashlog.setSerialMirroring(false)
        const lineas = flashlog.getNumberOfRows(0)
        if (lineas > 0 && flashlog.getRows(0, 1) != columnas().join(",")) {
            e.ajena = true    // no se toca hasta que se graba
            return
        }
        cabecera()
        if (lineas > 1) {
            e.filas = lineas - 1
            e.id = huella(flashlog.getRows(1, 1))
        }
    }

    function borrarRegistro() {
        const e = estado()
        flashlog.clear(false)
        cabecera()
        e.filas = 0
        e.lleno = false
        e.ajena = false
    }

    function guardar(fila: number[]) {
        const e = estado(), nombres = columnas()
        if (e.ajena) borrarRegistro()
        const texto = clases()[e.clase] + "," + fila.join(",")
        if (e.filas == 0) {
            const h = huella(texto)
            if (h == e.id) return    // igual que la primera de antes de borrar: el lector las confundiría
            e.id = h
            serial.writeString("EMML|" + e.id + "|0|" + nombres.join(",") + "\n")
        }
        flashlog.beginRow()
        flashlog.logData(nombres[0], clases()[e.clase])
        for (let i = 0; i < fila.length; i++) flashlog.logData(nombres[i + 1], "" + fila[i])
        if (flashlog.endRow() != 0) {
            e.lleno = true
            e.quedan = 0
            basic.showIcon(IconNames.Skull, 0)
            return
        }
        e.filas++
        e.quedan--
        serial.writeString("EMML|" + e.id + "|" + e.filas + "|" + texto + "\n")
        led.toggle(4, 4)
    }

    // --- Por el cable ---

    function enviarEstado() {
        const e = estado()
        const caben = e.lleno ? e.filas : Math.max({{caben}}, e.filas + 1)    // más o menos
        serial.writeString("EMML|H|placa=mb;clase=" + e.clase + ";filas=" + e.filas
            + ";caben=" + caben + ";graba=" + e.quedan
            + ";ajena=" + (e.ajena ? 1 : 0) + ";falta=\n")
    }

    function enviarTodo() {
        const e = estado(), nombres = columnas().join(",")
        serial.writeString("\nEMML|K|" + clases().join(",") + "\nEMML|COL|" + nombres + "\n")
        enviarEstado()
        const marca = "EMML|" + (e.filas > 0 ? e.id : Math.randomRange(1, 16777212)) + "|"
        serial.writeString(marca + "0|" + nombres + "\n")
        // De unas pocas en unas pocas: la placa las busca desde el principio del registro.
        let juntas = 1
        for (let n = 1; n <= e.filas; n += juntas) {
            if (n == 2) juntas = Math.max(1, Math.idiv(240, flashlog.getRows(1, 1).length + 10))
            const lineas = flashlog.getRows(n, juntas).split("\n")
            for (let i = 0; i < juntas && n + i <= e.filas; i++) {
                const buena = i < lineas.length && lineas[i].split(",").length == columnas().length
                serial.writeString(marca + (n + i) + "|" + (buena ? lineas[i] : "") + "\n")
            }
        }
        serial.writeString(marca + "FIN|" + e.filas + "\n")
        enviarEstado()
    }

    // ? : enviar todo.  Cn : clase n.  G : grabar.  P : parar.  B : borrar lo guardado.
    function cumplir(orden: string) {
        const e = estado(), que = orden.charAt(0)
        if (que == "?") e.saludo = true
        else if (que == "G" && e.quedan == 0) grabar()
        else if (que == "P") parar()
        else if (que == "B" && e.quedan == 0) e.borrar = true
        else if (que == "C" && e.quedan == 0) {
            const n = parseInt(orden.substr(1))
            if (n >= 0 && n < clases().length) {
                e.clase = n
                mostrarClase()
            }
        }
    }

    // --- Grabar ---

    function grabar() {
        const e = estado()
        if (e.lleno) {
            basic.showIcon(IconNames.Skull, 0)
            return
        }
        basic.showIcon(IconNames.SmallDiamond, 0)
        basic.pause(500)    // para que no se grabe la sacudida de pulsar el botón
        e.tanda++
        e.quedan = {{filas}}
    }

    function parar() {
        const e = estado()
        if (e.quedan == 0) return
        e.quedan = 0
        mostrarClase()
    }

    //% block="{{bloque}}" blockId=emml_empezar
    export function empezar() {
        const e = estado()
        kitML.preparar()
        abrirRegistro()
        serial.setRxBufferSize(64)
        serial.onDataReceived("\n", function () {
            const partes = (e.orden + serial.readString()).split("\n")
            e.orden = partes.pop()
            for (let p of partes) cumplir(p)
        })
        // Botones: A graba o para, B cambia de clase y A+B (dos veces seguidas) borra el registro.
        input.onButtonPressed(Button.A, function () {
            if (e.quedan > 0) parar()
            else grabar()
        })
        input.onButtonPressed(Button.B, function () {
            if (e.quedan > 0) return
            e.clase = (e.clase + 1) % clases().length
            mostrarClase()
        })
        input.onButtonPressed(Button.AB, function () {
            if (e.quedan > 0) return
            const ahora = control.millis()
            if (e.ultimaAB > 0 && ahora - e.ultimaAB < 4000) {
                e.ultimaAB = 0
                e.borrar = true
            } else {
                e.ultimaAB = ahora
                basic.showString("?", 0)
            }
        })
        mostrarClase()
        control.inBackground(function () {
            while (true) {
                if (e.borrar) {
                    e.borrar = false
                    borrarRegistro()
                    basic.showIcon(IconNames.No, 0)
                    basic.pause(500)
                    mostrarClase()
                    e.saludo = true
                }
                if (e.saludo) {
                    e.saludo = false
                    enviarTodo()
                }
                const tanda = e.tanda, grababa = e.quedan > 0
                const fila = medidaML.medirSegundo()
                if (e.quedan > 0 && e.tanda == tanda) guardar(fila)
                serial.writeString("EMML|V|" + fila.join(",") + "\n")
                if (grababa && e.quedan == 0) {
                    serial.writeString("EMML|" + e.id + "|FIN|" + e.filas + "\n")
                    if (!e.lleno) {
                        basic.showIcon(IconNames.Yes, 0)
                        basic.pause(500)
                        if (e.quedan == 0) mostrarClase()
                    }
                }
                enviarEstado()
            }
        })
    }
}
