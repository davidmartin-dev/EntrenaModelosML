# ADR 0023: palabras de activación del alumnado en la micro:bit V2

- Estado: aceptada como experimental (2026-12-26). David la pidió para la 2.1.0 y dio por superado un prototipo con su
  voz en su placa. Después probó los dos módulos, también en la placa, sin problemas.

## Problema

La palabra «música» (ADR 0022) viene ya entrenada con cientos de voces. Un grupo de clase tiene unas decenas de
grabaciones, y con eso una red que parte de cero no aprende.

## Decisión

- Dos módulos experimentales nuevos, sin tocar `microbit_makecode`, que ya está validado: el algoritmo `audio_palabras`
  y el exportador `microbit_palabras`.
- **La misma red que «música»**, con una salida por palabra (de una a tres). El tiempo en la placa no cambia, porque
  casi todo el trabajo es común.
- **Se parte de una red que distingue 850 palabras en castellano** (`base.npz`) y se reajusta entera. Enseñar solo la
  última capa no basta.
- **El módulo lleva un banco de otras palabras** (`banco.npz`, 7 MB): 14 000 grabaciones para aprender a callar y 5000
  distintas para contar falsas alarmas. Son los rasgos en 20 bandas, no el sonido. Sale de MLCommons Multilingual Spoken
  Words en castellano (CC-BY 4.0).
- También aprende con **medias palabras** cortadas de las grabaciones del grupo, para no saltar con «pablo-».
- Hace falta **una clase para lo demás**, que se reconoce por su nombre («Otras palabras», «Ruido»…). Sin ella el módulo
  explica qué falta.
- **Se mide como responde la placa**: con ruido de fondo, dos respuestas seguidas y la seguridad del 70 % que propone el
  bloque. Si en el banco salta más de una vez por hora, el módulo hace la red más exigente antes de medir los aciertos.
- La red se ajusta con TensorFlow, que ya usan otros algoritmos. **Pruebas** la calcula con numpy.
- El modelo portable lleva `"motor": false`: sus cuentas no están en los motores comunes, solo en este exportador.
- **Cortar por palabras** es una opción de la plataforma, no del módulo: una grabación larga da un ejemplo por palabra,
  centrada. Cortar cada segundo a ciegas partía muchas palabras.

## Medido en el ordenador

Aciertos con grabaciones que no se usaron para aprender y ruido a 15 dB, con la seguridad del 70 % y la duración «Normal». Las palabras en
inglés son de Speech Commands: 8 personas que grabaron 3 veces cada una, y otras grabaciones de esas mismas personas.

| Modelo | Oye la palabra | Falsas alarmas por hora de habla en castellano |
|---|---|---|
| «pabloví» (una voz, 16 grabaciones) | 84 % (8 grabaciones con ruidos distintos) | 0 |
| «backward» | 94 % | 0,9 |
| «seven» y «zero» a la vez | 94 % y 67 % | 1,8 y 0 |
| «backward», «seven» y «zero» a la vez | 94 %, 53 % y 95 % | 0,3, 0 y 0,3 |
| «backward» y «visual», 25 personas | 78 % y 87 % | 1,5 y 0 |

- En estas pruebas ninguna palabra se confundió con otra del mismo modelo.
- Son pocas grabaciones por palabra (de 8 a 59) y el resultado de las palabras cortas cambia mucho de
  un entrenamiento a otro: «zero» va del 67 % al 95 %. Las falsas alarmas
  salen de 3 horas de palabras sueltas unidas, no de conversaciones.
- Las **voces que no grabaron** se reconocen mucho peor: 37 % en la evaluación previa. Los avisos lo dicen.
- Aprender tarda alrededor de un minuto con dos hilos.

## Medido en una V2 con el prototipo

Con «pabloví» y la voz que grabó: 19 de 20, una falsa alarma en 10 minutos de charla y 27 ms por respuesta, sin cortes.

Los módulos funcionan en la misma placa, según su prueba del 2026-12-26. No hay cuentas de aciertos de esa prueba, ni
medidas en placa con varias personas o con varias palabras a la vez.

## Descartado

- **Añadir las palabras propias a un modelo de movimientos** en la misma descarga. El exportador recibe un solo modelo.
  Se puede estudiar después.
- **Subir las grabaciones para comparar con otras voces**: los sonidos del alumnado no salen del servidor.
- **ESC-50** como ruido del banco: su licencia no permite usos comerciales. El ruido se genera.

Los guiones que hacen `base.npz` y `banco.npz` no están en el repositorio: solo hacen falta para cambiar esos archivos.
