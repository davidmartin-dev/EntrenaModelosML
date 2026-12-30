// Mide un segundo con los sensores elegidos y lo resume en números enteros.
// El modelo descargado de EntrenaModelosML hace estas mismas cuentas: no las cambies.
namespace medidaML {
    //#acelerometro
    // Media, variación (distancia media a la media), mínimo y máximo.
    function resumen(v: number[]): number[] {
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

    //#fin
    /** 50 lecturas en un segundo: una fila con una columna por medida. */
    export function medirSegundo(): number[] {
        const t0 = control.millis()
        //#acelerometro
        const x: number[] = [], y: number[] = [], z: number[] = [], f: number[] = []
        //#fin
        //#microfono
        let sonido = 0, sonidoMax = 0, golpes = 0, fuerte = input.soundLevel() > 100
        //#fin
        //#luz
        let luz = 0
        //#fin
        //#brujula
        let bx = 0, by = 0, bz = 0
        //#fin
        //#botones
        let botonA = 0, botonB = 0
        //#fin
        //#logo
        let logo = 0
        //#fin
        //#kit
        kitML.empezar()
        //#fin
        for (let i = 0; i < 50; i++) {
            //#acelerometro
            x.push(input.acceleration(Dimension.X))
            y.push(input.acceleration(Dimension.Y))
            z.push(input.acceleration(Dimension.Z))
            f.push(input.acceleration(Dimension.Strength))
            //#fin
            //#microfono
            // Un golpe es cada vez que el volumen sube de 100; no cuenta otro hasta que baja de 60.
            const s = input.soundLevel()
            sonido += s
            if (s > sonidoMax) sonidoMax = s
            if (!fuerte && s > 100) {
                golpes++
                fuerte = true
            } else if (s < 60) fuerte = false
            //#fin
            //#luz
            if (i % 10 == 5) luz += input.lightLevel()
            //#fin
            //#brujula
            if (i % 10 == 0) {
                bx += input.magneticForce(Dimension.X)
                by += input.magneticForce(Dimension.Y)
                bz += input.magneticForce(Dimension.Z)
            }
            //#fin
            //#botones
            if (input.buttonIsPressed(Button.A)) botonA = 1
            if (input.buttonIsPressed(Button.B)) botonB = 1
            //#fin
            //#logo
            if (input.logoIsPressed()) logo = 1
            //#fin
            //#kit
            kitML.leer(i)
            //#fin
            basic.pause(Math.max(1, t0 + (i + 1) * 20 - control.millis()))
        }
        const fila: number[] = []
        //#acelerometro
        const rx = resumen(x), ry = resumen(y), rz = resumen(z), rf = resumen(f)
        for (let a of rx) fila.push(a)
        for (let a of ry) fila.push(a)
        for (let a of rz) fila.push(a)
        fila.push(rf[0])
        fila.push(rf[1])
        //#fin
        //#microfono
        fila.push(Math.idiv(sonido, 50))
        fila.push(sonidoMax)
        fila.push(golpes)
        //#fin
        //#luz
        fila.push(Math.idiv(luz, 5))
        //#fin
        //#temperatura
        fila.push(input.temperature())
        //#fin
        //#brujula
        fila.push(Math.round(bx / 5))
        fila.push(Math.round(by / 5))
        fila.push(Math.round(bz / 5))
        //#fin
        //#botones
        fila.push(botonA)
        fila.push(botonB)
        //#fin
        //#logo
        fila.push(logo)
        //#fin
        //#kit
        for (let a of kitML.resumen()) fila.push(a)
        //#fin
        return fila
    }
}
