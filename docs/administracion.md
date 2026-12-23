# Panel de administración

Lo ven solo las cuentas con rol de administrador, en *Administración*. Está en pestañas.

## Cuentas y proyectos

Docentes y administradores con sus recursos (textos, imágenes, audios, espacio), alta de cuentas,
restablecer contraseñas, activar y desactivar, y la lista de todos los proyectos del centro.

## Módulos

- **Instalar un módulo o un exportador**: sube un .zip con la carpeta del módulo (o sus archivos en
  la raíz). Si tiene `modulo.py` es un algoritmo; si tiene `exportador.py`, un exportador.
  Se comprueba antes de copiarlo: nada fuera de su carpeta, 50 MB y 2000 archivos como mucho,
  manifiesto válido e `id` distinto de los integrados. Para sustituir una versión instalada marca
  *Sustituir si ya está instalado*.
- Un **algoritmo** queda deshabilitado y se encola su prueba con datos sintéticos de cada tipo
  (entrena, predice y, si tiene destinos, comprueba el modelo portable). Si la pasa, se habilita
  solo (salvo `habilitar_al_instalar = false`); si falla, queda deshabilitado con el motivo.
- Si le faltan paquetes de Python, la fila ofrece instalarlos con `pip` en el entorno del servidor
  (el mismo de los trabajadores) y después lo prueba. Solo se aceptan nombres de paquete con
  versión (`scikit-learn>=1.3`); de opciones de pip, solo el índice de PyTorch sin CUDA
  (`pip_indice`) e `--ignore-requires-python` (`pip_ignorar_version_python`). Se puede desactivar con
  `[modulos] instalar_dependencias = false`. El manifiesto puede indicar `paquetes_pip` cuando el
  nombre para pip no coincide con el de importación (`dependencias = ["sklearn"]`,
  `paquetes_pip = ["scikit-learn"]`).
- **Deshabilitar** un algoritmo lo quita de la lista del alumnado. **Eliminar** (solo los
  instalados) borra su carpeta; los modelos ya entrenados se conservan, pero no se pueden probar
  ni descargar hasta reinstalarlo.
- **Exportadores**: se pueden deshabilitar (el destino lo atiende otro exportador o desaparece de
  *Descargas*) y eliminar los instalados. Si a uno le faltan paquetes de Python, sus destinos no
  aparecen hasta instalarlos con el botón de su fila (el diálogo dice cuánto disco ocuparán).
- **Módulos experimentales** (2.0): «Entiende frases» y ESP-DL no vienen con la plataforma. Descarga
  su .zip de las *releases* del repositorio (o créalo con `python modulos-experimentales/empaquetar.py`)
  y súbelo aquí. Llevan la etiqueta «Experimental» en el panel, al elegir algoritmo y en las
  descargas. ESP-DL necesita PyTorch (versión sin CUDA, unos 1,2 GB); «Entiende frases» descarga su
  modelo de frases (433 MB) la primera vez que se usa. Ver `modulos-experimentales/README.md`.
- El módulo de ejemplo `ejemplos/modulos/texto_centroide` se empaqueta con
  `python ejemplos/modulos/empaquetar.py` y sirve para probar todo esto.

Un módulo es código que ejecuta el servidor: instala solo módulos de confianza.

## Servidor

Procesador, memoria, disco de datos, cola y trabajadores vivos (cada trabajador da una señal cada
10 s; si pasa un minuto sin señal deja de contarse). Se actualiza cada 5 segundos.

**Perfil de recursos**: pequeño, medio o grande, con el recomendado según núcleos y memoria.

| Perfil | Épocas máximas | Cuota por proyecto | Entradas por prueba |
|---|---|---|---|
| Pequeño (menos de 8 GB o de 4 hilos) | 100 | 200 MB | 10 |
| Medio | 200 | 500 MB | 20 |
| Grande (32 GB y 12 hilos o más) | sin límite | 1000 MB | 30 |

Los trabajadores recomendados son la mitad de los hilos, con 4 GB por trabajador y 8 como mucho.
Todos los valores se pueden cambiar a mano (perfil *Personalizado*). Las épocas máximas limitan el
parámetro de épocas de cada algoritmo (`coste.parametro_epocas` del manifiesto). El número de
trabajadores se aplica al reiniciar el servicio; lo demás, al momento.

Los ajustes del panel se guardan en la base de datos (tabla `ajustes`) y **mandan sobre
config.toml**. En config.toml quedan los valores iniciales.

## Caducidad

Por protección de datos (RGPD): archivar los proyectos tras N días sin que nadie entre y borrarlos
definitivamente tras M días archivados. 0 desactiva cada paso; viene desactivada. *Ver a qué
proyectos afecta* enseña la lista antes de guardar. Se revisa cada hora mientras el servidor está
en marcha; *Aplicar ahora* lo hace en el momento. Los proyectos con un entrenamiento en marcha o en
cola no se tocan. Desde la consola: `entrenamodelosml caducidad --revisar` y `entrenamodelosml caducidad`.

## Copias de seguridad

Una copia es un .zip en `<datos>/copias/` con la base de datos (una copia lógica, tabla a tabla, que
vale para SQLite y MySQL) y los archivos de los proyectos y de los módulos y exportadores
instalados. No incluye cachés, redes preentrenadas, registros ni temporales.

- Desde el panel: crear (con barra de progreso), descargar y borrar. Copia diaria opcional a la hora
  elegida, conservando las N últimas.
- Desde la consola: `entrenamodelosml copia crear`, `copia listar`.
- **Restaurar** solo desde la consola, con el servicio parado:
  `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Debe ser una instalación vacía
  (o `--forzar`, que borra lo que haya). Una copia de una versión anterior se restaura en una
  instalación nueva: el esquema se actualiza antes de cargar las filas.

## Base de datos

Con SQLite, el panel permite migrar a MySQL o MariaDB:

1. Crea una base de datos vacía y un usuario:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. En *Base de datos*, escribe los datos y pulsa *Probar la conexión* y luego *Migrar*. Se crea el
   esquema, se copian todas las tablas y se comprueba que no falta ninguna fila. SQLite no se toca.
3. Pon la línea que muestra el panel en `[base_datos]` de config.toml y reinicia el servicio.

Hazlo cuando no haya clase: lo que cambie durante la copia no pasa a MySQL. Desde la consola:
`entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"`.
