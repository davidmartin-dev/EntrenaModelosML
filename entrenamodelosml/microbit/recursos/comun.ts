// Guarda filas en el registro de datos de la placa (archivo MY_DATA) y las repite por USB.
namespace registroML {
    export function clases(): string[] {
        return {{clases}}
    }

    // El estado se crea la primera vez que se usa: así no importa en qué orden
    // ejecute MakeCode los archivos del proyecto.
    class Estado {
        clase: number
        quedan: number
        tanda: number    // cuántas veces se ha empezado a grabar
        lleno: boolean
        ultimaAB: number
        constructor() {
            this.clase = 0
            this.quedan = 0
            this.tanda = 0
            this.lleno = false
            this.ultimaAB = 0
        }
    }
    let guardado: Estado
    export function estado(): Estado {
        if (!guardado) guardado = new Estado()
        return guardado
    }

    function cabecera() {
        const columnas = {{columnas}}
        datalogger.setColumns(columnas)
    }

    /** Muestra el número de la clase elegida, el que tiene en la plataforma. */
    export function mostrarClase() {
        basic.showNumber(estado().clase + 1, 0)
    }

    export function escribir(fila: number[]) {
        const e = estado()
        const columnas = {{columnas}}
        const datos = [datalogger.createCV(columnas[0], clases()[e.clase])]
        for (let i = 0; i < fila.length; i++) datos.push(datalogger.createCV(columnas[i + 1], fila[i]))
        datalogger.logData(datos)
        e.quedan--
        led.toggle(4, 4)
        if (e.quedan == 0) {
            basic.showIcon(IconNames.Yes)
            basic.pause(500)
            if (e.quedan == 0) mostrarClase()
        }
    }

    /** Botones: A graba o para, B cambia de clase y A+B (dos veces seguidas) borra el registro. */
    export function preparar() {
        const e = estado()
        datalogger.includeTimestamp(FlashLogTimeStampFormat.None)
        datalogger.mirrorToSerial(true)
        cabecera()
        datalogger.onLogFull(function () {
            e.lleno = true
            e.quedan = 0
            basic.showIcon(IconNames.Skull)
        })
        input.onButtonPressed(Button.A, function () {
            if (e.lleno) {
                basic.showIcon(IconNames.Skull)
            } else if (e.quedan > 0) {
                e.quedan = 0
                mostrarClase()
            } else {
                basic.showIcon(IconNames.SmallDiamond, 0)
                basic.pause(500)    // para que no se grabe la sacudida de pulsar el botón
                // Por USB, cada grabación empieza con la cabecera: así vale lo que se copie de la consola.
                const columnas = {{columnas}}
                serial.writeLine(columnas.join(","))
                e.tanda++
                e.quedan = {{filas}}
            }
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
                datalogger.deleteLog()
                cabecera()
                e.lleno = false
                basic.showIcon(IconNames.No)
                basic.pause(500)
                mostrarClase()
            } else {
                e.ultimaAB = ahora
                basic.showString("?", 0)
            }
        })
        mostrarClase()
    }
}
