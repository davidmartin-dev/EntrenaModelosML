# Cola de entrenamientos

Código: `entrenamodelosml/cola.py`. Decisión: [ADR 0001](../adr/0001-cola-de-trabajos-propia.md), una cola propia en la base de datos en vez de Celery o Redis, para no añadir servicios al servidor del centro.

## Trabajos

Cada entrenamiento es una fila de `trabajos` (ver [modelo-datos.md](modelo-datos.md)). Hay dos tipos:

- `entrenar`: el alumnado o el docente pide un modelo.
- `probar_modulo`: el administrador instala un módulo y se prueba con datos sintéticos.

```mermaid
stateDiagram-v2
  [*] --> en_cola
  en_cola --> ejecutando: un trabajador lo reclama
  en_cola --> pausado: pausar
  en_cola --> cancelado: cancelar
  ejecutando --> terminado
  ejecutando --> fallido
  ejecutando --> pausando: pausar
  pausando --> pausado: el módulo guarda su punto de control
  pausado --> en_cola: reanudar
  ejecutando --> cancelando: cancelar
  cancelando --> cancelado
  ejecutando --> en_cola: sin latido 90 s (reinicio)
```

Reglas:

- Un proyecto solo puede tener un trabajo activo: en cola, en marcha o en pausa. Así ningún trabajador puede chocar con otro en el mismo proyecto.
- Para entrenar hacen falta al menos dos clases con 2 ejemplos o más. Las clases con menos se ignoran.
- El orden es `prioridad` (de mayor a menor), luego la fecha de creación. La prueba de un módulo tiene prioridad sobre los entrenamientos.

## Trabajadores

`entrenamodelosml trabajador` arranca un supervisor con N procesos. N sale de `[cola] trabajadores`, del panel o de `ENTRENAMODELOSML_TRABAJADORES`. Cada proceso hace esto:

1. **Recupera los abandonados.** Un trabajo en marcha sin latido desde hace `LATIDO_PERDIDO` (90 s) vuelve a la cola: su trabajador murió o el servidor se reinició. Si tenía punto de control, sigue desde él. Si se estaba pausando o cancelando, queda pausado o cancelado.
2. **Reclama un trabajo** con una actualización condicionada (`UPDATE … WHERE estado = 'en_cola'`). Si la cambian dos a la vez, solo uno ve `rowcount = 1`, y eso vale en SQLite y en MySQL.
3. **Lo ejecuta en un proceso hijo** (`multiprocessing`, `spawn`). El hijo prepara `trabajos/<id>/`: copia la lista de ejemplos, carga el módulo y llama a `entrenar()`.
4. **Supervisa.** Da un latido cada medio segundo y mira si se ha pedido pausar o cancelar. Si el módulo no atiende una cancelación en `espera_cancelacion` segundos, mata el hijo. También lo mata, y el trabajo queda como fallido, si pasa de `max_minutos` o de `max_memoria_mb` (`[cola]` en `config.toml`, 0 = sin límite).
5. **Registra el resultado.** Si sale bien, crea el modelo (`modelos`) y copia la salida a `proyectos/<id>/modelos/<id modelo>/`. Luego actualiza la calibración y borra la carpeta del trabajo. Si falla o se cancela, también la borra.

Los hilos de cada trabajo se reparten: `EMML_HILOS`, `OMP_NUM_THREADS` y similares valen los núcleos entre el número de trabajadores. Así dos entrenamientos a la vez no se pisan. El servicio systemd de los trabajadores lleva `Nice=5` para que la web siga respondiendo.

Cada trabajador anota su latido en `servicios`, y el panel de administración lo enseña.

## Estimación y calibración

El manifiesto de cada módulo trae una fórmula de coste ([../modulos.md](../modulos.md)):

```
fijo + por_ejemplo·n + (por_ejemplo_epoca·n + por_epoca + Σ factor·parámetro)·épocas
```

- La duración estimada es esa fórmula por el **factor de calibración** del módulo (`calibracion`).
- Al terminar cada trabajo, el factor se corrige con una media móvil: `factor ← 0,7·factor + 0,3·(real/estimada)`. Así las estimaciones se ajustan solas al servidor.
- `previsiones()` simula el reparto de los trabajos en cola entre los trabajadores. De ahí salen el puesto de cada uno, su hora de inicio y su hora de fin.
- La web recibe segundos calculados en el servidor, así que no depende del reloj del equipo del alumnado.

## Pausa

Un módulo con `pausable = true` comprueba en cada `control.paso()` si se ha pedido pausar. Si es así, guarda su estado en la carpeta `punto` y devuelve `control.pausado()`.

Al reanudar, el trabajo vuelve a la cola y otro trabajador puede seguirlo desde el punto de control. Usa la misma lista de ejemplos que al empezar, aunque el alumnado haya cambiado los ejemplos mientras tanto. Los módulos con redes de Keras usan para esto `comun/entreno.py`.

## API

| Ruta | Qué hace |
| --- | --- |
| `GET /api/proyectos/{id}/algoritmos` | Algoritmos del tipo del proyecto, con sus parámetros y textos |
| `POST /api/proyectos/{id}/estimar` | Duración y puesto en la cola si se entrenara ahora |
| `POST /api/proyectos/{id}/entrenar` | Encola un entrenamiento |
| `GET /api/trabajos/{id}` | Estado, progreso, mensaje y previsión |
| `POST /api/trabajos/{id}/pausar`, `/reanudar`, `/cancelar` | Control del trabajo |
| `GET /api/cola` | Cola visible para la sesión (la del docente o la de todo el centro) |
