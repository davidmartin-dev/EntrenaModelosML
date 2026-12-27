# ADR 0025: el modelo dentro de la CyberPi

- Estado: propuesta (2026-12-27), pendiente de que David la valide en su placa. David pidió llevar el modelo a mBlock como bloques o como Python, por fases. Todo lo demás son decisiones propias.

## Un programa de Python en un proyecto

- Exportador experimental `cyberpi_mblock`, destino `cyberpi`. Entrega un `.mblock` con el programa ya puesto, como el de registro (ADR 0024), y se abre en cualquier navegador.
- Mide con `cyberpi.codigo_medida`, la misma medida que al grabar. La receta se deduce de las columnas: si no son las de una CyberPi, la descarga da un error.
- Lo que puede cambiar el alumnado va al principio: `SEGURIDAD`, `al_empezar` y `en_cada_medida`. El resto lleva un aviso.
- Sirve para los cuatro algoritmos de números. Las cuentas son las del exportador `micropython` (su clase `Modulo`), salvo los árboles.

## Los árboles, con números enteros

- El límite es de 60 KB para el programa entero: 80 KB arrancan y 120 KB bloquean la placa, según terceros. Las tablas de `micropython` gastan 10 bytes en cada nodo, también en las hojas. Aquí solo se guardan las preguntas (9 bytes) y cada hoja distinta una vez.
- Las medidas tienen dos decimales. Cada límite se guarda como la última centésima que cumple la pregunta con las cuentas del servidor, y la placa compara enteros. Así una medida justo en el límite va siempre por el mismo lado.
- Al comparar aparecieron empates que los demás exportadores resolvían al revés: el umbral de scikit-learn (float64) se redondeaba al float32 más cercano. `portable.cabeza_bosque` ahora redondea hacia abajo, y da lo mismo que el original.

## La salida por el cable

- Cada medida sale con el formato de `lector.html`, con la clase elegida por la placa. Al subir ese CSV en *Pruebas*, los aciertos dicen cuántas veces coinciden la placa y el servidor.
- Cada fila es un bloque con su cabecera. Así el lector puede conectarse en cualquier momento sin avisar de filas perdidas.

## Descartado

- Bloques propios: una extensión sin publicar hay que cargarla en cada proyecto. Se estudia en la fase siguiente.
- Escribir el modelo en un archivo de la placa: la reinicia (ADR 0024).
