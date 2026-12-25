# ADR 0018: auditoría en archivos de texto

- Estado: propuesta (2026-12-25), pendiente de que David la valide. David pidió registrar en un archivo
  de texto toda la actividad de los usuarios, buscarla desde el panel con filtros y que la dirección vea
  solo la de su centro. El modo de hacerlo son decisiones propias.

## Formato

- Una línea JSON por suceso, en un archivo por mes (`registros/auditoria-AAAA-MM.log`). Frente a un texto
  libre, los campos se filtran sin ambigüedad y un nombre con espacios o saltos de línea no puede falsear
  otra línea. Frente a una tabla, no crece la base de datos ni hace falta una migración.
- Cada línea se añade con una sola escritura (`O_APPEND`): la web, los trabajadores y la consola escriben
  en el mismo archivo sin bloqueos.
- Se guardan los nombres además de los `id`: el registro se entiende aunque la cuenta o el grupo se borren.
- La búsqueda lee desde el final y se detiene al llegar al máximo pedido. No hay índice: con un año de uso
  de varios centros basta, y si no, se acota por fechas.

## Qué se registra y dónde

- El servidor apunta cada petición con la tabla `auditoria.RUTAS`, en un solo sitio, en vez de llamar al
  registro desde cada ruta. Una prueba recorre la API y falla si una ruta que cambia datos no está.
- También se registran los intentos fallidos. Los de quien no ha entrado y ya está bloqueado se agrupan,
  para que nadie llene el disco.
- Las lecturas no se registran, salvo abrir un proyecto, exportarlo y descargar modelos o copias.
- «Módulo» es el algoritmo o el exportador. Las secciones de la aplicación son las categorías de sucesos.
- Si no se puede escribir, la petición sigue adelante: una clase no se para porque falle el registro.

## Privacidad

- Ni contraseñas, ni contenido de los ejemplos, ni valores cambiados. Sí nombres de usuario e IP.
- 12 meses y configurable. No va en las copias de seguridad, que se descargan y circulan más, ni se
  puede borrar desde el panel: quien administra podría borrar su propio rastro. Con acceso al servidor sí
  se puede cambiar; una garantía mayor pediría enviarlo a otra máquina.
- El centro de cada suceso se decide al escribirlo y el servidor impone el de la dirección al buscar. Un
  intento contra otro centro queda en el de quien lo hace, sin nombres del otro.
