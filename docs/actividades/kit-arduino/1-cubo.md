# Kit de Arduino 1. El cubo que se reconoce

**Nivel:** 1º-3º de ESO · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** acelerómetro

Un cubo que sabe qué cara tiene arriba y pita tantas veces como su número. También nota si lo agitan. Continúa la situación 6 del kit, *El cubo inteligente*: sirve el mismo cubo impreso, o una caja de cartón.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

Numera las caras del 1 al 6 y pega el acelerómetro dentro, sin que se mueva. La placa puede ir fuera, con el cable largo.

| Clase | Cómo grabarla |
| --- | --- |
| **Cara 1** | Con el 1 arriba. Una tanda en la mesa, otra en la mano y otra un poco inclinado |
| **Cara 2** | Igual, con el 2 arriba |
| **Cara 3** | Igual, con el 3 arriba |
| **Cara 4** | Igual, con el 4 arriba |
| **Cara 5** | Igual, con el 5 arriba |
| **Cara 6** | Igual, con el 6 arriba |
| **Agitar** | Agitarlo sin parar durante los 10 segundos, en todas las direcciones |

Con el cubo quieto en la mesa muchas filas son iguales y se descartan. Por eso hacen falta las tandas en la mano. En la memoria de la placa caben 272 filas.

Crea las clases en este orden: así el número de la matriz es el de la cara.

## Programa

```cpp
void alEmpezar(int clase) {
  led(clase == CLASE_AGITAR);
  if (clase >= CLASE_CARA_1 && clase <= CLASE_CARA_6) pitar(clase - CLASE_CARA_1 + 1);
}

void enCadaMedida(int clase, int seguridad) {
}
```

## Comprobación

Escribe una lista desordenada con 3 veces cada cara y 3 veces «agitar». Una persona la lee, otra coloca el cubo y otra apunta lo que responde. Repítela con alguien que no haya grabado.

## ¿Modelo o regla?

Una cara se reconoce con una regla: el eje que mira hacia arriba marca unos 9,8 m/s². Escribid en papel las seis reglas y compáralas con las preguntas del árbol. ¿Cuáles son más cortas? Ahora intentadlo con «Agitar».

## Para pensar

- ¿Qué responde el cubo apoyado en una esquina? ¿Lo habíais grabado?
- Si giras el acelerómetro dentro del cubo, ¿sigue funcionando? ¿Por qué?

## Para ir más allá

- Añade la clase «Golpear» y mira con cuál se confunde.
- Haz un dado: que solo pite cuando pasa de «Agitar» a una cara.
