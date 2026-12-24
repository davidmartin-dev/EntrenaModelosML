# Technical documentation

> English version of [tecnica/README.md](../../tecnica/README.md). If the two differ, the Spanish version is the reference.

For whoever maintains the platform or wants to extend it. To install it, see [../installation.md](../installation.md); to use it, the [teacher manual](../teacher-manual.md).

| Document | Contents |
| --- | --- |
| [architecture.md](architecture.md) | Parts, processes, the flow of a request, security, data folder and configuration |
| [modelo-datos.md](../../tecnica/modelo-datos.md) | Database tables (generated, in Spanish) |
| [api.md](../../tecnica/api.md) and [openapi.json](../../tecnica/openapi.json) | API routes (generated, in Spanish; also at `/api/docs`) |
| [queue.md](queue.md) | Training queue: states, workers, estimate and calibration |
| [../modules.md](../modules.md) | Format of algorithm modules (`manifest.toml`, `modulo.py`, `locales/`) |
| [../algorithms.md](../algorithms.md) | The built-in algorithms and their accuracy |
| [../exporters.md](../exporters.md) | Portable model format and exporter format |
| [create-algorithm.md](create-algorithm.md) | Step-by-step guide: write, test and install an algorithm |
| [create-exporter.md](create-exporter.md) | Step-by-step guide: write, test and install an exporter |
| [../development.md](../development.md) | Running locally, tests and details of each phase |
| [../administration.md](../administration.md) | Administration panel |
| [../translating.md](../translating.md) | Translations: the tool, reviewing a language and adding another |
| [../../adr/](../../adr) | Architecture decision records (ADR 0001 to 0016, in Spanish) |

`api.md`, `openapi.json` and `modelo-datos.md` are generated from the code:

```bash
venv/bin/python docs/tecnica/generar_referencia.py
```
