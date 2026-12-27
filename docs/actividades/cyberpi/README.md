# Actividades con CyberPi (experimental)

Cuatro actividades para la CyberPi de Makeblock. La placa recoge los datos, la plataforma entrena el modelo y la placa lo usa sola, sin ordenador ni internet. Cada ficha trae el programa con bloques y en Python: elige uno.

| Actividad | Material | Clases | Nivel | Sesiones |
| --- | --- | --- | --- | --- |
| [1. Temporizador de ejercicio](1-temporizador-ejercicio.md) | Solo la placa | Ejercicio, Descanso | 1º-2º ESO | 2 |
| [2. La caja vigilada](2-caja-vigilada.md) | Distancia y luz | Cerrada, Abierta, Mano dentro | 1º-3º ESO | 2 |
| [3. ¿Riego la planta?](3-riego.md) | Humedad del suelo y luz | Regar, Esperar, No regar | 2º-4º ESO | 2-3 |
| [4. Órdenes con un objeto de color](4-ordenes-color.md) | Smart Camera | Izquierda, Derecha, Cerca, Nada | 3º ESO a Bachillerato | 3 |

Empieza por la 1, que no necesita ningún módulo. La 4 está **sin probar con una Smart Camera real**: pruébala tú antes de llevarla a clase.

**¿Tienes otros sensores?** Cambia los de la ficha. El programa de registro y el modelo se adaptan solos a los que elijas. Usa uno que cambie claramente entre una clase y otra.

**Hace falta:** por grupo, una CyberPi con cable USB, los módulos de la ficha y un ordenador con Chrome o Edge e internet para abrir mBlock. Para usar la placa sin cable, una batería. La administración debe haber instalado el módulo «CyberPi (mBlock)» (ver la [guía de CyberPi](../../cyberpi.md)).

**Para programar con bloques**, el profesorado instala antes la extensión con una cuenta de Makeblock (ver [Con bloques](../../cyberpi.md#con-bloques)). Mientras no esté publicada, solo funciona con la cuenta que la instaló. Con Python no hace falta ninguna cuenta para abrir el proyecto.

## Pasos comunes

1. **Crear el proyecto** de tipo **Números (sensores)** y las clases, con los nombres exactos de la ficha. El programa los usa.
2. **Descargar el registro** con **Registrar con CyberPi**: marca solo los sensores de la ficha. Descarga también `lector.html`.
3. **Subir el registro** desde ide.mblock.cc, en modo **Subir**. Desconecta la placa en mBlock, sin quitar el cable, y conéctala en `lector.html`.
4. **Comprobar los sensores** en la pantalla. Un sensor sin conectar marca 0: tócalo o tápalo y mira si cambia.
5. **Grabar.** Elige la clase con el joystick y pulsa **B**: graba 10 filas, una por segundo. Haz al menos **3 tandas por clase**, y cambia algo en cada una. Las filas repetidas se descartan al importar.
6. **Importar.** Guarda el CSV en el lector e impórtalo en el proyecto.
7. **Grabar las filas de prueba.** Desconecta el cable y vuelve a conectarlo para que la placa empiece de cero, recarga la página del lector, conecta y graba **1 tanda más por clase**, mejor con otra persona. Guarda este segundo CSV, pero **no lo importes**.
8. **Entrenar** con **Árbol de decisión** y con **Bosque aleatorio**.
9. **Medir los aciertos.** En **3. Pruebas**, elige un modelo, marca **Comparar con otro modelo** y sube el segundo CSV. Sale una tabla con los aciertos de cada clase.
10. **Llevarlo a la placa.** En **4. Descargas**, busca **CyberPi (mBlock)** y elige **Python** o **Bloques**.
    - **Python:** abre el `.mblock` y cambia `al_empezar` y `en_cada_medida` por las de la ficha. No toques el resto.
    - **Bloques:** abre mBlock con la extensión, monta el programa de la ficha y pega el texto de `modelo.txt` en **usar el modelo**.

Si la placa muestra bien la clase pero tu programa no hace nada, mira cómo has escrito el nombre. En Python va sin tildes, como sale en la pantalla.

**Si el modelo falla,** mira qué clases confunde y graba más filas de esas. Después, entrena y lleva el modelo otra vez a la placa.

## Evaluación

| Criterio | Conseguido | En proceso |
| --- | --- | --- |
| Datos | 25 filas distintas o más por clase, con situaciones variadas | Pocas filas o casi iguales |
| Prueba | Mide con filas que el modelo no ha visto y explica los fallos | Solo mira el porcentaje de la ficha |
| Programa | Funciona en la placa y tiene un cambio propio | Usa el programa sin cambios |
| Reflexión | Explica qué no puede reconocer el modelo y por qué | Dice que falla, sin explicar por qué |
