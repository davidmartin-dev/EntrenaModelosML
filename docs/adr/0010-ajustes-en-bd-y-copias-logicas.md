# ADR 0010: ajustes del panel en la base de datos y copias lógicas

- Estado: aceptada (decisión propia, fase 7)

## Contexto

El plan pide editar el perfil de recursos, la caducidad y las copias desde el panel, hacer copias
de seguridad «con un comando» y migrar de SQLite a MySQL desde el panel.

## Decisión

1. **Ajustes en la base de datos.** Lo que se cambia en el panel se guarda en la tabla `ajustes` y
   manda sobre config.toml, que queda como valor inicial. La web no reescribe config.toml: lo
   gestiona el instalador o el administrador del sistema, puede tener comentarios y no debe ser
   escribible por el servicio.
2. **Copias lógicas.** La base de datos se copia tabla a tabla en JSON (una fila por línea) dentro
   del .zip, junto con los archivos. La misma copia se restaura en SQLite o en MySQL, y el mismo
   código sirve para migrar entre ellos. No depende de `mysqldump` ni de copiar el archivo SQLite
   en caliente.
3. **Restaurar solo desde la consola**, con el servicio parado: es una operación destructiva que no
   debe poder lanzarse por error desde la web.
4. **La migración no cambia sola de base de datos**: copia y comprueba, y el panel enseña la línea
   de config.toml. Así el administrador decide cuándo reiniciar y conserva SQLite como respaldo.

## Consecuencias

- Una copia grande tarda más que copiar el archivo SQLite, pero es portable y comprobable.
- Los ajustes de config.toml que también están en el panel dejan de aplicarse en cuanto se guardan
  desde el panel (la documentación y config.ejemplo.toml lo avisan).
