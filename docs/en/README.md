# EntrenaModelosML documentation (English)

> The Spanish documentation ([../README.md](../README.md)) is the reference. The manuals are available in Spanish and English only; the platform itself is available in nine languages.

## Using the platform

- [Teacher manual](teacher-manual.md): groups, projects, monitoring and tips for the classroom.
- [Quick guide for students](student-guide.md): to hand out or print.
- [Recording data with the micro:bit V2](microbit.md) (experimental): programs for the board and CSV with a “class” column.
- [CyberPi](cyberpi.md) (experimental): record data with any combination of sensors and take the model to the board with mBlock.
- [Arduino UNO R4 WiFi kit](arduino-kit.md) (experimental): record data with the sensors of the school kit, with the cable or away from the computer, and take the model to the board.
- [micro:bit V2 kit](microbit-kit.md) (experimental): record data with the modules of the school kit and the board's sensors.
- [Classroom activities](activities/): four ready-to-use activities (texts, images, sounds and numbers), five more for the [micro:bit V2](activities/microbit/README.md), four for the [CyberPi](activities/cyberpi/README.md), four for the [Arduino kit](activities/kit-arduino/README.md) and five for the [micro:bit kit](activities/kit-microbit/README.md).

## Installing and administering it

- [Installation](installation.md): which package to choose, requirements, access from outside the school (NAT and HTTPS) and common problems.
  - [Classic installation](installation-classic.md): Apache and systemd.
  - [Installation with Docker](installation-docker.md): Caddy and containers.
  - [Installing on a server already in use](installation-existing-server.md): Apache with other websites, ports in use and MySQL without root.
- [Quick test on Windows](../prueba-windows.en.md): to try the platform on a PC without installing it. Not for classroom use.
- [Administration panel](administration.md): accounts, schools, modules, server, expiry, backups, database and audit log.
- [Several schools on one server](multi-school.md): planning and setting up a shared installation.
- [Upgrading from 1.0 to 2.0](upgrading-2.0.md).

## Developing and extending it

- [Technical documentation](technical/): architecture, queue and guides to create algorithms and exporters.
- [Development guide](development.md): running locally, tests and details of each part.
- [Algorithm modules](modules.md), [built-in algorithms](algorithms.md) and [exporters](exporters.md).
- [Architecture decision records (ADR)](../adr/), in Spanish.

## Languages

- [Translating the platform](translating.md): reviewing a language, adding another one and the `herramientas/traducir.py` tool.
