// Cómo suena un segundo, con el micrófono de la placa. Las cuentas están en tonos.h: no las cambies.
namespace oidoML {
    //% shim=oidoML::empezar
    export function empezar(): void { return }
    //% shim=oidoML::leer
    export function leer(): void { return }
    // El simulador no tiene este micrófono: allí todo es 0.
    //% shim=oidoML::medida
    export function medida(cual: number): number { return 0 }
}
