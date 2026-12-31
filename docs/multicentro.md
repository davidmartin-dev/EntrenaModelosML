# Varios centros en un servidor

Guía para la administración que quiere dar servicio a **varios centros educativos** desde una sola instalación (por ejemplo, un servidor compartido por los centros de una zona) y para la dirección de cada centro. El detalle de cada pantalla está en el [panel de administración](administracion.md#centros).

Con un solo centro no hace falta nada de esto: la plataforma funciona como en la 1.0 y no aparece ningún selector de centro.

## Cómo funciona

- Cada centro tiene sus **cuentas, grupos y proyectos**. Nadie de un centro ve nada de otro: ni en el panel, ni en las listas, ni en la API.
- El **alumnado** entra igual que siempre, con el nombre del proyecto y su contraseña. Dos centros pueden tener un proyecto con el mismo nombre; entra en el que tiene esa contraseña.
- La **administración** gestiona toda la instalación: los centros, sus cuotas, los módulos y exportadores instalados, el servidor y las copias completas.
- La **dirección** (rol *Director/a*) gestiona su centro: sus docentes, sus grupos y proyectos, qué algoritmos y descargas se usan en él, su caducidad y sus copias. No instala nada ni cambia cuotas.

| Quién | Qué ve y qué hace |
| --- | --- |
| Administración | Todo: centros, cuotas, módulos y exportadores, servidor, copias completas, migración de la base de datos, auditoría de todos los centros |
| Dirección | Su centro: docentes, grupos y proyectos, módulos y exportadores del centro, caducidad, copias del centro, auditoría del centro |
| Docente | Sus grupos y proyectos |
| Alumnado | Su proyecto |

![Centros](img/guia/es/93-admin-centros.webp)

## Antes de empezar

- **Un responsable del servidor.** La administración tiene acceso a los datos de todos los centros. Acordad por escrito quién es, qué datos se guardan y durante cuánto tiempo, y revisad la página de *Términos y privacidad* (en `locales/paginas/terminos.es.md`) para que diga quién es el responsable del tratamiento.
- **Recursos.** La cola de entrenamientos es **una sola para todos los centros**, por orden de llegada. Un servidor de 16 GB sin GPU atiende bien a uno o dos grupos entrenando a la vez. Si varios centros van a usarlo en la misma franja horaria, sube los trabajadores y la memoria (*Administración → Servidor*, perfil de recursos) y fija cuotas.
- **Espacio en disco.** Calcula el espacio de cada centro: las imágenes y los sonidos ocupan mucho más que los textos o los números. Las cuotas por centro evitan que uno llene el disco de todos.

## Paso a paso (administración)

1. **Renombra el centro que ya existe.** *Administración → Centros*: el «Centro por defecto» es el tuyo (o el primero que usó la plataforma).
2. **Crea los demás centros** en la misma pestaña.
3. **Fija las cuotas** de cada centro (icono del disco): espacio total y cuota por defecto de sus proyectos.
4. **Crea una cuenta de dirección por centro.** *Administración → Cuentas y proyectos*, con rol *Director/a* y su centro. Envía a cada director o directora su usuario y una contraseña provisional por un canal seguro, y pídele que la cambie al entrar.
5. **Habilita los módulos y exportadores** que vayan a usar todos (*Administración → Módulos*). Cada dirección podrá deshabilitar en su centro los que no quiera.
6. **Activa la copia diaria completa** (*Administración → Copias*). Las copias de la dirección son solo de su centro y no sustituyen a esta.

## Paso a paso (dirección)

![Cuentas y proyectos del centro](img/guia/es/81-centro-cuentas.webp)

1. Entra con tu cuenta y cambia la contraseña (*Mi perfil*).
2. **Da de alta a tus docentes** en *Mi centro → Cuentas y proyectos*.
3. **Elige los algoritmos y descargas** del centro en *Mi centro → Módulos y exportadores*. Por ejemplo, deshabilita las descargas para placas si el centro no tiene.
4. **Decide la caducidad** en *Mi centro → Caducidad y cuotas*: cuántos días sin uso pasan antes de archivar y de borrar los proyectos. Si no fijas nada, valen los días del servidor.
5. **Descarga una copia del centro** al final de cada trimestre (*Mi centro → Copias del centro*) y guárdala fuera del servidor.
6. **Consulta quién ha hecho qué** en *Mi centro → Auditoría*: entradas, cambios, entrenamientos y descargas de tu centro, con filtros por persona, grupo, actividad y fechas (ver [Auditoría](administracion.md#auditoría)).

## Situaciones frecuentes

| Situación | Qué hacer |
| --- | --- |
| Un docente cambia de centro | La administración lo mueve con *Cambiar el rol o el centro*. Solo se puede si no tiene grupos: antes, que otro docente del centro se quede con ellos o que se archiven |
| Un centro deja de usar la plataforma un tiempo | *Desactivar* el centro: nadie de él puede entrar y no se borra nada. Quien lo intenta con su contraseña lee que el centro está deshabilitado |
| Un centro se va a su propio servidor | La dirección descarga una copia del centro; en el servidor nuevo, vacío, se restaura con `entrenamodelosml copia restaurar` y se crea un administrador con `entrenamodelosml crear-admin`. Después, la administración borra el centro del servidor compartido |
| Un centro se queda sin espacio | Los ejemplos nuevos se rechazan con el aviso «Se ha llenado el espacio del centro». La administración sube la cuota, o la dirección borra proyectos viejos |
| Se va la persona de la dirección | La administración nombra a otra cuenta *Director/a* y desactiva la anterior |
| Un alumno no puede entrar con un nombre de proyecto que existe en otro centro | Es normal si la contraseña no coincide: cada centro tiene sus proyectos. Comprueba el nombre y la contraseña con su docente |
