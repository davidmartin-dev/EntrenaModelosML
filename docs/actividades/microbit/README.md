# Actividades con micro:bit V2 (experimental)

Cinco actividades adaptadas de los [proyectos con CreateAI](https://microbit.org/projects/make-it-code-it/) de la Fundación Micro:bit. La placa recoge los datos, la plataforma entrena el modelo y la placa lo usa sola, sin ordenador ni internet.

| Actividad | Sensores | Clases | Nivel | Sesiones |
| --- | --- | --- | --- | --- |
| [1. Temporizador de ejercicio](1-temporizador-ejercicio.md) | Acelerómetro | Ejercicio, Sin ejercicio | 1º-2º ESO | 2 |
| [2. Temporizador de actividades](2-temporizador-actividades.md) | Acelerómetro | Andar, Saltar, Quieto | 1º-3º ESO | 2 |
| [3. Amigo cuentacuentos](3-amigo-cuentacuentos.md) | Acelerómetro | Saltar, Rodar, Dormir | 1º-2º ESO | 2-3 |
| [4. Interruptor de luz](4-interruptor-luz.md) | Acelerómetro y micrófono | Palmada, Saludo, Quieto | 2º-4º ESO | 2-3 |
| [5. Registro deportivo](5-registro-deportivo.md) | Acelerómetro | Quieto, Andar, Correr | 3º ESO a Bachillerato | 3 |

Empieza por la 1: tiene solo dos clases y se comprueba con un cronómetro. La 4 es la más difícil, porque los gestos son cortos.

**Hace falta:** por grupo, una micro:bit V2 con cable USB, portapilas y una correa o una goma, y un ordenador con internet para abrir MakeCode. El administrador debe haber instalado los módulos «Árbol para micro:bit V2» y «micro:bit V2 (MakeCode)» (ver la [guía de micro:bit](../../microbit.md)).

## Pasos comunes

1. **Crear el proyecto** de tipo **Números (sensores)** y las clases, con los nombres exactos de la ficha. El programa los usa.
2. **Descargar el programa de registro** con **Registrar con micro:bit**: una placa y solo los sensores de la ficha. Importarlo en MakeCode y cargarlo en la placa.
3. **Grabar.** Coloca la placa, elige la clase con **B** y pulsa **A**: graba 10 filas, una por segundo. Haz al menos **3 tandas por clase**. Empieza el movimiento antes de pulsar A, o pide a otra persona que la pulse.
4. **Pasar las filas.** Conecta la placa, descarga el CSV de **MY_DATA.HTM** e impórtalo en el proyecto. Guarda el archivo.
5. **Grabar las filas de prueba.** Borra lo guardado (**A+B** dos veces) y graba **1 tanda más por clase**, mejor con otra persona. Descarga este segundo CSV, pero **no lo importes**.
6. **Entrenar** con **Árbol para micro:bit V2**, una vez con un árbol y otra con el bosque pequeño. Lee las **Comprobaciones** de la ficha.
7. **Medir los aciertos.** En **3. Pruebas**, elige el modelo, marca **Comparar con otro modelo** y sube el segundo CSV con **Probar un archivo .csv**. Sale una tabla con los aciertos de cada clase y, debajo, las filas que falla.
8. **Llevarlo a la placa.** En **4. Descargas**, descarga **micro:bit V2 (MakeCode)** e impórtalo en MakeCode.
9. **Poner el programa.** En MakeCode, pulsa **JavaScript**, borra todo lo que hay en `main.ts`, pega el programa de la ficha y vuelve a **Bloques**. Pulsa **Descargar** para cargarlo en la placa.

Si MakeCode marca en rojo un nombre como `ClaseML.Saltar`, la clase del proyecto se llama de otra forma. Escribe `ClaseML.` y elige el nombre correcto de la lista. Las tildes y los espacios desaparecen: «Sin ejercicio» es `ClaseML.SinEjercicio`.

**Si el modelo falla,** mira qué clases confunde, borra las filas mal grabadas y graba más de esas clases. Después, entrena, descarga y pega el programa otra vez.

## Comparar con CreateAI

[micro:bit CreateAI](https://createai.microbit.org) hace lo mismo con una red neuronal y solo con el acelerómetro. Comparar las dos herramientas es una buena actividad para terminar, y ayuda a mejorar esta plataforma.

CreateAI necesita Chrome o Edge, y [una placa con Bluetooth o dos placas sin él](https://microbit.org/get-started/user-guide/microbit-createai/).

1. Usa las mismas clases, la misma persona, la misma posición de la placa y el mismo número de segundos grabados en las dos.
2. Entrena en las dos y carga cada modelo en la placa, uno después del otro.
3. Escribe una lista desordenada con 10 repeticiones de cada clase. Una persona la lee, otra hace el movimiento durante 3 segundos y otra apunta lo que responde la placa.
4. Repite la misma lista con el otro modelo.

| Clase | Aciertos con EntrenaModelosML | «No lo sé» | Aciertos con CreateAI | Sin respuesta |
| --- | --- | --- | --- | --- |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |
| | de 10 | | de 10 | |

Con 10 repeticiones, una diferencia de uno o dos aciertos puede ser casualidad.

Para la puesta en común: ¿cuál responde antes? ¿Cuál explica por qué decide? ¿Dónde se quedan los datos en cada una?

## Evaluación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 30 filas o más por clase, variadas y con la placa siempre igual | Pocas filas o todas iguales |
| Prueba | Mide con filas que el modelo no ha visto y explica los fallos | Solo mira el porcentaje de la ficha |
| Programa | Funciona en la placa y tiene un cambio propio | Usa el programa sin cambios |
| Reflexión | Explica qué no puede reconocer el modelo y por qué | Dice que falla, sin explicar por qué |
