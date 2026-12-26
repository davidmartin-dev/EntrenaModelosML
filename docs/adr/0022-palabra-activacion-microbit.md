# ADR 0022: prueba de una palabra de activación en la micro:bit V2

- Estado: en prueba (2026-12-26). David pidió probar una sola palabra en paralelo, que entra en la 2.1.0 solo si
  funciona en una placa y no retrasa la publicación. Falta la prueba en placa: nada de esto está en la plataforma.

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

## Lo que falta

En el ordenador se queda en el límite: ninguna seguridad mínima cumple a la vez las dos condiciones de aciertos y
falsas alarmas. Decide la prueba en placa. Si no la supera, pasa a una versión posterior sin retrasar la 2.1.0.
