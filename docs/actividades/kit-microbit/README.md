# Actividades con el kit de micro:bit V2 (experimental)

Cinco actividades para el kit escolar. La placa mide con los módulos del kit y con sus propios sensores, la plataforma entrena el modelo y la placa mueve las salidas del kit sola, sin ordenador ni internet.

| Actividad | Sensores | Clases | Nivel | Sesiones | Situación del kit |
| --- | --- | --- | --- | --- | --- |
| [1. La maceta que avisa](1-maceta.md) | Humedad de tierra y luz LDR | Bien, Necesita agua, Demasiado sol | 1º-3º ESO | 2-3 | 6, La maceta inteligente |
| [2. La caja que nota quién la toca](2-caja.md) | Acelerómetro, vibración y luz LDR | En reposo, La mueven, La golpean, Abierta | 1º-3º ESO | 2-3 | 5, Alarma para una caja secreta |
| [3. Aparcar mejor](3-aparcar.md) | Ultrasonidos | Quieto, Se acerca despacio, Se acerca deprisa, Se aleja | 2º-4º ESO | 2 | 9, Aparcar con el oído |
| [4. Gestos con el joystick](4-joystick.md) | Joystick | Quieto, Círculo, Zigzag, Sacudida | 1º-4º ESO | 2 | 10, Atrapa la moneda |
| [5. Sonidos del aula](5-sonidos.md) | Micrófono de la placa, por tonos | Palmada, Silbato, Voz, Silencio, Ruido de clase | 3º ESO a Bachillerato | 2-3 | Nueva |

Empieza por la 4, que solo necesita un módulo y se graba en pocos minutos. Para la 5 basta con la placa, aunque la tira de ledes la hace más vistosa.

Las situaciones del kit son las de la página [Kit micro:bit](https://e4cyl.complubot.com/kit-microbit.html), pensadas para 6º de Primaria. Allí el alumnado escribe las reglas; aquí las aprende un modelo, y por eso estas fichas son para ESO y Bachillerato. Comparar las dos soluciones es la mejor pregunta de cada ficha.

**Hace falta:** por grupo, el kit con las pilas de la placa de expansión, un cable USB de datos y un ordenador con Chrome o Edge e internet para abrir MakeCode. La administración debe haber instalado los módulos «Árbol para el kit de micro:bit» y «Kit de micro:bit V2» (ver la [guía del kit](../../kit-microbit.md)).

## Pasos comunes

1. **Crear el proyecto** de tipo **Números (sensores)** y las clases, con los nombres exactos de la ficha. El programa los usa.
2. **Descargar el registro** con **Registrar con el kit de micro:bit**: marca solo los sensores de la ficha.
3. **Conectar** cada módulo como dice `conexiones.html`, con la placa de expansión apagada y sin el cable USB. Después, enciende las pilas, importa el `.mkcd` en MakeCode, descárgalo a la placa y cierra esa pestaña.
4. **Comprobar los sensores** en la gráfica de `lector.html`: si usas uno, tiene que cambiar.
5. **Grabar.** Elige la clase con **B** y pulsa **A**, o hazlo desde el lector: graba 10 filas, una por segundo. Haz al menos **3 tandas por clase** y cambia algo en cada una.
6. **Importar.** Guarda el CSV en el lector e impórtalo en el proyecto. Las filas repetidas se descartan.
7. **Grabar las filas de prueba.** Pulsa **Borrar la placa** y graba **1 tanda más por clase**, mejor con otra persona. Guarda este segundo CSV, pero **no lo importes**.
8. **Entrenar** con **Árbol para el kit de micro:bit**, una vez con un árbol y otra con el bosque.
9. **Medir los aciertos.** En **3. Pruebas**, elige un modelo, marca **Comparar con otro modelo** y sube el segundo CSV. Sale una tabla con los aciertos de cada clase.
10. **Mirar cómo decide** en la ficha del modelo: ¿qué medida pregunta primero?
11. **Llevarlo a la placa.** En **4. Descargas**, descarga **Kit escolar de micro:bit (V2, MakeCode)** e importa su `.mkcd`. Su hoja `conexiones.html` dice dónde va cada salida. Pulsa **A** en la placa para probarlas.
12. **Poner el programa.** En MakeCode, pulsa **JavaScript**, borra todo lo que hay en `main.ts`, pega el programa de la ficha y vuelve a **Bloques**. Pulsa **Descargar** para cargarlo en la placa.

Si MakeCode marca en rojo un nombre como `ClaseML.Quieto`, la clase del proyecto se llama de otra forma. Escribe `ClaseML.` y elige el nombre correcto de la lista. Las tildes y los espacios desaparecen: «Necesita agua» es `ClaseML.NecesitaAgua`.

**Si el modelo falla,** mira qué clases confunde y graba más filas de esas. Después, entrena, descarga y pega el programa otra vez.

## Evaluación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 25 filas distintas o más por clase, con situaciones variadas | Pocas filas o casi iguales |
| Prueba | Mide con filas que el modelo no ha visto y explica los fallos | Solo mira el porcentaje de la ficha |
| Programa | Funciona en la placa y tiene un cambio propio | Usa el programa sin cambios |
| Reflexión | Compara el modelo con una regla «si... entonces» y dice cuándo conviene cada uno | Dice que falla, sin explicar por qué |
