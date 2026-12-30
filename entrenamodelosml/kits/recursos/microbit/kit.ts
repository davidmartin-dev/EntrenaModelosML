// Mide los módulos del kit conectados a los pines. Lo llama medida.ts, 50 veces por segundo.
// El modelo descargado de EntrenaModelosML hace estas mismas cuentas: no las cambies.
namespace kitML {
    class Lecturas {
        analogicas: number[][]
        unos: number[]       // por cada módulo de sí o no, cuántas lecturas a 1
        cambios: number[]    // y cuántas veces ha cambiado
        antes: number[]
        ecos: number[]       // distancias en centímetros
        constructor() {
            this.analogicas = []
            this.unos = []
            this.cambios = []
            this.antes = []
            this.ecos = []
            for (let i = 0; i < {{n_analogicos}}; i++) this.analogicas.push([])
            for (let i = 0; i < {{n_digitales}}; i++) {
                this.unos.push(0)
                this.cambios.push(0)
                this.antes.push(-1)
            }
        }
        digital(n: number, valor: number) {
            this.unos[n] += valor
            if (this.antes[n] >= 0 && this.antes[n] != valor) this.cambios[n]++
            this.antes[n] = valor
        }
    }
    let guardadas: Lecturas

    // Media, variación (distancia media a la media), mínimo y máximo.
    function cuentas(v: number[]): number[] {
        let suma = 0, menor = v[0], mayor = v[0]
        for (let a of v) {
            suma += a
            if (a < menor) menor = a
            if (a > mayor) mayor = a
        }
        const media = Math.idiv(suma, v.length)
        let dif = 0
        for (let a of v) dif += Math.abs(a - media)
        return [media, Math.idiv(dif, v.length), menor, mayor]
    }

    // Sin eco (nada delante, o demasiado lejos) son 400 cm. El cambio es negativo si algo se acerca.
    function resumenEcos(v: number[]): number[] {
        if (v.length == 0) return [400, 400, 400, 0]
        const r = cuentas(v), n = Math.min(3, v.length)
        let alPrincipio = 0, alFinal = 0
        for (let i = 0; i < n; i++) {
            alPrincipio += v[i]
            alFinal += v[v.length - 1 - i]
        }
        return [r[0], r[2], r[3], Math.idiv(alFinal - alPrincipio, n)]
    }

    function distancia(): number {
        pins.digitalWritePin(DigitalPin.{{trigger}}, 0)
        control.waitMicros(2)
        pins.digitalWritePin(DigitalPin.{{trigger}}, 1)
        control.waitMicros(10)
        pins.digitalWritePin(DigitalPin.{{trigger}}, 0)
        return Math.min(400, Math.idiv(pins.pulseIn(DigitalPin.{{echo}}, PulseValue.High, 25000), 58))
    }

    /** Una vez, al encender: los módulos de sí o no se leen sin la resistencia interna de la placa. */
    export function preparar() {
{{preparar}}
    }

    export function empezar() {
        guardadas = new Lecturas()
{{empezar}}
    }

    export function leer(i: number) {
        const g = guardadas
{{leer}}
    }

    export function resumen(): number[] {
        const g = guardadas, fila: number[] = []
        let r: number[] = []
{{resumen}}
        return fila
    }
}
