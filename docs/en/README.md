# EntrenaModelosML documentation

[Castellano](../README.md) · [Català](../ca/README.md) · [Euskara](../eu/README.md) · [Galego](../gl/README.md) · **English** · [Deutsch](../de/README.md) · [Français](../fr/README.md) · [Italiano](../it/README.md) · [Português](../pt/README.md)

> The [Spanish documentation](../README.md) is the reference if anything differs.

Every document is also available as a PDF, ready to print or hand out: the link is next to each one.

## Using the platform

- [Visual guide](visual-guide.md) ([PDF](../pdf/en/guia-visual.pdf)): screenshots of every screen, ordered by who uses it.
- [Teacher manual](teacher-manual.md) ([PDF](../pdf/en/manual-docente.pdf)): groups, projects, monitoring and tips for the classroom.
- [Quick guide for students](student-guide.md) ([PDF](../pdf/en/guia-alumnado.pdf)): to hand out or print.
- [Classroom activities](activities/README.md) ([PDF](../pdf/en/actividades.pdf)): four ready-to-use activities with texts, images, sounds and numbers.

## With the classroom boards (experimental)

- [micro:bit V2](microbit.md) ([PDF](../pdf/en/microbit.pdf)): record data and take the model to the board with MakeCode. [Five activities](activities/microbit/README.md) ([PDF](../pdf/en/actividades-microbit.pdf)).
- [CyberPi](cyberpi.md) ([PDF](../pdf/en/cyberpi.pdf)): the same with any combination of sensors, in mBlock. [Four activities](activities/cyberpi/README.md) ([PDF](../pdf/en/actividades-cyberpi.pdf)).
- [Arduino UNO R4 WiFi kit](arduino-kit.md) ([PDF](../pdf/en/kit-arduino.pdf)): with the sensors of the school kit, also away from the computer. [Four activities](activities/kit-arduino/README.md) ([PDF](../pdf/en/actividades-kit-arduino.pdf)).
- [micro:bit V2 kit](microbit-kit.md) ([PDF](../pdf/en/kit-microbit.pdf)): with the modules of the school kit and its outputs. [Five activities](activities/kit-microbit/README.md) ([PDF](../pdf/en/actividades-kit-microbit.pdf)).

## Installing and administering it

- [Installation](installation.md) ([PDF](../pdf/en/instalacion.pdf), with all four documents): which package to choose, requirements, access from outside the school (NAT and HTTPS) and common problems.
  - [Classic installation](installation-classic.md): Apache and systemd.
  - [Installation with Docker](installation-docker.md): Caddy and containers.
  - [Installing on a server already in use](installation-existing-server.md): Apache with other websites, ports in use and MySQL without root.
- [Administration panel](administration.md) ([PDF](../pdf/en/administracion.pdf)): accounts, schools, modules, server, expiry, backups, database and audit log.
- [Several schools on one server](multi-school.md) ([PDF](../pdf/en/multicentro.pdf)): planning and setting up a shared installation.
- [Upgrading to 2.0 and 2.1](upgrading-2.0.md) ([PDF](../pdf/en/actualizar.pdf)).
- [Quick test on Windows](windows-trial.md) ([PDF](../pdf/en/prueba-windows.pdf)): to try the platform on a PC without installing it. Not for classroom use.

## Developing and extending it

- [Technical documentation](technical/) ([PDF](../pdf/en/documentacion-tecnica.pdf)): architecture, queue and guides to create algorithms and exporters.
- [Development guide](development.md) ([PDF](../pdf/en/desarrollo.pdf)): running locally, tests and details of each part.
- [Algorithm modules](modules.md), [built-in algorithms](algorithms.md) and [exporters](exporters.md) ([PDF](../pdf/en/algoritmos-y-modulos.pdf)).
- [Architecture decision records (ADR)](../adr/), in Spanish.
- [Translating the platform](translating.md): reviewing a language, adding another one, and how these documents are translated.

## Earlier versions

The [archive](../historico/README.md) keeps the documentation of the previous main versions as PDF files.
