# Actividad 1. Un asistente que entiende

**Nivel:** 1º y 2º de ESO · **Duración:** 2 sesiones de 50 minutos · **Agrupamiento:** parejas · **Tipo de proyecto:** textos

El alumnado entrena un modelo que reconoce la intención de una frase (saludar, despedirse, pedir ayuda o dar las gracias). Después programa en TurboWarp un personaje que contesta según lo que se le escribe.

## Objetivos

- Entender que un modelo aprende de ejemplos y que se equivoca con lo que no ha visto.
- Distinguir entrenar, probar y usar un modelo.
- Usar la confianza de un modelo para decidir en un programa.

## Preparación

- Un proyecto de textos por pareja. Créalos tú o reparte el código del grupo.
- Ordenadores con navegador y acceso a [TurboWarp](https://turbowarp.org) (también funciona la versión de escritorio, sin conexión).
- Opcional: el conjunto `ejemplos/texto_asistente` (30 frases por clase), para comparar al final con un conjunto «de fuera».

Instrucciones para el proyecto (copiar y pegar):

```markdown
## Reto: un asistente que entiende

Crea cuatro clases: **saludar**, **despedirse**, **pedir_ayuda** y **dar_gracias**.

1. Escribe al menos **15 frases distintas** en cada clase. Inventa: formales, informales, cortas, largas, con faltas...
2. Entrena con *Cuenta de palabras* y prueba con frases nuevas en **3. Pruebas**.
3. Apunta tres frases en las que se equivoque.
4. Descárgalo para **TurboWarp** y haz que tu personaje conteste.
```

## Sesión 1: datos, entrenamiento y pruebas

1. **(10 min) Arranque.** Pregunta a la clase cómo sabría un ordenador que «¡ey, qué pasa!» es un saludo. Recoge ideas: ¿una lista de palabras? ¿Y si escribo «buenas»? Presenta la idea de aprender de ejemplos.
2. **(20 min) Datos.** Cada pareja entra en su proyecto, crea las cuatro clases y escribe sus frases. Insiste en la variedad.
3. **(10 min) Entrenar.** En **2. Generar modelo**, con *Cuenta de palabras (Naive Bayes)*. Tarda unos segundos. Abrid la ficha: ¿qué porcentaje de aciertos sale? ¿Qué clases confunde?
4. **(10 min) Probar.** En **3. Pruebas**, activando «probar al escribir». Cada pareja busca frases que engañen al modelo y las apunta.

## Sesión 2: mejorar y usar

1. **(10 min) Mejorar.** Añadid ejemplos parecidos a las frases que fallaban y volved a entrenar. Comparad el modelo nuevo con el anterior en **Pruebas** (*Comparar con otro modelo*).
2. **(25 min) TurboWarp.** En **4. Descargas → TurboWarp**, descargad el .zip y seguid las **Instrucciones**: abrir el proyecto de ejemplo (`Archivo → Cargar desde tu ordenador`, aceptando la extensión **sin sandbox**) o cargar la extensión en un proyecto propio (botón de extensiones → **Extensión personalizada** → pestaña **Archivo**). Retos:
   - El personaje pregunta con «preguntar y esperar», reconoce la `respuesta` con `reconocer el texto [respuesta]` y dice algo distinto según la `clase reconocida`.
   - Si la `confianza de [clase reconocida]` es menor que 60, dice «No te he entendido».
3. **(15 min) Puesta en común.** Preguntas:
   - ¿Qué frases engañaban al modelo? ¿Por qué creéis que fallaba?
   - Si todas las frases de «saludar» las escribe la misma persona, ¿entenderá a otra?
   - ¿Qué diferencia hay entre este asistente y uno que solo busca la palabra «hola»?

## Para ir más allá

- Añadir una clase **otra_cosa** con frases que no son de ninguna de las cuatro, para que el asistente sepa decir que no ha entendido.
- Probar *Palabras importantes (regresión logística)* y comparar con la cuenta de palabras.
- Intercambiar modelos entre parejas: ¿funciona igual el modelo de otra pareja con vuestras frases?

## Evaluación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Datos | 4 clases con 15 frases variadas o más | Pocas frases o muy parecidas |
| Pruebas | Encuentra y explica fallos del modelo | Solo prueba frases que ya estaban |
| Mejora | Añade ejemplos con intención y compara modelos | Vuelve a entrenar sin cambiar nada |
| Programa | El personaje contesta y usa la confianza | El personaje contesta siempre lo mismo |
| Reflexión | Relaciona los fallos con los ejemplos | No explica los fallos |
