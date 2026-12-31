# Guía visual

Todas las pantallas de EntrenaModelosML, en el orden en que se usan y agrupadas por quién puede verlas. Cada captura lleva un comentario breve; el detalle está en el [manual del docente](manual-docente.md), en la [guía del alumnado](guia-alumnado.md) y en el [panel de administración](administracion.md).

## Quién ve cada parte

| Parte | Alumnado | Docente | Dirección | Administración |
| --- | :-: | :-: | :-: | :-: |
| [1. Pantallas sin entrar](#1-pantallas-sin-entrar) | ✓ | ✓ | ✓ | ✓ |
| [2. El proyecto: datos, modelo, pruebas y descargas](#2-el-proyecto) | ✓ (el suyo) | ✓ (los de sus grupos) | ✓ (los de su centro) | ✓ (todos) |
| [3. Docente: panel, grupos y proyectos](#3-docente) | | ✓ | ✓ | ✓ |
| [4. Dirección: Mi centro](#4-dirección) | | | ✓ | ✓ (desde *Centros*) |
| [5. Administración](#5-administración) | | | | ✓ |

El alumnado entra con el nombre y la contraseña de su proyecto, sin cuenta ni correo. Los demás entran con usuario y contraseña desde **Acceso para docentes**.

Los centros, las personas y los proyectos de las capturas son inventados. Los nombres de las clases («margarita», «andando»...) los escribe cada proyecto, así que no cambian con el idioma.

## 1. Pantallas sin entrar

### Portada

A la izquierda se entra en un proyecto que ya existe. A la derecha se crea uno nuevo con el código que da el docente; quien administra puede quitar ese formulario. El enlace a **Acceso para docentes** está debajo.

![Portada](img/guia/es/01-portada.webp)

### Crear un proyecto con el código del grupo

El código une el proyecto al grupo del docente. Hay que elegir qué se va a reconocer (textos, imágenes, sonidos o números), y eso ya no se puede cambiar. Conviene apuntar el nombre y la contraseña: sin ellos no se puede volver a entrar.

![Crear un proyecto nuevo](img/guia/es/05-crear-proyecto.webp)

### Pie de página: idioma, tema y colores

Está en todas las pantallas. Lo que se elige aquí se guarda solo en ese navegador y manda sobre el perfil del docente.

![Pie de página](img/guia/es/02-pie.webp)

Así queda el estilo **En color**, en el que cada paso tiene su color, con el tema claro y con el oscuro:

![Estilo en color con el tema claro](img/guia/es/06-estilo-color.webp)

![Estilo en color con el tema oscuro](img/guia/es/07-estilo-oscuro.webp)

### Acerca de y Términos de uso

![Acerca de EntrenaModelosML](img/guia/es/03-acerca.webp)

Los términos dicen qué se guarda, dónde y durante cuánto tiempo. Es una buena lectura para hacer en clase antes de empezar.

![Términos de uso y privacidad](img/guia/es/04-terminos.webp)

## 2. El proyecto

Lo que sigue lo ve el alumnado en su proyecto. El docente, la dirección y la administración ven lo mismo al abrirlo. Arriba están siempre los cuatro pasos y se puede ir y volver entre ellos.

### Instrucciones del docente

Salen solas la primera vez que se entra. Después se abren con el botón **Instrucciones**.

![Instrucciones del proyecto](img/guia/es/10-instrucciones.webp)

### Paso 1. Datos

#### Imágenes

Las clases están a la izquierda, con su número de ejemplos. A la derecha, los ejemplos de la clase elegida. Arriba, el espacio usado y los botones para importar un .zip, exportar el proyecto y abrir la papelera. La franja amarilla da consejos según los datos que haya.

![Clases y ejemplos de imágenes](img/guia/es/11-datos-imagen.webp)

Al marcar ejemplos se activan los botones para moverlos a otra clase o mandarlos a la papelera. También se pueden arrastrar hasta otra clase.

![Ejemplos marcados para mover o tirar](img/guia/es/12-seleccionar-mover.webp)

**Cámara** abre esta ventana. **Hacer foto** hace una; con **Ráfaga** se hacen cuatro por segundo mientras se mantiene pulsado.

![Capturar fotos con la cámara](img/guia/es/13-camara.webp)

#### Sonidos

Cada ejemplo dura un segundo y se escucha con su botón ▶. Una grabación larga se corta en trozos de un segundo o, si se marca la casilla, en uno por palabra.

![Clases y ejemplos de sonidos](img/guia/es/14-datos-sonido.webp)

![Grabar con el micrófono](img/guia/es/15-microfono.webp)

#### Textos

Se escribe o se pega una frase por línea, o se sube un archivo .txt o .csv. Las frases repetidas se descartan.

![Clases y ejemplos de textos](img/guia/es/16-datos-texto.webp)

#### Números (sensores)

Cada ejemplo es una fila de medidas. La primera fila fija cuántas columnas hay. Los nombres de las columnas se cambian con el lápiz.

![Clases y filas de números](img/guia/es/17-datos-numeros.webp)

![Nombres de las columnas](img/guia/es/18-columnas.webp)

### Capturar datos con placas

Los proyectos de números tienen cuatro botones más, uno por cada placa: **micro:bit V2**, **CyberPi**, **kit de Arduino** y **kit de micro:bit**. Todos son experimentales. El camino es siempre el mismo:

1. Se crean las clases en el proyecto.
2. Se eligen los sensores y se descarga el programa para la placa.
3. La placa mide una fila por segundo y le pone la clase que se elija.
4. Se guarda un archivo CSV y se sube con **Importar**. Cada fila va sola a su clase.

![Botones de las placas en un proyecto de números](img/guia/es/20-botones-placas.webp)

**micro:bit V2.** Con una sola placa, las filas se guardan en su memoria. Debajo de los sensores se ve qué columnas tendrá cada fila. Más en [micro:bit V2](microbit.md).

![Registrar con una micro:bit](img/guia/es/21-microbit-una-placa.webp)

Con dos placas, una mide y envía por radio y la otra, conectada al ordenador, guarda. Así se pueden usar también los botones A y B como datos. El grupo de radio debe ser distinto en cada pareja de la clase.

![Registrar con dos micro:bit por radio](img/guia/es/22-microbit-dos-placas.webp)

**CyberPi.** Sirve con cualquier combinación de sensores de la placa, módulos mBuild, cámara y mBot2. Si hay varios módulos iguales, se dice cuántos. Más en [CyberPi](cyberpi.md).

![Registrar con CyberPi](img/guia/es/23-cyberpi.webp)

**Kit de Arduino UNO R4 WiFi.** Junto a cada sensor se lee en qué puerto va. La descarga trae el programa, el lector y una página con las conexiones. Más en [kit de Arduino](kit-arduino.md).

![Registrar con el kit de Arduino](img/guia/es/24-kit-arduino.webp)

**Kit de micro:bit.** Mezcla los módulos del kit con los sensores de la propia placa y reparte los pines. Más en [kit de micro:bit](kit-microbit.md).

![Registrar con el kit de micro:bit](img/guia/es/26-kit-microbit.webp)

La página **conexiones.html** que viene en la descarga de los kits dice dónde se conecta cada módulo y qué pasos seguir:

![Conexiones del kit](img/guia/es/27-conexiones.webp)

Y **lector.html** recibe las filas por el cable USB, dibuja las medidas en directo y guarda el CSV. Se abre con Chrome o Edge. En esta captura, la placa es simulada.

![Lector de datos de la placa](img/guia/es/25-lector-placa.webp)

### Papelera

Lo que se tira deja de usarse para entrenar, pero no se borra: se puede restaurar a su clase. **Borrar definitivamente** y vaciar la papelera no tienen vuelta atrás. La papelera también ocupa espacio del proyecto.

![Papelera del proyecto](img/guia/es/19-papelera.webp)

### Paso 2. Generar modelo

A la izquierda, los datos que se van a usar. En el centro, los algoritmos para ese tipo de datos, con su nivel: *Para empezar* o *Avanzado*. Debajo del formulario se lee cuánto tardará y cuándo empezará. Al final de la página están los modelos ya entrenados.

![Generar modelo](img/guia/es/30-generar-modelo.webp)

**¿Cómo aprende?** se despliega en el algoritmo elegido y lo explica en dos frases:

![¿Cómo aprende?, desplegado](img/guia/es/31-como-aprende.webp)

**Saber más...** abre la explicación completa, con consejos sobre cuándo usarlo:

![Ventana «Saber más...»](img/guia/es/32-saber-mas.webp)

**Mostrar opciones avanzadas** añade los parámetros del algoritmo. Cada uno lleva su explicación. Con **Valores por defecto** se vuelve a lo recomendado.

![Opciones avanzadas de una red convolucional](img/guia/es/33-opciones-avanzadas.webp)

#### Mientras entrena

Se puede cerrar la página: el entrenamiento sigue en el servidor. Los dos botones son pausar y cancelar.

![Entrenando](img/guia/es/34-entrenando.webp)

![Entrenamiento en pausa](img/guia/es/35-en-pausa.webp)

#### Modelos del proyecto

Cada entrenamiento crea un modelo nuevo y no borra los anteriores. Los iconos de cada fila son: ver la ficha, probar, descargar, renombrar y borrar.

![Modelos del proyecto](img/guia/es/36-modelos.webp)

**Entrenamientos recientes** guarda también los que se cancelaron o fallaron.

![Entrenamientos recientes](img/guia/es/37-historial.webp)

### La ficha del modelo

Los aciertos están medidos con ejemplos que el modelo no vio al aprender. En la matriz de confusión, cada fila es la clase real y cada columna, lo que respondió: fuera de la diagonal están los errores. Al final hay un cuadro para escribir notas.

![Ficha de un modelo de imágenes](img/guia/es/40-ficha-modelo.webp)

#### Cómo decide el modelo

Los dibujos cambian según el algoritmo. En los modelos de números salen solos; en los demás hay que pulsar **Dibujar el modelo**. Todos se descargan en SVG para usarlos en un trabajo.

**Árbol.** Cada caja es una pregunta sobre una medida. Al elegir una fila se marca su camino y se explica cada paso.

![Árbol de decisión con el camino de una fila](img/guia/es/41-ficha-arbol.webp)

**Importancia de cada columna.** Cuánto ha usado el modelo cada medida. Una columna con un 0 % no le ha servido.

![Importancia de cada columna](img/guia/es/49-importancia-columnas.webp)

**Bosque.** Muchos árboles pequeños que votan. Al pulsar uno se ve en grande.

![Bosque aleatorio](img/guia/es/42-ficha-bosque.webp)

**Red neuronal.** Las líneas gruesas pesan más y las discontinuas restan. Con **Más detalle** se ve la cuenta completa de una neurona, pensada para Bachillerato.

![Red neuronal con la cuenta de una neurona](img/guia/es/43-red-neuronal.webp)

**Mapa de zonas.** El color dice qué respondería el modelo en cada punto. Cerca de una frontera, un cambio pequeño cambia la respuesta. Se eligen las dos medidas que se quieren cruzar.

![Mapa de zonas de un árbol](img/guia/es/44-mapa-zonas.webp)

En el modelo de vecinos, el mapa enseña además las filas más parecidas a la que se prueba:

![Mapa de zonas de los vecinos más cercanos](img/guia/es/45-vecinos.webp)

**Palabras.** Las que más empujan hacia cada clase. Si sale alguna que no debería importar, faltan ejemplos variados.

![Palabras más importantes de cada clase](img/guia/es/46-palabras.webp)

**Sonido medio.** La media de las grabaciones de cada clase. Cuanto más distintos sean los dibujos, más fácil lo tiene el modelo.

![Sonido medio de cada clase](img/guia/es/47-sonido-medio.webp)

**Cómo está hecho.** Está en todos los modelos: qué entra, en qué números se convierte, cómo decide y qué responde. Si hay una red, enseña sus capas.

![Cómo está hecho un modelo de imágenes](img/guia/es/48-como-esta-hecho.webp)

### Paso 3. Pruebas

Se prueba con ejemplos nuevos, que no se guardan en el proyecto.

![Pruebas con frases](img/guia/es/50-pruebas-texto.webp)

![Pruebas con una foto](img/guia/es/51-pruebas-imagen.webp)

Con la cámara se puede probar foto a foto o **en vivo**:

![Pruebas con la cámara en vivo](img/guia/es/52-camara-en-vivo.webp)

![Pruebas con sonidos](img/guia/es/53-pruebas-sonido.webp)

En los proyectos de números, un CSV con la columna «clase» da los aciertos de cada clase y, debajo, las filas que falla:

![Pruebas con un archivo CSV](img/guia/es/57-pruebas-csv.webp)

#### Comparar dos modelos

Los dos reciben lo mismo. En este ejemplo no están de acuerdo: uno ve un girasol y el otro, una margarita. Es un buen momento para preguntar por qué.

![Comparar dos modelos](img/guia/es/54-comparar-modelos.webp)

#### ¿Por qué?

El botón **¿Por qué?** de cada resultado enseña qué ha pesado en la respuesta: las palabras de una frase, las partes de una foto, los momentos de un sonido o el camino de una fila.

![¿Por qué?, con una frase](img/guia/es/55-porque-texto.webp)

![¿Por qué?, con una foto](img/guia/es/56-porque-imagen.webp)

### Paso 4. Descargas

Se elige el modelo y aparece una tarjeta por cada sitio al que se puede llevar. Solo salen los que admiten ese algoritmo.

![Descargas de un modelo de textos](img/guia/es/60-descargas.webp)

**Instrucciones** explica cómo usar cada descarga:

![Instrucciones para TurboWarp](img/guia/es/61-descargas-instrucciones.webp)

Las descargas para las placas del aula salen cuando el modelo se entrena con el algoritmo de esa placa:

![Descargas de un modelo para el kit de Arduino](img/guia/es/62-descargas-placas.webp)

Con el modelo en la placa, su página dice qué clase reconoce en cada momento. En esta captura, la placa es simulada.

![Página que enseña lo que reconoce la placa](img/guia/es/65-placa-reconoce.webp)

![Descarga para micro:bit V2](img/guia/es/64-descarga-microbit.webp)

La **página web** es un solo archivo que se abre con doble clic y funciona sin internet:

![Página web descargada](img/guia/es/63-pagina-html.webp)

## 3. Docente

### Entrar

Las cuentas las crea la administración o la dirección. Si hay una versión nueva de la plataforma, se avisa en esta página.

![Acceso para docentes](img/guia/es/70-acceso-docentes.webp)

### Panel de seguimiento

Es el panel principal. Arriba, la cola de entrenamientos, con botones para pausar y cancelar. Debajo, cuántos proyectos hay abiertos, la actividad reciente, los que llevan dos semanas sin usarse y los que más ocupan. Se actualiza solo.

![Panel de seguimiento del docente](img/guia/es/78-panel-docente.webp)

### Mis grupos

Al elegir un grupo se ven sus proyectos. Junto al **código** hay dos botones: cambiarlo por otro y cerrar el grupo a proyectos nuevos. El proyecto tachado está archivado.

![Mis grupos](img/guia/es/71-mis-grupos.webp)

![Nuevo proyecto con instrucciones](img/guia/es/72-nuevo-proyecto.webp)

Un .zip con una carpeta por clase, o uno exportado de otro proyecto, se convierte en un proyecto nuevo:

![Importar un proyecto desde un .zip](img/guia/es/73-importar-proyecto.webp)

Los iconos de cada fila abren ventanas como estas:

![Ver y editar las instrucciones](img/guia/es/74-editar-instrucciones.webp)

![Mover un proyecto a otro grupo](img/guia/es/75-mover-proyecto.webp)

![Cambiar la cuota de un proyecto](img/guia/es/76-cuota-proyecto.webp)

### Mi perfil

El idioma y el estilo que se eligen aquí se usan también en los proyectos de sus grupos.

![Mi perfil](img/guia/es/77-perfil.webp)

### Un proyecto abierto por el docente

Es igual que el del alumnado, con el enlace **Mis grupos** para volver.

![Un proyecto visto por el docente](img/guia/es/79-proyecto-docente.webp)

## 4. Dirección

La cuenta de dirección gestiona un centro. Tiene todo lo del docente, pero con los grupos y proyectos de todo su centro, y además **Mi centro**.

### Panel del centro

![Panel de seguimiento de la dirección](img/guia/es/80-direccion-panel.webp)

### Mi centro: cuentas y proyectos

Aquí se da de alta a los docentes, se les cambia la contraseña y se desactivan cuentas.

![Cuentas y proyectos del centro](img/guia/es/81-centro-cuentas.webp)

### Mi centro: módulos y exportadores

Lo que se deshabilita desaparece de los proyectos del centro. Instalar o quitar módulos es cosa de la administración.

![Módulos y exportadores del centro](img/guia/es/82-centro-modulos.webp)

### Mi centro: caducidad y cuotas

![Caducidad y cuotas del centro](img/guia/es/83-centro-caducidad.webp)

### Mi centro: copias

![Copias del centro](img/guia/es/84-centro-copias.webp)

### Mi centro: auditoría

Quién hizo qué y cuándo, solo de su centro.

![Auditoría del centro](img/guia/es/85-centro-auditoria.webp)

## 5. Administración

### Primer arranque

Solo se ve una vez, al abrir la plataforma recién instalada.

![Crear la cuenta de administración](img/guia/es/90-instalacion.webp)

### Panel de toda la instalación

Añade los accesos fallidos y el disco del servidor. Con más de un centro, el selector de arriba enseña todos o uno.

![Panel de seguimiento de la administración](img/guia/es/91-admin-panel.webp)

### Cuentas y proyectos

![Cuentas y proyectos de toda la instalación](img/guia/es/92-admin-cuentas.webp)

### Centros

Desde aquí se entra en la vista de cada centro, la misma que ve su dirección. Con un solo centro, la plataforma no enseña ningún selector.

![Centros](img/guia/es/93-admin-centros.webp)

![Cuotas de un centro](img/guia/es/94-admin-cuotas.webp)

### Módulos

Los algoritmos y los exportadores se instalan subiendo un .zip. Un algoritmo se prueba antes de habilitarse.

![Instalar módulos y lista de algoritmos](img/guia/es/95-admin-modulos.webp)

Si a uno le faltan paquetes de Python, lo dice en naranja y ofrece un botón para instalarlos:

![Exportadores](img/guia/es/96-admin-exportadores.webp)

### Servidor

Uso del procesador, la memoria y el disco, trabajadores en marcha y perfil de recursos. El número de trabajadores se aplica al reiniciar el servicio.

![Estado del servidor y perfil de recursos](img/guia/es/97-admin-servidor.webp)

### Caducidad

Viene desactivada. **Ver a qué proyectos afecta** enseña la lista antes de guardar.

![Caducidad de los proyectos](img/guia/es/98-admin-caducidad.webp)

### Copias de seguridad

Se restauran desde la consola del servidor, con la orden que aparece al final.

![Copias de seguridad](img/guia/es/99-admin-copias.webp)

### Base de datos

![Migrar a MySQL o MariaDB](img/guia/es/100-admin-bd.webp)

### Auditoría

Con filtros por perfil, usuario, centro, grupo, módulo, actividad y fechas.

![Auditoría de toda la instalación](img/guia/es/101-admin-auditoria.webp)

---

Capturas hechas con la versión 2.1.2 y datos de ejemplo. Las fotos de flores son de «flower_photos» (TensorFlow), con licencia [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); las de las pruebas son de [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) y [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). Los autores de las demás están en el archivo `CREDITOS.txt` del conjunto de ejemplo. Los sonidos son de «Speech Commands» (Google, CC BY 4.0).
