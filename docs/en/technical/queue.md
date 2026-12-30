# Training queue

> English version of [cola.md](../../tecnica/cola.md). If the two differ, the Spanish version is the reference.

Code: `entrenamodelosml/cola.py`. Decision: [ADR 0001](../../adr/0001-cola-de-trabajos-propia.md), a queue of our own in the database instead of Celery or Redis, so as not to add services to the school's server.

## Jobs

Each training is a row in `trabajos` (see [modelo-datos.md](../../tecnica/modelo-datos.md)). There are two kinds:

- `entrenar`: students or the teacher ask for a model.
- `probar_modulo`: the administrator installs a module and it is tested with synthetic data.

```mermaid
stateDiagram-v2
  [*] --> en_cola
  en_cola --> ejecutando: a worker claims it
  en_cola --> pausado: pause
  en_cola --> cancelado: cancel
  ejecutando --> terminado
  ejecutando --> fallido
  ejecutando --> pausando: pause
  pausando --> pausado: the module saves its checkpoint
  pausado --> en_cola: resume
  ejecutando --> cancelando: cancel
  cancelando --> cancelado
  ejecutando --> en_cola: no heartbeat for 90 s (restart)
```

The states are `en_cola` (queued), `ejecutando` (running), `pausando`/`pausado` (pausing/paused), `cancelando`/`cancelado` (cancelling/cancelled), `terminado` (finished) and `fallido` (failed).

Rules:

- A project can only have one active job: queued, running or paused. That way no worker can clash with another on the same project.
- Training needs at least two classes with 2 examples or more. Classes with fewer are ignored.
- The order is `prioridad` (highest first), then the creation date. A module test has priority over trainings.

## Workers

`entrenamodelosml trabajador` starts a supervisor with N processes. N comes from `[cola] trabajadores`, the panel or `ENTRENAMODELOSML_TRABAJADORES`. Each process does this:

1. **Recovers abandoned jobs.** A running job with no heartbeat for `LATIDO_PERDIDO` (90 s) goes back to the queue: its worker died or the server restarted. If it had a checkpoint, it continues from there. If it was being paused or cancelled, it ends up paused or cancelled.
2. **Claims a job** with a conditional update (`UPDATE … WHERE estado = 'en_cola'`). If two change it at once, only one sees `rowcount = 1`, and that holds in SQLite and in MySQL.
3. **Runs it in a child process** (`multiprocessing`, `spawn`). The child prepares `trabajos/<id>/`: it copies the list of examples, loads the module and calls `entrenar()`.
4. **Supervises.** It sends a heartbeat every half second and checks whether a pause or cancellation has been requested. If the module doesn't respond to a cancellation within `espera_cancelacion` seconds, it kills the child. It also kills it, and the job ends as failed, if it goes over `max_minutos` or `max_memoria_mb` (`[cola]` in `config.toml`, 0 = no limit).
5. **Records the result.** If it went well, it creates the model (`modelos`) and copies the output to `proyectos/<id>/modelos/<model id>/`. Then it updates the calibration and deletes the job folder. If it fails or is cancelled, the folder is deleted too.

The threads of each job are shared out: `EMML_HILOS`, `OMP_NUM_THREADS` and similar get the cores divided by the number of workers. That way two simultaneous trainings don't step on each other. The workers' systemd service has `Nice=5` so the website keeps responding.

Each worker records its heartbeat in `servicios`, and the administration panel shows it.

## Estimate and calibration

Each module's manifest has a cost formula ([../modules.md](../modules.md)):

```
fijo + por_ejemplo·n + (por_ejemplo_epoca·n + por_epoca + Σ factor·parameter)·epochs
```

- The estimated duration is that formula times the module's **calibration factor** (`calibracion`).
- When each job finishes, the factor is corrected with a moving average: `factor ← 0.7·factor + 0.3·(actual/estimated)`. That way the estimates adjust themselves to the server.
- `previsiones()` simulates how the queued jobs are shared among the workers. That gives each one's position, its start time and its end time.
- The website receives seconds computed on the server, so it doesn't depend on the clock of the students' computer.

## Pausing

A module with `pausable = true` checks at each `control.paso()` whether a pause has been requested. If so, it saves its state in the `punto` folder and returns `control.pausado()`.

On resuming, the job goes back to the queue and another worker can continue it from the checkpoint. It uses the same list of examples as when it started, even if the students changed the examples in the meantime. Modules with Keras networks use `comun/entreno.py` for this.

## API

| Route | What it does |
| --- | --- |
| `GET /api/proyectos/{id}/algoritmos` | Algorithms for the project's type, with their parameters and texts |
| `POST /api/proyectos/{id}/estimar` | Duration and queue position if it were trained now |
| `POST /api/proyectos/{id}/entrenar` | Queues a training |
| `GET /api/trabajos/{id}` | State, progress, message and forecast |
| `POST /api/trabajos/{id}/pausar`, `/reanudar`, `/cancelar` | Job control (pause, resume, cancel) |
| `GET /api/cola` | Queue visible to the session (the teacher's or the whole school's) |
