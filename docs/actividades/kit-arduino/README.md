# Actividades con el kit de Arduino UNO R4 WiFi (experimental)

Cuatro actividades para el kit escolar. La placa mide con los módulos del kit, la plataforma entrena el modelo y la placa lo usa sola, sin ordenador ni internet.

| Actividad | Sensores | Clases | Nivel | Sesiones | Situación del kit |
| --- | --- | --- | --- | --- | --- |
| [1. El cubo que se reconoce](1-cubo.md) | Acelerómetro | Cara 1 a Cara 6, Agitar | 1º-3º ESO | 2-3 | 6, El cubo inteligente |
| [2. ¿Cómo está el aula?](2-aula.md) | Luz y sonido por tonos | Vacía, En silencio, En grupos, Recreo | 2º-4º ESO | 2-3 | 2, Medidor de luz del aula |
| [3. ¿Está bien la máquina?](3-maquina.md) | Acelerómetro y sonido por tonos | Parada, Normal, Desequilibrada | 4º ESO a Bachillerato | 3 | Nueva |
| [4. ¿Qué suena?](4-que-suena.md) | Sonido por tonos | Palmada, Silbato, Voz, Silencio, Ruido de clase | 3º ESO a Bachillerato | 2-3 | Nueva |

Empieza por la 1: usa un solo sensor y se comprueba a simple vista.

Las situaciones del kit son las de la página [Kit Arduino](https://e4cyl.complubot.com/kit-arduino.html). Allí el alumnado escribe las reglas; aquí las aprende un modelo. Comparar las dos soluciones es la mejor pregunta de cada ficha.

**Hace falta:** por grupo, el kit, un cable USB de datos y un ordenador con el IDE de Arduino y Chrome o Edge. Para usar la placa sin cable, una batería USB. La administración debe haber instalado los módulos «Árbol para el kit de Arduino» y «Kit de Arduino UNO R4 WiFi» (ver la [guía del kit](../../kit-arduino.md)).

## Pasos comunes

1. **Crear el proyecto** de tipo **Números (sensores)** y las clases, con los nombres y en el orden de la ficha. El programa los usa.
2. **Descargar el registro** con **Registrar con el kit de Arduino**: marca solo los sensores de la ficha, y el potenciómetro, el pulsador y la pantalla si los tienes.
3. **Conectar** cada módulo como dice `conexiones.html`, con la placa sin corriente, y subir el programa.
4. **Comprobar los sensores** en la gráfica de `lector.html`: si mueves o tapas uno, tiene que cambiar.
5. **Grabar.** Elige la clase y graba: son 10 filas, una por segundo. Haz al menos **3 tandas por clase** y cambia algo en cada una.
6. **Importar.** Guarda el CSV en el lector e impórtalo en el proyecto. Las filas repetidas se descartan.
7. **Grabar las filas de prueba.** Pulsa **Borrar la placa** y graba **1 tanda más por clase**, mejor con otra persona. Guarda este segundo CSV, pero **no lo importes**.
8. **Entrenar** con **Árbol para el kit de Arduino**, una vez con un árbol y otra con el bosque.
9. **Medir los aciertos.** En **3. Pruebas**, elige un modelo, marca **Comparar con otro modelo** y sube el segundo CSV. Sale una tabla con los aciertos de cada clase.
10. **Mirar cómo decide** en la ficha del modelo: ¿qué medida pregunta primero?
11. **Llevarlo a la placa.** En **4. Descargas**, descarga **Kit escolar de Arduino (UNO R4 WiFi)**. En «tu parte» del programa, cambia `alEmpezar` y `enCadaMedida` por las de la ficha. No toques el resto.

Si el IDE dice que un nombre como `CLASE_AGITAR` no existe, la clase del proyecto se llama de otra forma. Los nombres correctos están en la línea `enum` del programa, sin tildes ni espacios.

**Si el modelo falla,** mira qué clases confunde y graba más filas de esas. Después, entrena y lleva el modelo otra vez a la placa.

## Evaluación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 25 filas distintas o más por clase, con situaciones variadas | Pocas filas o casi iguales |
| Prueba | Mide con filas que el modelo no ha visto y explica los fallos | Solo mira el porcentaje de la ficha |
| Programa | Funciona en la placa y tiene un cambio propio | Usa el programa sin cambios |
| Reflexión | Compara el modelo con una regla «si... entonces» y dice cuándo conviene cada uno | Dice que falla, sin explicar por qué |
