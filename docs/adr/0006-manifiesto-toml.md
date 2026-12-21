# ADR 0006: Manifiesto de los módulos en TOML

- Estado: aceptada (fase 3)
- Fecha: 2026-12-21

## Contexto
El plan describía el manifiesto de cada módulo de algoritmos en YAML. El manifiesto lo escriben personas (docentes o colaboradores que aportan módulos) y lo lee el servidor al arrancar y al instalar.

## Decisión
El manifiesto es `manifest.toml`. Python lo lee con `tomllib` de la biblioteca estándar (3.11+). `config.toml` ya usa el mismo formato.

## Consecuencias
- Ninguna dependencia nueva: YAML necesitaría PyYAML, y su carga segura exige cuidado (`safe_load`).
- TOML no tiene las ambigüedades de YAML (`no` → `false`, números que se convierten en fechas, sangrías).
- Las tablas en línea (`nombre = { es = "...", en = "..." }`) hacen cómodos los textos traducidos.
- El formato está en `docs/modulos.md`; la validación, en `entrenamodelosml/modulos/__init__.py` (`leer_manifiesto`).
