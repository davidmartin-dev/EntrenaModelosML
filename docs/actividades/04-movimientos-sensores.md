# Actividad 4. ¿Qué estoy haciendo? Un detector de movimientos

**Nivel:** 3º-4º de ESO, Bachillerato y FP · **Duración:** 3 sesiones de 50 minutos · **Agrupamiento:** grupos de 3 · **Tipo de proyecto:** números (sensores)

Cada grupo mide con un acelerómetro cómo se mueve una persona (quieta, andando, corriendo o saltando), entrena un árbol de decisión que lo reconoce y lo lleva a la placa, que dice en directo qué movimiento está viendo. A diferencia de las imágenes o los sonidos, aquí los datos son **números que el propio alumnado decide medir**: qué resumir de cada segundo es parte del problema.

## Objetivos

- Entender que un modelo aprende de medidas, y que elegir qué medir (las *columnas*) importa tanto como el algoritmo.
- Leer un árbol de decisión: qué pregunta hace en cada paso y por qué.
- Relacionar la importancia de cada columna con lo que pasa físicamente.
- Llevar un modelo a un microcontrolador y probarlo con datos reales.

## Preparación

- Un proyecto de tipo **Números (sensores)** por grupo.
- Por grupo: una placa **ESP32** (o Raspberry Pi Pico) con **MicroPython**, un acelerómetro **MPU6050**, cables, un cable USB y una batería USB o un cable largo. Un ordenador con [Thonny](https://thonny.org).
- El programa de medida [`ejemplos/numeros_movimiento/medir.py`](../../ejemplos/numeros_movimiento/medir.py). Escribe cada segundo una fila con 5 números: la media de cada eje (`media_x`, `media_y`, `media_z`), cuánto varía la aceleración (`variacion`) y su valor más alto (`pico`).
- **Sin placas:** el conjunto [`ejemplos/numeros_movimiento`](../../ejemplos/numeros_movimiento) tiene 40 filas por clase con las mismas columnas. Son datos **simulados**: sirven para hacer las sesiones 1 y 2, pero no para sacar conclusiones sobre movimientos reales. Se importan arrastrando los cuatro `.csv` al editor, uno en cada clase.

Conexiones del MPU6050: VCC a 3V3, GND a GND, SDA al pin 21 y SCL al 22 del ESP32 (en la Pico, SDA al GP0 y SCL al GP1, cambiando la línea `I2C_BUS` de `medir.py`).

Instrucciones para el proyecto (copiar y pegar):

```markdown
## Reto: ¿qué estoy haciendo?

Crea cuatro clases: **quieto**, **andando**, **corriendo** y **saltando**.

1. Sujeta la placa a la cintura, siempre igual (la misma posición y orientación).
2. Con `medir.py` en Thonny, mide **al menos 30 segundos de cada movimiento**. Cada segundo es una fila.
3. Pega las filas en su clase. La primera línea de la consola son los nombres de las columnas: ponlos con *Cambiar los nombres de las columnas*.
4. Entrena con *Árbol de decisión* y mira el árbol en la ficha del modelo. Apunta qué pregunta hace primero.
5. Descárgalo para **MicroPython** y haz que la placa diga en directo qué estás haciendo.
```

## Sesión 1: medir

1. **(10 min) Arranque.** Pregunta: ¿cómo sabe un reloj deportivo que estás corriendo? Dibuja en la pizarra lo que mediría un acelerómetro de pie (la gravedad, 9,8 m/s², hacia abajo) y al saltar (subidas y bajadas grandes). Presenta las cinco columnas: no se guarda cada medida, sino un **resumen de cada segundo**.
2. **(10 min) Montaje.** Cada grupo conecta el MPU6050, abre `medir.py` en Thonny y lo ejecuta con la placa quieta sobre la mesa. Debe salir `media_z` cerca de 9,8 (o de -9,8, según cómo esté el sensor) y una `variacion` pequeña.
3. **(20 min) Medir.** Una persona del grupo lleva la placa sujeta a la cintura; otra controla Thonny; la tercera apunta qué se mide y cuándo. Para cada movimiento: ejecutar, moverse 30-40 segundos, parar, copiar las filas y pegarlas en su clase. Descartad las primeras y últimas filas, cuando aún no se movía.
4. **(10 min) Primer vistazo.** En el editor, comparad las filas de *quieto* y de *saltando*. ¿Qué columna cambia más? Escribid una predicción: «el modelo usará sobre todo la columna...».

## Sesión 2: entrenar y entender

1. **(10 min) Entrenar.** En **2. Generar modelo**, con *Árbol de decisión*. Tarda un segundo. Abrid la ficha.
2. **(15 min) Leer el árbol.** La ficha dibuja el árbol: cada caja es una pregunta del tipo «¿variacion ≤ 1,2?». Recorredlo con una fila de cada clase. Preguntas:
   - ¿Qué pregunta hace primero? ¿Coincide con vuestra predicción?
   - ¿Qué dice la **importancia de cada columna**? ¿Hay alguna con 0 %? ¿Por qué no ayuda?
3. **(10 min) Comparar algoritmos.** Entrenad también *Bosque aleatorio* y *Vecinos más cercanos*. Comparad los aciertos y la matriz de confusión. ¿Qué dos movimientos se confunden más? ¿Tiene sentido físicamente?
4. **(15 min) Probar.** En **3. Pruebas**, escribid filas inventadas: ¿qué hace falta para que el modelo diga *corriendo*? Probad también filas medidas de nuevo con la placa (con varias líneas se prueba cada una).

## Sesión 3: el detector en la placa

1. **(15 min) Descargar.** En **4. Descargas → MicroPython**, descargad el .zip y seguid las **Instrucciones**: copiar a la placa con Thonny el módulo del modelo y `main.py`. Copiad también `medir.py`.
2. **(10 min) Sensores en directo.** En `main.py`, cambiad la línea `leer_sensores = None` por:

   ```python
   from medir import leer_sensores
   ```

   Así `main.py` usa la misma función que midió los datos: las filas se calculan igual al aprender y al reconocer. Ejecutad `main.py`: cada segundo escribe el movimiento y su confianza.
3. **(15 min) Ponerlo a prueba.** Con la placa en la cintura (y la batería USB, si la hay), cada grupo prueba los cuatro movimientos y otros que no ha medido: subir escaleras, sentarse, bailar. ¿Qué dice? ¿Con qué confianza?
4. **(10 min) Puesta en común.**
   - Si colocáis la placa al revés o en el bolsillo, ¿sigue acertando? ¿Por qué?
   - ¿El modelo de un grupo funciona con la persona de otro grupo?
   - ¿Qué columna añadiríais para distinguir *subir escaleras* de *andando*?
   - Un reloj deportivo hace esto mismo. ¿Qué datos sobre ti está guardando?

## Para ir más allá

- Añadir una clase nueva (*escaleras*, *bici*) y medirla.
- Cambiar el resumen: medir 2 segundos en vez de 1 (`MEDIDAS = 100`), o añadir una columna (por ejemplo, el valor más bajo). Hay que volver a medir todo, porque las columnas cambian.
- Encender un LED o mover un servo según el movimiento reconocido.
- Con Arduino en lugar de MicroPython: el destino **ESP32-S3** con la entrada «Los sensores de la placa» genera `sensores.h`, con una función `leerSensores()` para completar con el mismo cálculo.

## Evaluación

| Criterio | Logrado | En proceso |
| --- | --- | --- |
| Datos | 4 clases con 30 filas o más, medidas siempre igual | Pocas filas o placa en posiciones distintas |
| Comprensión | Explica las preguntas del árbol y la importancia de las columnas | Lee el porcentaje de aciertos sin interpretarlo |
| Comparación | Compara algoritmos con la matriz de confusión | Prueba un solo algoritmo |
| Placa | El detector funciona en directo con la placa | Solo prueba en la web |
| Reflexión | Relaciona los errores con la física y con cómo se midió | No explica los errores |
