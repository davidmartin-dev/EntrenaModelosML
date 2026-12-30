# Kit de Arduino 3. ¿Está bien la máquina?

**Nivel:** 4º de ESO y Bachillerato · **Duración:** 3 sesiones de 50 minutos · **Grupos:** de 3 · **Sensores:** acelerómetro y sonido por tonos

En las fábricas se pegan sensores a los motores para saber si algo va mal antes de que se rompan. Aquí se hace lo mismo con un motor pequeño.

Lee antes los [pasos comunes](README.md#pasos-comunes) y [Reconocer sonidos](../../kit-arduino.md#reconocer-sonidos).

## Material y seguridad

Un motor de juguete de 3 a 5 V con sus pilas, un disco de cartón de unos 6 cm, plastilina y una tabla.

- Fija el motor a la tabla y pega el acelerómetro al lado. El módulo de sonido, a un palmo.
- **Para el motor antes de tocar el disco** y pon solo una bola de plastilina del tamaño de un guisante, bien apretada.
- Usad gafas de protección y no os pongáis en el plano del disco. No lo hagáis con un ventilador ni con otra máquina de verdad.
- El motor lleva sus propias pilas: no lo conectes a la placa.

## Clases y grabación

| Clase | Cómo grabarla |
| --- | --- |
| **Parada** | Motor apagado. Una tanda en silencio, otra con gente hablando y otra dando golpecitos en la mesa |
| **Normal** | Disco sin plastilina. Quita y vuelve a poner el disco entre una tanda y otra |
| **Desequilibrada** | Plastilina en el borde. Una tanda con menos cantidad, otra con más y otra a mitad del radio |

Las pilas gastadas cambian la velocidad. Alterna las clases en vez de grabar primero todo lo normal: si no, el modelo puede aprender el gasto de las pilas.

## Programa

```cpp
int seguidas = 0;                 // segundos seguidos en que va mal

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguidas = clase == CLASE_DESEQUILIBRADA ? seguidas + 1 : 0;
  led(seguidas >= 3);
}
```

El led espera tres segundos seguidos. Así un golpe en la mesa no hace saltar la alarma.

## Comprobación

Una persona prepara el motor sin que el grupo lo vea y lo tapa con una caja. El grupo dice cómo está mirando solo la placa. Repetidlo 12 veces y apuntad los aciertos.

Contad por separado los dos errores: avisar cuando va bien y callar cuando va mal.

## ¿Modelo o regla?

Buscad en la gráfica un límite para `eje_total_var` que separe «Normal» de «Desequilibrada». ¿Acierta tanto como el modelo? ¿Sigue valiendo si se mueve la tabla?

## Para pensar

- ¿Cuál de los dos errores es peor en un ascensor? ¿Y en una impresora?
- El modelo solo conoce una avería. ¿Qué dirá con el disco roto?

## Para ir más allá

- Cambia los tres segundos por uno y por diez. ¿Qué se gana y qué se pierde?
- Entrena un modelo solo con el movimiento y otro solo con el sonido. ¿Cuál aguanta mejor el ruido de la clase?
