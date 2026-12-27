# Guía rápida para el alumnado

Vas a enseñar a un ordenador a reconocer cosas: frases, fotos o sonidos. No se programa: se le dan **ejemplos** y aprende de ellos. A eso que aprende lo llamamos **modelo**.

## Entrar

1. Abre en el navegador la dirección que te dé tu docente.
2. En **Entrar en mi proyecto**, escribe el nombre del proyecto y su contraseña. No importan las mayúsculas ni las tildes del nombre.
3. Si tu docente te ha dado un **código de grupo**, puedes crear tu propio proyecto en **Crear un proyecto nuevo**. Apunta bien el nombre y la contraseña: sin ellos no podrás volver a entrar.

![Entrar en el proyecto](img/manual/10-entrar-proyecto.png)

Al entrar verás las instrucciones de tu docente. Puedes volver a leerlas con el botón **Instrucciones**.

## Los cuatro pasos

Arriba tienes siempre los cuatro pasos. Puedes ir y volver entre ellos cuando quieras.

### 1. Datos: reúne ejemplos

![Clases y ejemplos](img/manual/12-clases-imagen.png)

- Crea una **clase** por cada cosa que quieras reconocer: «piedra», «papel», «tijera». Hacen falta al menos dos.
- Añade **ejemplos** a cada clase:
  - en las imágenes, fotos con la **Cámara** o archivos;
  - en los sonidos, grabaciones con el **Micrófono** (cada segundo es un ejemplo; con **Grabar palabras**, cada palabra);
  - en los textos, frases, una por línea;
  - en los números, filas de medidas (por ejemplo, de un sensor), una por línea, o un archivo `.csv`. Todas las filas deben tener los mismos números, en el mismo orden.
- Lo que no sirva, márcalo y mándalo a la **Papelera**. Desde allí se puede recuperar.

> **El truco:** busca variedad. Fotos con fondos, luces y posiciones distintas; voces distintas; frases cortas y largas. Si quieres que reconozca cuándo no hay nada, crea una clase «nada» o «fondo».

### 2. Generar modelo: entrena

![Generar modelo](img/manual/13-generar-modelo.png)

1. Elige un algoritmo. Empieza por uno de **Para empezar**. En **¿Cómo aprende?** te explica qué hace.
2. Pulsa **Entrenar**. Verás cuánto falta; si hay otros proyectos entrenando, esperarás tu turno.
3. Al terminar aparece tu modelo en **Modelos del proyecto**. Abre su **ficha** (el icono de las barras) para ver qué tal acierta y qué clases confunde.

### 3. Pruebas: ¿lo ha aprendido?

![Pruebas](img/manual/17-pruebas-imagen.png)

Prueba con ejemplos **nuevos**, que el modelo no haya visto: una foto distinta, otra voz, una frase inventada, una fila medida de nuevo. Mira la clase que elige y lo seguro que está (el porcentaje).

- Si se equivoca, vuelve a **1. Datos**, añade ejemplos parecidos a los que falla y entrena otra vez.
- Pulsa **¿Por qué?** para ver qué palabra, momento, parte de la foto o medida ha decidido. Comprueba si se fija en lo que debe.
- Con **Comparar con otro modelo** puedes ver si el modelo nuevo es mejor que el anterior.

Lo que pruebas aquí no se guarda en el proyecto.

### 4. Descargas: llévatelo

Elige el modelo y descárgalo para lo que vayas a usar: **TurboWarp**, **App Inventor**, una **placa** (ESP32 o Arduino), **MicroPython**, **Python** o una **página web**. El botón **Instrucciones** te dice cómo usarlo. Funciona sin internet.

![Descargas](img/manual/19-descargas.png)

## Si algo no va

| Qué pasa | Qué hacer |
| --- | --- |
| «Nombre o contraseña incorrectos» | Revisa el nombre del proyecto. Si no la recuerdas, pide a tu docente que cambie la contraseña |
| La cámara o el micrófono no se encienden | Pulsa el candado de la barra de direcciones y permite la cámara o el micrófono |
| No me deja entrenar | Hacen falta dos clases con 2 ejemplos o más cada una |
| Tarda mucho | Hay otros entrenamientos delante. Mientras, puedes seguir añadiendo ejemplos |
| Acierta poco | Más variedad en los ejemplos, clases más distintas entre sí, o prueba otro algoritmo |
