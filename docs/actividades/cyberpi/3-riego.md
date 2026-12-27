# CyberPi 3. ¿Riego la planta?

**Nivel:** 2º-4º de ESO · **Duración:** 2 o 3 sesiones de 50 minutos · **Grupos:** de 2 o 3 · **Sensores:** humedad del suelo y luz

La placa mira la tierra y la luz y aconseja si regar. Si la tierra está seca pero da mucho sol, es mejor esperar a que baje, porque se evapora parte del agua.

Lee antes los [pasos comunes](README.md#pasos-comunes).

## Clases y grabación

Prepara dos macetas, una con tierra seca y otra recién regada, y una lámpara que haga de sol. Clava solo las patas del sensor en la tierra: la parte electrónica no se puede mojar.

| Clase | Cómo grabarla |
| --- | --- |
| **Regar** | Tierra seca y poca luz. Una tanda en cada zona de la maceta |
| **Esperar** | Tierra seca y la lámpara cerca del sensor de luz, a distintas distancias |
| **No regar** | Tierra húmeda, unas tandas con la lámpara y otras sin ella |

Saca el sensor y vuelve a clavarlo entre una tanda y otra. Para tener valores intermedios, echa un poco de agua en la maceta seca y graba otra tanda: el grupo decide si todavía hay que regar.

## Programa con bloques

```text
cuando se inicie CyberPi
usar el modelo [texto de modelo.txt]
seguridad mínima [70] %
por siempre
    medir y decidir (1 segundo)
    mostrar la respuesta en la pantalla
    si <¿la clase es [Regar] ?> entonces
        encender las luces en azul
    si no
        apagar las luces
```

## Programa en Python

Cambia también `SEGURIDAD = 60` por `SEGURIDAD = 70`.

```python
def al_empezar(clase):
    if clase == "Regar":
        cyberpi.led.on(0, 0, 150)
    elif clase == "Esperar":
        cyberpi.led.on(120, 90, 0)
    elif clase == "No regar":
        cyberpi.led.on(0, 120, 0)
    else:
        cyberpi.led.on(0, 0, 0)


def en_cada_medida(clase, seguridad, valores):
    cyberpi.console.println("Suelo: %d" % valores["suelo"])
```

## Comprobación

Prueba con una maceta que no hayas usado al grabar. Antes de mirar la placa, cada persona del grupo dice si la regaría. ¿Coincidís entre vosotros? ¿Y con la placa?

## Para pensar

- Dibuja el árbol del modelo. ¿Pregunta primero por la tierra o por la luz? ¿Por qué?
- El modelo ha aprendido vuestro criterio. ¿Qué pasaría si lo hubiera grabado alguien que no sabe de plantas?
- Un cactus y un helecho no necesitan lo mismo. ¿Sirve el mismo modelo?

## Para ir más allá

- Añade el sensor de temperatura y del aire (Humiture) y graba en días distintos.
- Deja la placa con una batería y apunta durante una semana lo que aconseja.
