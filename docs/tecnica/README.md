# Documentación técnica

Para quien mantiene la plataforma o quiere ampliarla. Para instalarla, ver [../instalacion.md](../instalacion.md); para usarla, el [manual del docente](../manual-docente.md).

| Documento | Contenido |
| --- | --- |
| [arquitectura.md](arquitectura.md) | Piezas, procesos, flujo de una petición, seguridad, carpeta de datos y configuración |
| [modelo-datos.md](modelo-datos.md) | Tablas de la base de datos (generado) |
| [api.md](api.md) y [openapi.json](openapi.json) | Rutas de la API (generado; también en `/api/docs`) |
| [cola.md](cola.md) | Cola de entrenamientos: estados, trabajadores, estimación y calibración |
| [../modulos.md](../modulos.md) | Formato de los módulos de algoritmos (`manifest.toml`, `modulo.py`, `locales/`) |
| [../algoritmos.md](../algoritmos.md) | Los diez algoritmos integrados y su exactitud |
| [../exportadores.md](../exportadores.md) | Formato portable de los modelos y formato de los exportadores |
| [crear-algoritmo.md](crear-algoritmo.md) | Guía paso a paso: escribir, probar e instalar un algoritmo |
| [crear-exportador.md](crear-exportador.md) | Guía paso a paso: escribir, probar e instalar un exportador |
| [iconos.md](iconos.md) | Iconos SVG: cuál lleva cada módulo, cómo usarlos y cómo añadir uno |
| [../desarrollo.md](../desarrollo.md) | Arrancar en local, pruebas y detalles de cada fase |
| [../administracion.md](../administracion.md) | Panel de administración |
| [../traducir.md](../traducir.md) | Traducciones: herramienta, revisar un idioma y añadir otro |
| [../adr/](../adr) | Decisiones de arquitectura (ADR 0001 a 0016) |

`api.md`, `openapi.json` y `modelo-datos.md` se generan desde el código:

```bash
venv/bin/python docs/tecnica/generar_referencia.py
```
