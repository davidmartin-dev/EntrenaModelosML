# Actividad 3. Un robot que obedece a la voz

**Nivel:** 4º de ESO, Bachillerato o FP · **Duración:** 3 o 4 sesiones de 50 minutos · **Agrupamiento:** equipos de 3 · **Tipo de proyecto:** sonidos

Cada equipo entrena un modelo que reconoce cuatro órdenes de voz y el silencio, y lo usa para mover un personaje de TurboWarp o, con más tiempo, una placa ESP32-S3 con micrófono. Es la más exigente de las tres primeras: los sonidos varían mucho (voces, distancia, ruido) y la clase «fondo» es imprescindible.

## Objetivos

- Reunir datos de audio representativos: varias voces, distancias y ruido de fondo.
- Comparar algoritmos (huella MFCC frente a red con espectrograma) en aciertos, tamaño y velocidad.
- Usar el modelo en un sistema que actúa: umbral de confianza y reconocimiento continuo.

## Preparación

- Un proyecto de sonidos por equipo.
- Ordenadores con micrófono (o auriculares con micrófono). La dirección debe empezar por `https://`.
- Para la opción con placa: una ESP32-S3 con micrófono (por ejemplo, XIAO ESP32S3 Sense) y el IDE de Arduino con el núcleo de ESP32 instalado. Las instrucciones de **Descargas** dicen qué hace falta.
- Opcional: el conjunto `ejemplos/` *audio_ordenes* (240 grabaciones en inglés de Speech Commands) para comparar con un conjunto grande.

Instrucciones para el proyecto (copiar y pegar):

```markdown
## Reto: órdenes de voz

Clases: **adelante**, **atras**, **izquierda**, **derecha** y **fondo**.

1. Graba cada orden **20 veces** o más con el **Micrófono**: cada segundo es un ejemplo, así que di la orden una vez por segundo.
2. Que graben **todas las personas del equipo**, a distintas distancias.
3. En **fondo**, graba 30 segundos de silencio, de ruido del aula y de gente hablando de otras cosas.
4. Entrena con *Huella del sonido* y con *Reconocedor de sonidos (espectrograma)*, y compara.
```

## Sesión 1: grabar

1. **(10 min) Arranque.** Escuchad la misma palabra dicha por tres personas. ¿Suena igual? ¿Qué cambia? Explica que el modelo no recibe la palabra, sino un segundo de sonido, que la plataforma convierte en una especie de imagen del sonido (espectrograma).
2. **(30 min) Grabación.** Por turnos, en un rincón tranquilo y después en el aula normal. Cada segundo grabado es un ejemplo: conviene decir la orden centrada en cada segundo. Escuchad algunos ejemplos y mandad a la papelera los que estén cortados.
3. **(10 min) Fondo.** Graba la clase **fondo**. Sin ella, el robot se moverá con cualquier ruido.

## Sesión 2: entrenar y comparar

1. **(15 min) Dos modelos.** Entrenad *Huella del sonido (MFCC + árboles)* y *Reconocedor de sonidos (espectrograma)*. Mirad en sus fichas los aciertos, el tamaño y el tiempo de entrenamiento.
2. **(20 min) Pruebas.** En **3. Pruebas**, *Comparar con otro modelo* y micrófono en continuo. Que pruebe alguien de otro equipo: ¿entiende su voz?
3. **(15 min) Mejorar.** Grabad lo que falla (otra voz, más lejos, más ruido) y volved a entrenar.

## Sesión 3 (y 4): un robot que obedece

**Opción A, TurboWarp.** En **4. Descargas → TurboWarp**, cargad la extensión y programad:

- `escuchar sin parar [encender]` al pulsar la bandera verde;
- `cuando se reconozca [izquierda]` → girar y mover; lo mismo con las otras órdenes;
- ignorar las órdenes con `confianza de [clase reconocida]` menor que 70, para que el ruido no mueva al personaje.

**Opción B, placa ESP32-S3.** En **4. Descargas → ESP32-S3**, elegid vuestra placa y *El micrófono de la placa*. Abrid el proyecto en el IDE de Arduino siguiendo el `LEEME.md` (ajustes de la placa, PSRAM y particiones) y cargadlo. El monitor serie muestra la orden reconocida y su confianza. Reto: encender un LED distinto por orden, o mover dos servos o un coche robot.

**(15 min) Puesta en común:**

- ¿Qué algoritmo funcionó mejor con voces nuevas? ¿Y en la placa, cuál cabe y cuál responde antes?
- ¿Qué pasaba antes de tener una buena clase «fondo»?
- ¿Qué riesgos tiene un asistente de voz que siempre escucha? ¿Dónde están las grabaciones de esta plataforma? (En el servidor del centro, no en internet.)

## Para ir más allá

- Usar *YAMNet* (más preciso, pero no cabe en la placa) y discutir el equilibrio entre precisión y tamaño.
- Medir en la placa cuánto tarda cada reconocimiento.
- Añadir una palabra de activación («robot») como clase aparte, y que el robot solo obedezca después de oírla.

## Evaluación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Datos de audio | Varias voces y distancias, clase «fondo» completa | Una sola voz o sin «fondo» |
| Comparación | Compara dos algoritmos con datos (aciertos, tamaño, tiempo) | Elige sin comparar |
| Prueba con otras personas | Prueba con voces ajenas y mejora | Solo prueba con su voz |
| Sistema | Usa umbral de confianza y responde bien en el aula | Se activa con cualquier ruido |
| Reflexión | Habla de privacidad y de límites del modelo | No relaciona con usos reales |
