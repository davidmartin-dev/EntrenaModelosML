# EntrenaModelosML

Plataforma web libre para que el alumnado entrene modelos de aprendizaje automático (texto, imagen y audio) en un servidor del centro y los use en ESP32, Arduino, TurboWarp y App Inventor.

Estado: fase 8 (empaquetado: instalador clásico con Apache y systemd, y paquete Docker con Caddy). Instalación: [docs/instalacion.md](docs/instalacion.md). Más documentación: [docs/desarrollo.md](docs/desarrollo.md), [docs/administracion.md](docs/administracion.md), [docs/modulos.md](docs/modulos.md), [docs/exportadores.md](docs/exportadores.md) y [docs/adr](docs/adr).

Licencia: MIT.

## Instalación rápida

```bash
git clone https://github.com/davidmartin-dev/EntrenaModelosML.git && cd EntrenaModelosML
sudo ./instalacion/instalar.sh                         # Debian/Ubuntu con Apache y systemd
# o con Docker:
cd docker && cp .env.ejemplo .env && docker compose up -d --build
```
