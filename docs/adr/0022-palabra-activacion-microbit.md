# ADR 0022: prueba de una palabra de activación en la micro:bit V2

- Estado: aceptada (2026-12-26). David pidió probar una sola palabra en paralelo, que entra en la 2.1.0 solo si
  funciona en una placa y no retrasa la publicación. Entra como opción, apagada, del exportador `microbit_makecode`.

## Qué se ha probado

- La palabra es «música»: tres sílabas y muchas voces en un conjunto público en castellano (MLCommons Multilingual
  Spoken Words, CC-BY 4.0). Son 700 grabaciones para entrenar, 88 para elegir la red y el corte, y 88 para la medida
  final. Hay unas 95 000 de otras palabras para entrenar.
- Sonido a 11,1 kHz, 20 bandas cada 23 ms y una red de convolución de 10 321 números que mira el último segundo unas
  11 veces por segundo. Avisa con dos respuestas seguidas por encima de la seguridad mínima.
- Va en C++ dentro de un proyecto `.mkcd`. Lo compila el servicio de MakeCode, así que el servidor sigue sin compilar
  (ADR 0009). La plataforma no podría entrenar otra palabra con las grabaciones de una clase: la red va ya entrenada.

## Condiciones para incluirla, fijadas antes de medir

Oír al menos el 85 % de las veces, menos de una falsa alarma por hora de habla, menos de la mitad del procesador y al
menos 60 KB libres de memoria de programa.

## Medido en el ordenador

| Seguridad mínima | Oye la palabra | Falsas alarmas por hora de habla |
|---|---|---|
| 60 % | 84-88 % | 2,0 |
| 70 % | 80-85 % | 1,2 |
| 80 % | 77 % | 0,7 |

- Los aciertos cambian según la palabra vaya suelta o dentro de una frase, y según el ruido. El segundo sale de 6 horas
  de palabras sueltas unidas, no de conversaciones reales.
- Con 1,4 horas de ruidos variados (ESC-50, usado solo para medir) y seguridad del 80 % no hubo falsas alarmas.
- Las grabaciones son de lecturas en voz alta, cortadas de una frase. No dicen cómo irá con
  alumnado ni con el micrófono de la placa.
- El C++ da lo mismo que la red entrenada: diferencia máxima de 0,0002 en 4200 respuestas.
- Ocupa unos 16 KB de memoria de trabajo y deja unos 96 KB. En memoria de programa ocupa unos 50 KB y deja unos 120 KB
  para lo demás (estimado con la medida de la fase 1).
- El tiempo es una estimación: 1,3 millones de instrucciones por respuesta, entre el 30 % y el 40 % del procesador.
  La placa lo mide de verdad.

En el ordenador se queda en el límite: ninguna seguridad mínima cumple a la vez las dos condiciones de aciertos y
falsas alarmas. Por eso decidía la prueba en placa.

## Medido en una V2 (seguridad del 70 %)

- Oyó 18 de 20. En 10 minutos de charla no hubo falsas alarmas. En una prueba anterior, interrumpida a los 4 minutos,
  hubo dos; no consta si alguien dijo la palabra.
- 1,3 ms por trama y 39,7 ms por respuesta, sin cortes: el 48 % del procesador. Cumple, pero por poco.
- Es una sola persona, una placa y una sala. 10 minutos no bastan para medir falsas alarmas por hora.

## Cambios al incluirla

- Las cuentas van de cuatro en cuatro, con el mismo resultado y un 40 % menos de instrucciones. Se estima que baja al
  31 % del procesador; falta medirlo en placa.
- La red cede el turno cada pocas cuentas. Antes paraba el resto del programa 40 ms, y el acelerómetro se lee cada 20 ms.
  Falta comprobar en placa que un modelo de movimientos responde igual con la escucha encendida.
- `palabradatos.h` lleva la red. Los guiones de entrenamiento no están en el repositorio: solo hacen falta para otra
  palabra, y eso sería una decisión nueva.
