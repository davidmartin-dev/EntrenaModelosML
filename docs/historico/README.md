# Histórico de la documentación

Aquí se guarda la documentación de las versiones principales anteriores, en PDF y tal como era al publicarse, con sus capturas. Sirve a los centros que siguen con una de ellas. La documentación de la versión actual está en [docs/](../README.md).

*This archive keeps the documentation of the previous main versions as PDF files, just as it was when each one was published. The current documentation is in [docs/en/](../en/README.md).*

| Versión | Publicada | Documentos | Originales en Markdown |
| --- | --- | --- | --- |
| **2.1** (actual) | 30 de diciembre de 2026 | [docs/](../README.md) | [v2.1.2](https://github.com/davidmartin-dev/EntrenaModelosML/tree/v2.1.2/docs) |
| **2.0** (la última fue la 2.0.1) | 26 de diciembre de 2026 | [ver](#versión-20) | [v2.0.1](https://github.com/davidmartin-dev/EntrenaModelosML/tree/v2.0.1/docs) |
| **1.0** | 23 de diciembre de 2026 | [ver](#versión-10) | [v1.0.0](https://github.com/davidmartin-dev/EntrenaModelosML/tree/v1.0.0/docs) |

Los cambios de cada versión están en el [CHANGELOG](../../CHANGELOG.md), y los pasos para pasar de una a otra, en [Actualizar a la 2.0 y a la 2.1](../actualizar-2.0.md).

## Versión 2.0

| Documento | Idiomas |
| --- | --- |
| Guía del alumnado · *Student guide* | [es](v2.0/es/guia-alumnado.pdf) · [en](v2.0/en/guia-alumnado.pdf) |
| Manual del docente · *Teacher manual* | [es](v2.0/es/manual-docente.pdf) · [en](v2.0/en/manual-docente.pdf) |
| Actividades de aula · *Classroom activities* | [es](v2.0/es/actividades.pdf) · [en](v2.0/en/actividades.pdf) |
| Instalación · *Installation* | [es](v2.0/es/instalacion.pdf) · [en](v2.0/en/instalacion.pdf) |
| Administración · *Administration* | [es](v2.0/es/administracion.pdf) · [en](v2.0/en/administracion.pdf) |
| Varios centros · *Several schools* | [es](v2.0/es/multicentro.pdf) · [en](v2.0/en/multicentro.pdf) |
| Actualizar desde la 1.0 · *Upgrading from 1.0* | [es](v2.0/es/actualizar.pdf) · [en](v2.0/en/actualizar.pdf) |
| Prueba rápida en Windows · *Quick trial on Windows* | [es](v2.0/es/prueba-windows.pdf) · [en](v2.0/en/prueba-windows.pdf) · [ca](v2.0/ca/prueba-windows.pdf) · [eu](v2.0/eu/prueba-windows.pdf) · [gl](v2.0/gl/prueba-windows.pdf) |
| Algoritmos, módulos y exportadores · *Algorithms, modules and exporters* | [es](v2.0/es/algoritmos-y-modulos.pdf) · [en](v2.0/en/algoritmos-y-modulos.pdf) |
| Desarrollo · *Development* | [es](v2.0/es/desarrollo.pdf) · [en](v2.0/en/desarrollo.pdf) |
| Documentación técnica · *Technical documentation* | [es](v2.0/es/documentacion-tecnica.pdf) · [en](v2.0/en/documentacion-tecnica.pdf) |
| Decisiones de arquitectura (ADR) · *Architecture decisions (ADR)* | [es](v2.0/es/decisiones-adr.pdf) |

## Versión 1.0

| Documento | Idiomas |
| --- | --- |
| Guía del alumnado · *Student guide* | [es](v1.0/es/guia-alumnado.pdf) |
| Manual del docente · *Teacher manual* | [es](v1.0/es/manual-docente.pdf) |
| Actividades de aula · *Classroom activities* | [es](v1.0/es/actividades.pdf) |
| Instalación · *Installation* | [es](v1.0/es/instalacion.pdf) |
| Administración · *Administration* | [es](v1.0/es/administracion.pdf) |
| Prueba rápida en Windows · *Quick trial on Windows* | [es](v1.0/es/prueba-windows.pdf) · [en](v1.0/en/prueba-windows.pdf) · [ca](v1.0/ca/prueba-windows.pdf) · [eu](v1.0/eu/prueba-windows.pdf) · [gl](v1.0/gl/prueba-windows.pdf) |
| Algoritmos, módulos y exportadores · *Algorithms, modules and exporters* | [es](v1.0/es/algoritmos-y-modulos.pdf) |
| Desarrollo · *Development* | [es](v1.0/es/desarrollo.pdf) |
| Documentación técnica · *Technical documentation* | [es](v1.0/es/documentacion-tecnica.pdf) |
| Decisiones de arquitectura (ADR) · *Architecture decisions (ADR)* | [es](v1.0/es/decisiones-adr.pdf) |

## Guardar una versión más

Al publicar una versión principal nueva (la 2.2 o la 3.0, no las de arreglos), se guarda la documentación de la anterior a partir de su última etiqueta:

```bash
cd herramientas/documentos
npm install
sh historico.sh v2.1.2 v2.1     # etiqueta y carpeta; los idiomas, si no son todos, van detrás: es,en
```

Después se añade la versión a las tablas de esta página. Los PDF de los nueve idiomas ocupan unos 110 MB; si son demasiados, basta con guardar algunos, porque los originales siguen siempre en la etiqueta.
