# Kit de Arduino 2. ¿Cómo está el aula?

**Nivel:** 2º-4º de ESO · **Duración:** 2 o 3 sesiones de 50 minutos, y grabar en varios momentos del día · **Grupos:** de 3 o 4 · **Sensores:** luz y sonido por tonos

La placa reconoce qué se está haciendo en el aula y enciende el led si el jaleo dura demasiado. Amplía la situación 2 del kit, *Medidor de luz del aula*, que clasifica la luz con umbrales.

Lee antes los [pasos comunes](README.md#pasos-comunes) y [Reconocer sonidos](../../kit-arduino.md#reconocer-sonidos).

## Antes de empezar

La placa no graba el sonido: solo guarda cuánto hay de grave y de agudo, y con qué fuerza. Aun así, avisad a quien esté en el aula de que se está midiendo y para qué.

## Clases y grabación

Deja la placa siempre en el mismo sitio, lejos de quien habla más y sin que le dé el sol.

| Clase | Cómo grabarla |
| --- | --- |
| **Vacía** | Sin nadie. Una tanda con las luces encendidas, otra apagadas y otra con la persiana bajada |
| **En silencio** | La clase leyendo o en un examen |
| **En grupos** | Trabajo en grupos, con conversación normal |
| **Recreo** | Entrada, salida o cambio de clase, con sillas y voces altas |

Graba cada clase en dos días o a dos horas distintas. Si «Recreo» se graba siempre por la mañana y «Vacía» por la tarde, el modelo puede aprender la luz del sol y no el ruido.

## Programa

```cpp
int seguidas = 0;                 // segundos de jaleo sin parar

void alEmpezar(int clase) {
}

void enCadaMedida(int clase, int seguridad) {
  seguidas = clase == CLASE_RECREO ? seguidas + 1 : 0;
  led(seguidas >= 10);
}
```

## Comprobación

Dejad la placa funcionando 20 minutos. Cada minuto, una persona apunta lo que pasa en el aula y otra lo que dice la placa. ¿En cuántos coinciden?

## ¿Modelo o regla?

Probad esta regla: «si `bandas_fuerza` pasa de un número, hay jaleo». Buscad el mejor número en la gráfica del lector. ¿Distingue los cuatro casos? ¿Y «Vacía» de «En silencio»?

## Para pensar

- La ficha del modelo puede avisar de que depende del sitio. ¿Funcionaría en otra aula?
- ¿Es justo usar esta placa para poner un parte? ¿Quién decide qué es demasiado ruido?

## Para ir más allá

- Entrena otro proyecto solo con el sonido y compara los aciertos.
- Añade la temperatura y la humedad. Ese módulo está sin probar en una placa real y cambia despacio.
