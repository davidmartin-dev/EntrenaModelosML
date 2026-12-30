# Documentación de EntrenaModelosML

*English: [en/README.md](en/README.md).*

## Para usar la plataforma

- [Manual del docente](manual-docente.md): grupos, proyectos, seguimiento y consejos para el aula.
- [Guía rápida para el alumnado](guia-alumnado.md): para repartir o imprimir.
- [Registrar datos con micro:bit V2](microbit.md) (experimental): programas para la placa y CSV con columna «clase».
- [CyberPi](cyberpi.md) (experimental): registrar datos con cualquier combinación de sensores y llevar el modelo a la placa con mBlock.
- [Kit de Arduino UNO R4 WiFi](kit-arduino.md) (experimental): registrar datos con los sensores del kit escolar, con el cable o lejos del ordenador, y llevar el modelo a la placa.
- [Kit de micro:bit V2](kit-microbit.md) (experimental): registrar datos con los módulos del kit escolar y los sensores de la placa, y llevar el modelo a la placa con sus salidas.
- [Actividades de aula](actividades/): cuatro actividades listas para usar (textos, imágenes, sonidos y números), cinco más para [micro:bit V2](actividades/microbit/README.md), cuatro para [CyberPi](actividades/cyberpi/README.md), cuatro para el [kit de Arduino](actividades/kit-arduino/README.md) y cinco para el [kit de micro:bit](actividades/kit-microbit/README.md).

## Para instalarla y administrarla

- [Instalación](instalacion.md): qué paquete elegir, requisitos, apertura fuera del centro (NAT y HTTPS) y problemas frecuentes.
  - [Instalación clásica](instalacion-clasica.md): Apache y systemd.
  - [Instalación con Docker](instalacion-docker.md): Caddy y contenedores.
  - [Instalar en un servidor que ya está en uso](instalacion-servidor-existente.md): Apache con otras webs, puertos ocupados y MySQL sin root.
- [Prueba rápida en Windows](prueba-windows.md) ([en](prueba-windows.en.md), [gl](prueba-windows.gl.md), [eu](prueba-windows.eu.md), [ca](prueba-windows.ca.md)): para conocer la plataforma en un PC, sin instalarla. No sirve para el aula.
- [Panel de administración](administracion.md): cuentas, centros, módulos, servidor, caducidad, copias, base de datos y auditoría.
- [Varios centros en un servidor](multicentro.md): planificar y poner en marcha una instalación compartida.
- [Actualizar a la 2.0 y a la 2.1](actualizar-2.0.md).

## Para desarrollarla y ampliarla

- [Documentación técnica](tecnica/): arquitectura, modelo de datos, API, cola y guías para crear algoritmos y exportadores.
- [Guía de desarrollo](desarrollo.md): arrancar en local, pruebas y detalles de cada parte.
- [Módulos de algoritmos](modulos.md), [algoritmos integrados](algoritmos.md) y [exportadores](exportadores.md).
- [Decisiones de arquitectura (ADR)](adr/).

## Idiomas

- [Traducir la plataforma](traducir.md): revisar un idioma, añadir otro y la herramienta `herramientas/traducir.py`.
