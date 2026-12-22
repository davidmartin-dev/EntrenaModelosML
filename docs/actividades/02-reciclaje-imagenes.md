# Actividad 2. ¿A qué contenedor va?

**Nivel:** 2º a 4º de ESO · **Duración:** 3 sesiones de 50 minutos · **Agrupamiento:** equipos de 3 o 4 · **Tipo de proyecto:** imágenes

Cada equipo entrena un modelo que reconoce, con la cámara, a qué contenedor va un residuo. Después lo usa en una página web o en una app del móvil. La actividad sirve para hablar de la variedad de los datos, de la clase «nada» y de la matriz de confusión.

## Objetivos

- Reunir un conjunto de imágenes variado y equilibrado.
- Interpretar los aciertos por clase y la matriz de confusión.
- Reconocer los sesgos de un conjunto de datos (fondo, luz, objetos repetidos).

## Preparación

- Un proyecto de imágenes por equipo.
- Ordenadores con webcam (o portátiles). La dirección de la plataforma debe empezar por `https://` para que funcione la cámara.
- Residuos limpios de cada tipo: latas, bricks, botellas de plástico, papel y cartón, cáscaras de fruta de plástico o dibujadas... Unos 5 o 6 objetos distintos por clase.
- Opcional, para la sesión 3: móviles Android con [MIT App Inventor](https://ai2.appinventor.mit.edu) y la app MIT AI2 Companion.

Instrucciones para el proyecto (copiar y pegar):

```markdown
## Reto: ¿a qué contenedor va?

Clases: **amarillo** (envases), **azul** (papel y cartón), **marron** (orgánico) y **nada** (la mesa vacía).

1. Haz **30 fotos** de cada clase con la **Cámara** (usa la ráfaga y mueve el objeto).
2. Usa **objetos distintos** y cambia el fondo y la luz de vez en cuando.
3. Entrena con *Reconocedor de imágenes (MobileNet)*.
4. Mira la **ficha**: ¿qué clases confunde?
```

## Sesión 1: reunir imágenes

1. **(10 min) Arranque.** Enseña una lata y pregunta: ¿cómo sabe una persona que va al amarillo? ¿Por el color, la forma, el material? ¿Qué tendría que ver un ordenador?
2. **(30 min) Fotos.** Cada equipo crea las clases y hace las fotos con la cámara. Reparte roles: quien sostiene, quien dispara y quien revisa. Insiste en la clase **nada**: sin ella, el modelo siempre dirá un contenedor, aunque no haya nada delante.
3. **(10 min) Revisión.** Borrad las fotos movidas o en las que no se ve el objeto (selección y **Papelera**).

## Sesión 2: entrenar, medir y mejorar

1. **(10 min) Entrenar** con MobileNet. Mientras entrena, mira la cola en tu **Panel**: hay varios equipos a la vez.
2. **(15 min) Leer la ficha.**
   - ¿Qué porcentaje de aciertos tiene el modelo y con cuántas fotos se ha medido?
   - En la **matriz de confusión**, cada fila es la clase real y cada columna la respuesta del modelo. ¿Qué clases confunde? ¿Tiene sentido (un brick y una caja de cartón se parecen)?
3. **(15 min) Probar con lo que no ha visto.** En **3. Pruebas**, con la cámara en vivo, usad objetos que no estaban en las fotos y apuntad qué pasa. Después, cambiad de mesa con otro equipo: otro fondo y otra luz.
4. **(10 min) Mejorar.** Añadid fotos de los casos que fallan, volved a entrenar y comparad los dos modelos.

## Sesión 3: usarlo fuera

Elige una de las dos opciones:

- **Página web (más sencillo):** en **4. Descargas → Página web (HTML)**, descargad la página y abridla con doble clic. Funciona sin conexión, con la cámara del ordenador. Reto: imprimid carteles de los contenedores y comprobad si la página acierta con residuos traídos de casa.
- **App Inventor (más completo):** en **4. Descargas → App Inventor**, importad la app de ejemplo `.aia`, probadla con el Companion y cambiadla para que, según la clase, cambie el color de la pantalla y diga el contenedor en voz alta (`TextoAVoz`).

**(15 min) Puesta en común:**

- ¿Qué equipo ha conseguido el modelo que mejor funciona con objetos nuevos? ¿Qué hizo distinto?
- Si todas las fotos de «amarillo» son latas rojas, ¿qué ha aprendido el modelo en realidad?
- ¿Usaríais este modelo en una planta de reciclaje de verdad? ¿Qué haría falta?

## Para ir más allá

- Entrenar con *MobileNet 96 px* y llevarlo a una placa ESP32-S3 con cámara (por ejemplo, la XIAO ESP32S3 Sense). Las instrucciones de **Descargas** explican cómo compilarlo en el ordenador.
- Probar *Parecido a los ejemplos (k vecinos)*, que es casi instantáneo tras entrenar con MobileNet, y discutir por qué.

## Evaluación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Conjunto de datos | Clases equilibradas, objetos y fondos variados, clase «nada» | Pocas fotos, un solo objeto por clase o sin «nada» |
| Interpretación | Explica la matriz de confusión con ejemplos | Solo mira el porcentaje total |
| Mejora | Detecta un sesgo y lo corrige con nuevos datos | Repite el entrenamiento sin cambios |
| Uso | La página o la app funcionan con residuos nuevos | Solo funciona con los objetos de las fotos |
| Trabajo en equipo | Roles repartidos y rotados | Una persona hace todo |
