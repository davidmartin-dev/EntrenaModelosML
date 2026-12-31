# Panel de administración

Lo ven solo las cuentas con rol de administrador, en *Administración*. Está en pestañas. La dirección de cada centro tiene su propia vista, *Mi centro* (ver más abajo). Todas las pantallas están también en la [guía visual](guia-visual.md#5-administración).

Todas las tablas se ordenan pulsando el título de una columna; otra pulsación invierte el orden. El orden, la búsqueda y la página se recuerdan hasta cerrar la sesión.

## Cuentas y proyectos

Docentes, directores y administradores con sus recursos (textos, imágenes, audios, espacio), alta de cuentas, restablecer contraseñas, activar y desactivar, y la lista de todos los proyectos. Con más de un centro aparecen la columna *Centro* y, al crear una cuenta, el selector de centro. El botón *Cambiar el rol o el centro* nombra directores o mueve una cuenta a otro centro (solo si no tiene grupos).

![Cuentas y proyectos](img/guia/es/92-admin-cuentas.webp)

## Centros

Una instalación puede dar servicio a varios centros educativos (ADR 0015). Cada centro tiene sus cuentas, grupos y proyectos y no ve nada de los demás. Al instalar hay un solo centro, el «Centro por defecto» (cámbiale el nombre), y todo funciona como en la 1.0: mientras haya un solo centro no aparece ningún selector.

![Centros](img/guia/es/93-admin-centros.webp)

- **Crear, renombrar, activar o desactivar y borrar** centros. Desactivar un centro impide entrar a sus docentes, a su dirección y a su alumnado, sin borrar nada. Solo se borra un centro vacío.
- **Cuotas** (icono del disco): espacio total del centro (0 = sin límite) y cuota por defecto de sus proyectos (vacía = la del servidor). Al llenarse el espacio del centro, los ejemplos nuevos se rechazan con el aviso «Se ha llenado el espacio del centro».
- **Gestionar** (icono del edificio) abre la vista del centro, la misma que ve su dirección.
- En el **Panel**, el selector *Centro* enseña toda la instalación o un centro.

### Qué es de cada centro y qué de toda la instalación

| De toda la instalación (administración) | De cada centro |
| --- | --- |
| Instalar y quitar módulos y exportadores, y sus dependencias | Habilitarlos o deshabilitarlos en el centro (dirección) |
| Trabajadores, perfil de recursos, épocas máximas | Cuotas del centro (las fija la administración) |
| Caducidad por defecto | Caducidad propia del centro (dirección) |
| Copias diarias de todo, restaurar, migrar la base de datos | Copias del centro, para descargarlas (dirección) |

## Mi centro (dirección)

Las cuentas con rol *Director/a* ven *Mi centro* en el menú, con cinco pestañas:

- **Cuentas y proyectos**: los docentes del centro (crear, restablecer la contraseña, activar y desactivar) y todos los proyectos del centro. La dirección no nombra administradores ni otros directores.
- **Módulos y exportadores**: los que la administración tiene habilitados en el servidor. Los que se deshabilitan aquí desaparecen del paso *Generar modelo* o del paso *Descargas* en los proyectos del centro. Lo que la administración no tiene habilitado no se puede habilitar aquí.
- **Caducidad y cuotas**: días propios para archivar y borrar los proyectos sin uso (si no, valen los del servidor), con la lista de proyectos afectados; y el espacio usado frente a la cuota.
- **Copias del centro**: una copia solo con las cuentas, grupos, proyectos, ejemplos y modelos del centro. Se conservan las 5 últimas. Se restaura con el mismo comando que las demás copias, en una instalación vacía (por ejemplo, para llevar el centro a su propio servidor); después se crea un administrador con `entrenamodelosml crear-admin`. No lleva contraseñas de administradores.
- **Auditoría**: la actividad de su centro, con los mismos filtros que la administración (ver [Auditoría](#auditoría)).

El **Panel** de la dirección resume su centro: cuentas, grupos, proyectos, espacio usado y la cola de entrenamientos de sus proyectos. La dirección también ve y gestiona los grupos y proyectos de todos los docentes de su centro.

![Módulos y exportadores del centro](img/guia/es/82-centro-modulos.webp)

## Módulos

![Instalar módulos y lista de algoritmos](img/guia/es/95-admin-modulos.webp)

- **Instalar un módulo o un exportador**: sube un .zip con la carpeta del módulo (o sus archivos en la raíz). Si tiene `modulo.py` es un algoritmo; si tiene `exportador.py`, un exportador. Se comprueba antes de copiarlo: nada fuera de su carpeta, 50 MB y 2000 archivos como mucho, manifiesto válido e `id` distinto de los integrados. Para sustituir una versión instalada marca *Sustituir si ya está instalado*.
- Un **algoritmo** queda deshabilitado y se encola su prueba con datos sintéticos de cada tipo (entrena, predice y, si tiene destinos, comprueba el modelo portable). Si la pasa, se habilita solo (salvo `habilitar_al_instalar = false`); si falla, queda deshabilitado con el motivo.
- Si le faltan paquetes de Python, la fila ofrece instalarlos con `pip` en el entorno del servidor (el mismo de los trabajadores) y después lo prueba. Solo se aceptan nombres de paquete con versión (`scikit-learn>=1.3`); de opciones de pip, solo el índice de PyTorch sin CUDA (`pip_indice`) e `--ignore-requires-python` (`pip_ignorar_version_python`). Se puede desactivar con `[modulos] instalar_dependencias = false`. El manifiesto puede indicar `paquetes_pip` cuando el nombre para pip no coincide con el de importación (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Deshabilitar** un algoritmo lo quita de la lista del alumnado. **Eliminar** (solo los instalados) borra su carpeta; los modelos ya entrenados se conservan, pero no se pueden probar ni descargar hasta reinstalarlo.
- **Exportadores**: se pueden deshabilitar (el destino lo atiende otro exportador o desaparece de *Descargas*) y eliminar los instalados. Si a uno le faltan paquetes de Python, sus destinos no aparecen hasta instalarlos con el botón de su fila (el diálogo dice cuánto disco ocuparán).
- **Módulos experimentales** (2.0): «Entiende frases», «Detector de sonidos para placas», ESP-NN y ESP-DL no vienen con la plataforma. Descarga su .zip de las *releases* del repositorio (o créalo con `python modulos-experimentales/empaquetar.py`) y súbelo aquí. Llevan la etiqueta «Experimental» en el panel, al elegir algoritmo y en las descargas. ESP-DL necesita PyTorch (versión sin CUDA, unos 1,2 GB); «Entiende frases» descarga su modelo de frases (433 MB) la primera vez que se usa. Ver `modulos-experimentales/README.md`.
- El módulo de ejemplo `ejemplos/modulos/texto_centroide` se empaqueta con `python ejemplos/modulos/empaquetar.py` y sirve para probar todo esto.

Un módulo es código que ejecuta el servidor: instala solo módulos de confianza.

## Servidor

![Estado del servidor y perfil de recursos](img/guia/es/97-admin-servidor.webp)

Procesador, memoria, disco de datos, cola y trabajadores vivos (cada trabajador da una señal cada 10 s; si pasa un minuto sin señal deja de contarse). Se actualiza cada 5 segundos.

**Perfil de recursos**: pequeño, medio o grande, con el recomendado según núcleos y memoria.

| Perfil | Épocas máximas | Cuota por proyecto | Entradas por prueba |
|---|---|---|---|
| Pequeño (menos de 8 GB o de 4 hilos) | 100 | 200 MB | 10 |
| Medio | 200 | 500 MB | 20 |
| Grande (32 GB y 12 hilos o más) | sin límite | 1000 MB | 30 |

Los trabajadores recomendados son la mitad de los hilos, con 4 GB por trabajador y 8 como mucho. Todos los valores se pueden cambiar a mano (perfil *Personalizado*). Las épocas máximas limitan el parámetro de épocas de cada algoritmo (`coste.parametro_epocas` del manifiesto). El número de trabajadores se aplica al reiniciar el servicio; lo demás, al momento.

**Límites por entrenamiento**: en la sección `[cola]` de `config.toml`, `max_minutos` y `max_memoria_mb` ponen un tope de tiempo y de memoria a cada entrenamiento (0, el valor inicial, es sin límite). El que se pasa se detiene y queda como fallido, con el motivo a la vista. Las pausas no cuentan. Una red necesita alrededor de 1000 MB, así que no pongas menos de 2000. Se aplican al reiniciar el servicio de los trabajadores.

Los ajustes del panel se guardan en la base de datos (tabla `ajustes`) y **mandan sobre config.toml**. En config.toml quedan los valores iniciales.

**Versión nueva:** una vez al día el servidor pregunta a GitHub cuál es la última versión publicada. Si es posterior a la instalada, la página de acceso de docentes lo dice, con un enlace para ver los cambios. Las versiones de prueba no cuentan y no se envía ningún dato. Sin salida a internet no hay aviso. Para quitarlo, pon `avisar_versiones = false` en `[general]` de config.toml y reinicia el servicio.

## Caducidad

![Caducidad de los proyectos](img/guia/es/98-admin-caducidad.webp)

Por protección de datos (RGPD): archivar los proyectos tras N días sin que nadie entre y borrarlos definitivamente tras M días archivados. 0 desactiva cada paso; viene desactivada. *Ver a qué proyectos afecta* enseña la lista antes de guardar. Se revisa cada hora mientras el servidor está en marcha; *Aplicar ahora* lo hace en el momento. Los proyectos con un entrenamiento en marcha o en cola no se tocan. Desde la consola: `entrenamodelosml caducidad --revisar` y `entrenamodelosml caducidad`. Los días de esta pestaña son los del servidor: los centros que fijan los suyos en *Mi centro* usan los suyos.

## Copias de seguridad

![Copias de seguridad](img/guia/es/99-admin-copias.webp)

Una copia es un .zip en `<datos>/copias/` con la base de datos (una copia lógica, tabla a tabla, que vale para SQLite y MySQL) y los archivos de los proyectos y de los módulos y exportadores instalados. No incluye cachés, redes preentrenadas, registros (tampoco los de auditoría) ni temporales.

- Desde el panel: crear (con barra de progreso), descargar y borrar. Copia diaria opcional a la hora elegida, conservando las N últimas.
- Desde la consola: `entrenamodelosml copia crear`, `copia listar`.
- **Restaurar** solo desde la consola, con el servicio parado: `entrenamodelosml copia restaurar copia-AAAAMMDD-HHMMSS.zip`. Debe ser una instalación vacía (o `--forzar`, que borra lo que haya). Una copia de una versión anterior se restaura en una instalación nueva: el esquema se actualiza antes de cargar las filas.

## Base de datos

![Migrar a MySQL o MariaDB](img/guia/es/100-admin-bd.webp)

Con SQLite, el panel permite migrar a MySQL o MariaDB:

1. Crea una base de datos vacía y un usuario:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'una-clave';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. En *Base de datos*, escribe los datos y pulsa *Probar la conexión* y luego *Migrar*. Se crea el esquema, se copian todas las tablas y se comprueba que no falta ninguna fila. SQLite no se toca. Si la base de datos se comparte con otras aplicaciones, escribe un prefijo para las tablas (por ejemplo, `ml_`): ver [MySQL sin root](instalacion-servidor-existente.md#caso-4-mysql-sin-root-con-una-base-de-datos-ya-creada).
3. Pon las líneas que muestra el panel en `[base_datos]` de config.toml y reinicia el servicio.

Hazlo cuando no haya clase: lo que cambie durante la copia no pasa a MySQL. Desde la consola: `entrenamodelosml migrar-bd "mysql+pymysql://emml:una-clave@localhost/entrenamodelosml?charset=utf8mb4"` (con `--prefijo ml_` si hace falta).

## Auditoría

![Auditoría de toda la instalación](img/guia/es/101-admin-auditoria.webp)

Qué ha hecho cada usuario, cuándo y desde qué dirección IP. La administración ve toda la instalación; la dirección, en *Mi centro → Auditoría*, solo lo de su centro.

### Buscar

Se muestran los registros más recientes que cumplen **todos** los filtros. Sin filtros, los últimos.

| Filtro | Qué busca |
| --- | --- |
| Perfil | Administración, dirección, docente, alumnado, sistema (tareas automáticas y consola) o desconocido (alguien que no llegó a entrar) |
| Usuario | Parte del nombre de usuario, sin distinguir mayúsculas ni tildes. El alumnado no tiene cuenta: su «usuario» es el nombre del proyecto |
| Centro | Uno, o *Ninguno (todo el servidor)* para lo que no es de ningún centro. Solo en la administración |
| Grupo | Parte del nombre del grupo |
| Módulo | Parte del nombre o del `id` del algoritmo o exportador |
| Actividad | Un suceso concreto (*Modelo borrado*) o toda una categoría (*Entrenamientos y modelos (todo)*) |
| Desde el día, hasta el día | Los dos días incluidos, en la hora de tu ordenador |
| Máximo de registros | 10, 20, 50, 100, 200, 500 o 1000. Si hay más, lo dice encima de la tabla |

Los títulos de las columnas ordenan los registros mostrados. Los filtros se recuerdan hasta cerrar la sesión. Lo que se intentó y no se hizo aparece en rojo como *No realizado*, con el motivo.

### Qué se registra

| Categoría | Sucesos |
| --- | --- |
| Accesos | Entradas, entradas fallidas, salidas, cambios de contraseña y de perfil, accesos no permitidos |
| Cuentas, centros y grupos | Crear, modificar y borrar |
| Proyectos | Crear, abrir (docentes, dirección y administración), modificar, archivar, restaurar, borrar y exportar |
| Clases y ejemplos | Crear, modificar y borrar clases; añadir, mover, tirar a la papelera, restaurar y borrar ejemplos, con el número de ejemplos |
| Entrenamientos y modelos | Pedir, pausar, reanudar, cancelar y cómo acaba cada entrenamiento; modificar, borrar, probar y descargar modelos |
| Módulos y exportadores | Instalar, eliminar, habilitar, deshabilitar y comprobar; instalar sus paquetes |
| Servidor y copias | Ajustes, caducidad, copias y migración de la base de datos |

- **No se guardan** contraseñas, ni el contenido de los ejemplos, ni lo que se prueba. De un cambio se apunta qué campo cambió, no el valor.
- Consultar listas y fichas no se registra. Las pruebas seguidas del mismo modelo se agrupan (una por minuto), y las veces que se abre un proyecto, también (una cada 10 minutos).
- La dirección ve además lo que la administración hace en su centro. Una entrada fallida con un nombre de proyecto que existe en varios centros no se puede atribuir a ninguno: solo la ve la administración.
- Un registro conserva los nombres que había entonces, aunque la cuenta o el grupo ya no existan.

### Los archivos

Los registros son archivos de texto en `<datos>/registros/`, uno por mes: `auditoria-AAAA-MM.log`. Cada línea es un suceso en JSON, con la hora en UTC, así que se pueden leer con cualquier herramienta:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

Desde el panel no se pueden cambiar ni borrar. Se conservan 12 meses completos además del actual; se cambia en `config.toml` y se aplica al reiniciar:

```toml
[auditoria]
conservar_meses = 12   # 0 = siempre
```

Llevan nombres de usuario y direcciones IP, que son datos personales: no los guardes más tiempo del necesario y cuéntalo en la página de *Términos y privacidad* (ya incluye un apartado; si cambias el plazo, cámbialo también ahí). Las copias de seguridad no los incluyen: para guardarlos aparte, copia los archivos. La auditoría empieza al instalar la 2.0 (la 2.0.0rc3, si usaste las versiones de prueba); no hay registros de antes.
