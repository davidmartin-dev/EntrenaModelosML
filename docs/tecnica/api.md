<!-- Generado por docs/tecnica/generar_referencia.py: no lo edites a mano. -->

# API de EntrenaModelosML 2.1.2

La especificación completa está en [openapi.json](openapi.json). Con el servidor en marcha se puede explorar y probar en `/api/docs`.

Todas las peticiones que cambian algo (POST, PUT, PATCH, DELETE) necesitan la cabecera `X-EntrenaModelosML: 1` y la cookie de sesión. Los errores se devuelven como `{"detail": {"error": "error.clave"}}`, con la clave traducible en `locales/`.

## Administración

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/admin/ajustes` | Ver Ajustes |
| PATCH | `/api/admin/ajustes` | Cambiar Ajustes |
| GET | `/api/admin/bd` | Ver Bd |
| POST | `/api/admin/bd/migrar` | Copia la base de datos SQLite actual a MySQL/MariaDB. El servidor sigue usando SQLite hasta que se cambie config.toml y se reinicie (el panel enseña la línea que hay que poner). |
| POST | `/api/admin/bd/probar` | Probar Bd |
| GET | `/api/admin/caducidad` | Proyectos que se archivarían y borrarían con estos días (o con los ajustes actuales). |
| POST | `/api/admin/caducidad/aplicar` | Aplicar Caducidad |
| GET | `/api/admin/copias` | Listar Copias |
| POST | `/api/admin/copias` | Crear Copia |
| DELETE | `/api/admin/copias/{nombre}` | Borrar Copia |
| GET | `/api/admin/copias/{nombre}` | Descargar Copia |
| GET | `/api/admin/docentes` | Cuentas con el número de grupos y proyectos y el total de recursos de sus proyectos. El director ve las de su centro (sin los administradores); el administrador, todas o las de `?centro_id=`. |
| POST | `/api/admin/docentes` | Crear Docente |
| PATCH | `/api/admin/docentes/{id_}` | Cambiar Docente |
| GET | `/api/admin/docentes/{id_}/proyectos` | Proyectos De Docente |
| GET | `/api/admin/estado` | Estado |
| GET | `/api/admin/exportadores` | Listar Exportadores |
| DELETE | `/api/admin/exportadores/{id_}` | Eliminar Exportador |
| PATCH | `/api/admin/exportadores/{id_}` | Cambiar Exportador |
| GET | `/api/admin/exportadores/{id_}/dependencias` | Ver Dependencias Exportador |
| POST | `/api/admin/exportadores/{id_}/dependencias` | Instala con pip los paquetes que necesita un exportador (p. ej. PyTorch para ESP-DL). |
| DELETE | `/api/admin/modulos/{id_}` | Elimina un módulo instalado. Los modelos ya entrenados con él se conservan, pero no se podrán probar ni descargar hasta que se vuelva a instalar. |
| GET | `/api/admin/modulos/{id_}/dependencias` | Ver Dependencias |
| POST | `/api/admin/modulos/{id_}/dependencias` | Instala con pip los paquetes del módulo y, si todo va bien, encola su prueba. |
| GET | `/api/admin/modulos/{id_}/uso` | Cuántos modelos se han entrenado con el módulo (para avisar antes de eliminarlo). |
| POST | `/api/admin/paquetes` | Instala un algoritmo o un exportador desde un .zip. Un algoritmo queda deshabilitado hasta pasar la prueba, que se encola sola si tiene sus dependencias. |
| GET | `/api/admin/proyectos` | Listar Todos Los Proyectos |
| GET | `/api/admin/tareas/{id_}` | Ver Tarea |

## Alumnado

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/proyecto` | Proyecto Abierto |
| GET | `/api/proyecto/instrucciones` | Instrucciones Proyecto Abierto |
| POST | `/api/proyectos/alta` | Alta Proyecto |

## Auditoría

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/auditoria` | Los sucesos más recientes que cumplen los filtros. `tipo` admite un suceso o una categoría; `centro_id=0`, los que no son de ningún centro (el director siempre recibe los de su centro); `hasta` no se incluye; `limite` es 10, 20, 50, 100, 200, 500 o 1000. |
| GET | `/api/auditoria/opciones` | Valores para los filtros: tipos de suceso por categoría y los usuarios, grupos y módulos actuales. |

## Centros

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/centros` | Todos los centros (administrador) o el propio (director). |
| POST | `/api/centros` | Crear |
| DELETE | `/api/centros/{cid}` | Solo un centro vacío (sin cuentas, grupos ni proyectos). |
| GET | `/api/centros/{cid}` | Ver |
| PATCH | `/api/centros/{cid}` | Cambiar |
| PATCH | `/api/centros/{cid}/ajustes` | Cuotas (solo el administrador) y caducidad (también el director). null = la de la instalación. |
| GET | `/api/centros/{cid}/caducidad` | Proyectos del centro que se archivarían o borrarían con sus ajustes actuales. |
| GET | `/api/centros/{cid}/copias` | Listar Copias |
| POST | `/api/centros/{cid}/copias` | Crear Copia |
| DELETE | `/api/centros/{cid}/copias/{nombre}` | Borrar Copia |
| GET | `/api/centros/{cid}/copias/{nombre}` | Descargar Copia |
| PATCH | `/api/centros/{cid}/exportadores/{id_}` | Cambiar Exportador |
| GET | `/api/centros/{cid}/modulos` | Ver Modulos |
| PATCH | `/api/centros/{cid}/modulos/{id_}` | Cambiar Modulo |

## Clases y ejemplos

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/proyectos/{pid}` | Ver Proyecto |
| GET | `/api/proyectos/{pid}/clases` | Listar Clases |
| POST | `/api/proyectos/{pid}/clases` | Nueva Clase |
| PUT | `/api/proyectos/{pid}/clases/orden` | Ordenar Clases |
| DELETE | `/api/proyectos/{pid}/clases/{cid}` | Borrar Clase |
| PATCH | `/api/proyectos/{pid}/clases/{cid}` | Renombrar Clase |
| GET | `/api/proyectos/{pid}/clases/{cid}/ejemplos` | Ejemplos De Clase |
| POST | `/api/proyectos/{pid}/clases/{cid}/ejemplos` | Subir Ejemplos |
| POST | `/api/proyectos/{pid}/clases/{cid}/frases` | Anadir Frases |
| PUT | `/api/proyectos/{pid}/columnas` | Nombres de las columnas de un proyecto de números. Su número solo se puede cambiar mientras el proyecto no tenga filas (ni en la papelera). |
| GET | `/api/proyectos/{pid}/cyberpi` | Sensores que se pueden registrar con una CyberPi, por grupos, y las columnas que da cada uno. |
| GET | `/api/proyectos/{pid}/cyberpi/{parte}` | Lo que hace falta para registrar con una CyberPi: `programa` (proyecto de mBlock con los sensores pedidos, p. ej. «distancia:2,luz») o `lector` (página que recibe los datos por el cable). |
| POST | `/api/proyectos/{pid}/ejemplos/mover` | Mover Ejemplos |
| POST | `/api/proyectos/{pid}/ejemplos/papelera` | A La Papelera |
| GET | `/api/proyectos/{pid}/ejemplos/{mid}/archivo` | Archivo De Ejemplo |
| GET | `/api/proyectos/{pid}/ejemplos/{mid}/miniatura` | Miniatura De Ejemplo |
| GET | `/api/proyectos/{pid}/exportar` | Exportar |
| POST | `/api/proyectos/{pid}/importar` | Importa un .zip con una carpeta por clase (o un proyecto exportado) en este proyecto. En los de números, también un CSV con una columna «clase». |
| GET | `/api/proyectos/{pid}/kits/arduino` | Sensores y mandos del kit de Arduino UNO R4 WiFi, con su puerto, sus columnas y la biblioteca que necesitan. |
| GET | `/api/proyectos/{pid}/kits/arduino/programa` | Un .zip con el programa para registrar datos con el kit de Arduino (sensores y mandos pedidos, p. ej. «luz,sonido,mandos,pantalla»), la página que los recibe por el cable y la hoja de conexiones. |
| GET | `/api/proyectos/{pid}/kits/microbit` | Sensores de la micro:bit V2 y módulos de su kit, con sus columnas, y los pines que se reparten. |
| GET | `/api/proyectos/{pid}/kits/microbit/programa` | Un .zip con el proyecto de MakeCode para registrar datos con el kit de micro:bit (sensores pedidos, p. ej. «acelerometro,tierra,ldr»), la página que los recibe por el cable y la hoja de conexiones. |
| GET | `/api/proyectos/{pid}/microbit` | Sensores que se pueden registrar con una micro:bit y las columnas que da cada uno. |
| GET | `/api/proyectos/{pid}/microbit/{papel}` | Proyecto de MakeCode (.mkcd) que registra datos: una placa (`registro`) o una pareja (`emisora` y `receptora`). |
| DELETE | `/api/proyectos/{pid}/papelera` | Vaciar Papelera |
| GET | `/api/proyectos/{pid}/papelera` | Ver Papelera |
| POST | `/api/proyectos/{pid}/papelera/borrar` | Borrar De La Papelera |
| POST | `/api/proyectos/{pid}/papelera/restaurar` | Restaurar |

## Descargas

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/exportadores/{id_}/instrucciones` | Instrucciones |
| GET | `/api/proyectos/{pid}/modelos/{mid}/descargar/{destino}` | Descargar |
| GET | `/api/proyectos/{pid}/modelos/{mid}/descargas` | Destinos |

## Entrenamiento

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/admin/modulos` | Listar Modulos |
| PATCH | `/api/admin/modulos/{id_}` | Cambiar Modulo |
| POST | `/api/admin/modulos/{id_}/probar` | Probar Modulo |
| GET | `/api/cola` | Trabajos activos y los terminados en la última hora. |
| GET | `/api/modulos/{id_}/saber-mas` | Ayuda ampliada de un algoritmo (Markdown), en el idioma pedido con ?idioma=. |
| GET | `/api/proyectos/{pid}/algoritmos` | Módulos habilitados para el tipo del proyecto, con su formulario de parámetros. |
| POST | `/api/proyectos/{pid}/entrenar` | Entrenar |
| POST | `/api/proyectos/{pid}/estimar` | Duración prevista con estos parámetros y cuándo empezaría si se encolara ahora. |
| GET | `/api/proyectos/{pid}/modelos` | Listar Modelos |
| DELETE | `/api/proyectos/{pid}/modelos/{mid}` | Borrar Modelo |
| GET | `/api/proyectos/{pid}/modelos/{mid}` | Ver Modelo |
| PATCH | `/api/proyectos/{pid}/modelos/{mid}` | Cambiar Modelo |
| GET | `/api/proyectos/{pid}/trabajos` | Trabajos Proyecto |
| GET | `/api/trabajos/{id_}` | Ver Trabajo |
| POST | `/api/trabajos/{id_}/cancelar` | Cancelar |
| POST | `/api/trabajos/{id_}/pausar` | Pausar |
| POST | `/api/trabajos/{id_}/reanudar` | Reanudar |

## Grupos y proyectos

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/grupos` | Listar Grupos |
| POST | `/api/grupos` | Crear Grupo |
| DELETE | `/api/grupos/{id_}` | Borrar Grupo |
| PATCH | `/api/grupos/{id_}` | Cambiar Grupo |
| GET | `/api/grupos/{id_}/proyectos` | Listar Proyectos Grupo |
| POST | `/api/grupos/{id_}/proyectos` | Crear Proyecto Grupo |
| POST | `/api/grupos/{id_}/proyectos/importar` | Crea un proyecto nuevo en el grupo a partir de un .zip exportado o con una carpeta por clase. |
| DELETE | `/api/proyectos/{id_}` | Borrado definitivo. Por seguridad, el proyecto debe estar archivado antes. |
| PATCH | `/api/proyectos/{id_}` | Cambiar Proyecto |
| GET | `/api/proyectos/{id_}/instrucciones` | Ver Instrucciones |
| PUT | `/api/proyectos/{id_}/instrucciones` | Editar Instrucciones |

## Gráficos

| Método | Ruta | Qué hace |
| --- | --- | --- |
| POST | `/api/proyectos/{pid}/modelos/{mid}/explicar` | Explicar |
| GET | `/api/proyectos/{pid}/modelos/{mid}/graficos` | Todos los modelos tienen al menos el dibujo de cómo están hechos («esquema»). |
| GET | `/api/proyectos/{pid}/modelos/{mid}/graficos/{tipo}.svg` | Dibujo |
| POST | `/api/proyectos/{pid}/modelos/{mid}/recorrido` | Recorrido |

## Panel

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/panel` | Panel |

## Pruebas

| Método | Ruta | Qué hace |
| --- | --- | --- |
| POST | `/api/proyectos/{pid}/probar` | Probar |
| GET | `/api/proyectos/{pid}/pruebas` | Modelos Para Probar |

## Sesión

| Método | Ruta | Qué hace |
| --- | --- | --- |
| GET | `/api/estado` | Estado |
| POST | `/api/instalacion/admin` | Solo funciona mientras no exista ninguna cuenta (asistente de primera instalación). |
| GET | `/api/operaciones/{op}` | Progreso de una importación o exportación en marcha (ver operaciones.py). |
| DELETE | `/api/sesion` | Salir |
| GET | `/api/sesion` | Quien Soy |
| PUT | `/api/sesion/clave` | Cambiar Clave Propia |
| PUT | `/api/sesion/perfil` | Idioma y estilo por defecto del docente (y del alumnado de sus grupos). |
| POST | `/api/sesion/proyecto` | Entrar Proyecto |
| POST | `/api/sesion/usuario` | Entrar Usuario |

