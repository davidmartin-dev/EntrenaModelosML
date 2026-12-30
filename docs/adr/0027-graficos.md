# ADR 0027: gráficos de los modelos en SVG

- Estado: aceptada (2026-12-30), validada por David. Queda por ver con alumnado. David pidió gráficos didácticos para ESO y Bachillerato, en SVG bajo demanda y con los dibujos guardados mientras no cambie el modelo. El diseño es decisión propia.

## Dónde se dibuja

- En el servidor, en Python, con texto SVG hecho a mano (`entrenamodelosml/graficos/`). No añade bibliotecas. Tarda de 1 a 35 ms y ocupa de 10 a 30 KB por dibujo de números.
- Parte del modelo portable y del motor de referencia, no del código de cada módulo: sirve también para los módulos experimentales, sin cambiarlos.
- El SVG lleva los colores del tema claro como atributos, para que se vea igual en Word, en Inkscape o impreso. La web cambia al tema oscuro con las clases `g-*`.
- El recorrido de un ejemplo lo señala el navegador encima del mismo dibujo, con los atributos `data-*`. La excepción es el mapa, que se dibuja con la fila dentro.

## Qué se dibuja

| Modelo | Dibujo |
| --- | --- |
| Árbol | Las preguntas, con las filas que llegan a cada una y su límite |
| Bosque | Los 12 primeros árboles en pequeño y lo que dice cada uno |
| Red | Neuronas y conexiones: grosor, el peso; línea discontinua, los negativos |
| Cualquiera de números | Mapa de zonas de dos medidas; en «vecinos», unido a las filas más parecidas |
| Texto (Bayes y regresión) | Las palabras que más empujan hacia cada clase |
| Sonido | El espectrograma medio de las grabaciones de cada clase |
| Todos | Cómo está hecho: entrada, preparación, red por capas, clasificador y respuesta |
| Texto, sonido e imagen, en Pruebas | Qué parte decide: se quita una palabra, se silencia un momento o se tapa una casilla, y se mide cuánto baja la seguridad |

- «Cómo está hecho» se añadió después de la 2.1.0, a petición de David: la ficha de cualquier modelo debe poder dibujarse. Sale de la descripción del modelo portable, sin abrir los pesos. Sin modelo portable se dibuja el teórico (`esquema.TEORIA`), que se guarda aparte. Las capas seguidas con el mismo tamaño se juntan.
- Lo que no cabe se deja fuera por su peso y el dibujo lo dice («10 de 23»).
- Cada clase tiene color y forma. La paleta está comprobada para daltonismo en los dos temas. Desde la novena clase comparten el gris y se distinguen por el nombre.

## El mapa cuando hay más de dos medidas

- Con las demás medidas fijas en su valor central, muchas filas salían en la zona de otra clase aunque el modelo las acertase: ese punto central no se parece a ninguna fila. Cada punto del mapa toma las demás medidas de las filas cercanas, según su distancia. El dibujo avisa de que no se ven.
- Sigue siendo una aproximación: entre filas muy distintas que caen juntas, la frontera es orientativa.

## Los puntos

- El modelo no guarda con qué filas aprendió. Se pintan las del proyecto que ya estaban al entrenar. Si después se borran o se cambian de clase, dejan de salir como estaban. «Vecinos» sí las guarda, y se usan esas.

## Los dibujos guardados

- En `modelos/<id>/graficos/`, 40 como mucho. El nombre es la huella de las opciones, el idioma, la versión del dibujante (`graficos.VERSION`) y las filas o grabaciones usadas.
- Se borran con el modelo, no van en las copias de seguridad y no cuentan como cambio del modelo (si contaran, el predictor lo volvería a cargar).
- El navegador guarda también el dibujo y pregunta si sigue valiendo (`ETag`).
- **No se guarda nada de lo que envía quien prueba**: ni la fila, ni la foto, ni el sonido, ni su dibujo. La foto no va en la respuesta: la pone el navegador debajo.

## Lo que cuesta

- «¿Por qué?» pregunta al modelo una vez por palabra, 11 veces con un sonido y 50 con una foto, en el proceso de Pruebas, que atiende de uno en uno. El plan preveía la cola de trabajos, pero responde en menos de un segundo con una red pequeña y no compensa. Con MobileNet y una clase entera a la vez falta medirlo.
