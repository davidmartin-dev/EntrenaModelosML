# ADR 0015: varios centros en una instalación y rol «director»

- Estado: aceptada (fase 6 de la 2.0). La regla de módulos y exportadores la decidió David; el
  resto son decisiones propias.

## Contexto

Un mismo servidor puede dar servicio a varios centros educativos, por ejemplo uno por
ayuntamiento o por centro de profesorado. Cada centro necesita a alguien que gestione a sus docentes
sin depender del administrador del servidor. Ningún centro debe ver nada de otro. Una instalación
con un solo centro tiene que seguir funcionando exactamente como en la 1.0.

## Decisión

### Qué es de cada centro y qué es de toda la instalación

| De toda la instalación (administrador) | De cada centro |
| --- | --- |
| Instalar, actualizar y quitar módulos y exportadores; sus dependencias | Habilitar o deshabilitar en el centro los módulos y exportadores que el administrador tiene habilitados (director) |
| Trabajadores de la cola, perfil de recursos, épocas máximas, pruebas | Cuota de disco del centro y cuota por defecto de sus proyectos (las fija el administrador) |
| Caducidad por defecto | Caducidad propia del centro (director); si no la fija, se usa la de la instalación |
| Copias diarias de toda la instalación, restaurar y migrar la base de datos | Copias del centro bajo demanda, para descargarlas (director) |
| Centros, administradores y directores | Docentes, grupos y proyectos del centro (director) |

### Datos

- Tabla `centros` (`id`, `nombre`, `activo`, `creado`, `ajustes` en JSON). Los ajustes del centro
  son `cuota_centro_mb` (0 = sin límite), `cuota_proyecto_mb`, `caducidad_archivar_dias`,
  `caducidad_borrar_dias`, `modulos_deshabilitados` y `exportadores_deshabilitados`. Un valor que
  falta significa «el de la instalación».
- `usuarios`, `grupos` y `proyectos` llevan `centro_id`. El grupo toma el centro de su docente y el
  proyecto el de su grupo. Así filtrar por centro es una condición directa, sin cadenas de uniones.
- La migración 0008 crea el «Centro por defecto» y le asigna todo lo que existe. Con un solo centro
  nada cambia: el administrador no ve el selector de centro hasta que crea un segundo centro.

### Roles

- **Administrador.** Ve y gestiona toda la instalación. Tiene un centro «de casa» (el de sus propios
  grupos), pero sus permisos no dependen de él.
- **Director.** Es un docente de su centro con más permisos *en su centro*. Crea, cambia y da de baja
  a los docentes del centro (no a administradores ni a otros directores), ve y gestiona los grupos
  y proyectos del centro, ve el panel del centro, habilita o deshabilita módulos y exportadores,
  fija la caducidad y hace copias del centro. No instala ni quita módulos o exportadores y no cambia
  ajustes de la instalación.
- **Docente.** Como en la 1.0: sus grupos y los proyectos de sus grupos.
- Solo el administrador nombra directores o cambia a alguien de centro. Una cuenta con grupos no se
  puede cambiar de centro (habría que mover también sus grupos y proyectos).

### Entrada

- **Docentes y directores**: el nombre de usuario sigue siendo único en toda la instalación, porque
  se entra sin elegir centro. Si un nombre ya existe en otro centro, la respuesta es la misma que en
  la 1.0 («ese usuario ya existe»). Esto revela que el nombre está ocupado, nada más.
- **Alumnado que se da de alta**: con el código de grupo, que es único en la instalación y ya dice
  el centro.
- **Alumnado que entra en un proyecto**: el nombre del proyecto es único *dentro de su centro*, no
  en toda la instalación, para que un centro no sepa qué nombres usa otro. Al entrar se prueban los
  proyectos con ese nombre y vale el único cuya clave coincide. Si coinciden dos (mismo nombre y
  misma clave en dos centros, algo muy improbable), se pide al alumnado que avise a su docente para
  que cambie la clave.
- Un centro desactivado no deja entrar a sus docentes, directores ni alumnado, ni dar de alta
  proyectos. Sus datos no se borran.

### Permisos y pruebas

- Toda la lógica de permisos está en `permisos.py`: quién ve un centro, un grupo o un proyecto, y el
  filtro de las consultas de listados. Las rutas no comparan roles por su cuenta.
- Lo que no se puede ver responde `404` si el identificador es de otro centro, igual que si no
  existiera, para no revelar qué identificadores existen en otros centros. Lo que sí se ve pero no
  se puede cambiar responde `403`.
- `tests/test_multicentro.py` se escribió antes que el código. Monta dos centros con su director,
  docente y alumnado, y recorre **todas** las rutas de la API (una prueba falla si aparece una ruta
  nueva que no está en la tabla de permisos).

### Copias del centro

Una copia del centro tiene el mismo formato que la de la instalación, pero solo con las filas y los
archivos de ese centro, más los módulos y exportadores instalados. Se restaura con el mismo comando
de consola en una instalación vacía, por ejemplo para llevar un centro a su propio servidor. No se
puede restaurar «encima» de otra instalación con más centros: los identificadores chocarían.

## Consecuencias

- Las consultas de listados llevan un filtro más; con los índices en `centro_id` no se nota.
- La cuota del centro se comprueba al añadir ejemplos, sumando en la base de datos lo que ocupan
  sus proyectos (no se recorre el disco).
- La caducidad se calcula por centro: el proceso periódico recorre los centros con su ajuste.
- Restaurar solo un centro dentro de una instalación con varios queda fuera (se puede añadir más
  adelante con renumeración de identificadores).
