// {{salidas_ts}}
//#semaforo
/** {{enum_luz}} */
enum LuzML {
    //% block="{{luz.rojo}}"
    Rojo,
    //% block="{{luz.amarillo}}"
    Amarillo,
    //% block="{{luz.verde}}"
    Verde,
    //% block="{{luz.ninguna}}"
    Ninguna
}

//#fin
//#tira
/** {{enum_color}} */
enum ColorML {
    //% block="{{color.rojo}}"
    Rojo = 0x280000,
    //% block="{{color.naranja}}"
    Naranja = 0x280c00,
    //% block="{{color.amarillo}}"
    Amarillo = 0x1c1800,
    //% block="{{color.verde}}"
    Verde = 0x002800,
    //% block="{{color.azul}}"
    Azul = 0x000028,
    //% block="{{color.violeta}}"
    Violeta = 0x180020,
    //% block="{{color.blanco}}"
    Blanco = 0x101010
}

//#fin
/** {{enum_servo}} */
enum ServoML { S1 = 1, S2, S3, S4, S5, S6, S7, S8 }

//% color=#b8560b icon="\uf0eb" block="{{categoria_salidas}}" weight=94
namespace salidasML {
    class Estado {
        servos: boolean      // el circuito de los servos está preparado
        probando: boolean
        constructor() {
            this.servos = false
            this.probando = false
        }
    }
    let guardado: Estado
    function estado(): Estado {
        if (!guardado) guardado = new Estado()
        return guardado
    }

    // Los conectores S1 a S8 los mueve un circuito PCA9685 de la placa de expansión.
    function escribirServos(datos: number[]) {
        const b = pins.createBuffer(datos.length)
        for (let i = 0; i < datos.length; i++) b[i] = datos[i]
        pins.i2cWriteBuffer(0x40, b)
    }

    function prepararServos() {
        const e = estado()
        if (e.servos) return
        e.servos = true
        escribirServos([0x00, 0x10])      // parado, para poder cambiar la frecuencia
        escribirServos([0xFE, 121])       // 50 pulsos por segundo
        escribirServos([0x00, 0x20])
        basic.pause(5)
        escribirServos([0x00, 0xA0])
    }

    /** {{ayuda.servo}} */
    //% block="{{bloque.servo}}" blockId=emml_servo weight=100
    //% servo.defl=ServoML.S8 grados.min=0 grados.max=180 grados.defl=90
    export function moverServo(servo: ServoML, grados: number) {
        prepararServos()
        // De 0,6 a 2,4 milésimas de segundo, en 4096 partes de 20.
        const pulso = Math.idiv((600 + 10 * Math.max(0, Math.min(180, Math.round(grados)))) * 4096, 20000)
        escribirServos([6 + 4 * (16 - servo), 0, 0, pulso & 0xff, pulso >> 8])
    }

    //#semaforo
    /** {{ayuda.semaforo}} */
    //% block="{{bloque.semaforo}}" blockId=emml_semaforo weight=95
    export function semaforo(luz: LuzML) {
        pins.digitalWritePin(DigitalPin.{{semaforo.0}}, luz == LuzML.Rojo ? 1 : 0)
        pins.digitalWritePin(DigitalPin.{{semaforo.1}}, luz == LuzML.Amarillo ? 1 : 0)
        pins.digitalWritePin(DigitalPin.{{semaforo.2}}, luz == LuzML.Verde ? 1 : 0)
    }

    //#fin
    //#tira
    /** {{ayuda.tira}} */
    //% block="{{bloque.tira}}" blockId=emml_tira weight=90
    //% ledes.min=0 ledes.max=30 ledes.defl=30
    export function encenderTira(ledes: number, color: ColorML) {
        const b = pins.createBuffer(30 * 3)
        for (let i = 0; i < Math.min(30, ledes); i++) {
            b[3 * i] = (color >> 8) & 0xff      // la tira quiere el verde primero
            b[3 * i + 1] = (color >> 16) & 0xff
            b[3 * i + 2] = color & 0xff
        }
        light.sendWS2812Buffer(b, DigitalPin.{{tira}})
    }

    //#fin
    /** {{ayuda.pitar}} */
    //% block="{{bloque.pitar}}" blockId=emml_pitar weight=85
    //% veces.min=1 veces.max=10 veces.defl=1
    export function pitar(veces: number) {
        for (let i = 0; i < veces; i++) {
            music.playTone(880, 100)
            basic.pause(100)
        }
    }

    /** {{ayuda.probar}} */
    //% block="{{bloque.probar}}" blockId=emml_probar weight=50
    export function probar() {
        const e = estado()
        if (e.probando) return
        e.probando = true
        pitar(2)
        //#semaforo
        for (let luz of [LuzML.Rojo, LuzML.Amarillo, LuzML.Verde, LuzML.Ninguna]) {
            semaforo(luz)
            basic.pause(700)
        }
        //#fin
        //#tira
        for (let color of [ColorML.Rojo, ColorML.Verde, ColorML.Azul]) {
            encenderTira(30, color)
            basic.pause(700)
        }
        encenderTira(0, ColorML.Rojo)
        //#fin
        for (let grados of [0, 90, 180, 90]) {
            moverServo(ServoML.S8, grados)
            basic.pause(700)
        }
        e.probando = false
    }

    /** Lo llama el programa al empezar: por dónde sale el sonido. */
    export function preparar() {
        {{sonido}}
    }
}
