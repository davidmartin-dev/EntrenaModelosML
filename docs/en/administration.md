# Administration panel

> English version of [administracion.md](../administracion.md). If the two differ, the Spanish version is the reference.

Only accounts with the administrator role see it, under *Administration*. It is organised in tabs. The head of each school has their own view, *My school* (see below). Every screen is also in the [visual guide](visual-guide.md#5-administration).

Every table can be sorted by clicking a column heading; another click reverses the order. The order, the search and the page are remembered until you sign out.

## Accounts and projects

Teachers, heads and administrators with their resources (texts, images, sounds, space), creating accounts, resetting passwords, activating and deactivating, and the list of all projects. With more than one school, the *School* column appears and, when creating an account, the school selector. The *Change the role or the school* button appoints heads or moves an account to another school (only if it has no groups).

![Accounts and projects](../img/guia/en/92-admin-cuentas.webp)

## Schools

One installation can serve several schools (ADR 0015). Each school has its own accounts, groups and projects and sees nothing of the others. After installation there is a single school, the "Centro por defecto" ("default school"; rename it), and everything works as in 1.0: while there is only one school, no selector appears.

![Schools](../img/guia/en/93-admin-centros.webp)

- **Create, rename, activate or deactivate and delete** schools. Deactivating a school stops its teachers, its head and its students from signing in, without deleting anything. Only an empty school can be deleted.
- **Quotas** (disk icon): total space for the school (0 = no limit) and default quota for its projects (empty = the server's). When the school's space is full, new examples are rejected with the message "The school's space is full".
- **Manage** (building icon) opens the school's view, the same one its head sees.
- In the **Dashboard**, the *School* selector shows the whole installation or one school.

### What belongs to each school and what to the whole installation

| Whole installation (administration) | Each school |
| --- | --- |
| Installing and removing modules and exporters, and their dependencies | Enabling or disabling them in the school (head) |
| Workers, resource profile, maximum epochs | School quotas (set by the administration) |
| Default expiry | The school's own expiry (head) |
| Daily backups of everything, restore, database migration | School backups, to download (head) |

## My school (head)

Accounts with the *Head* role see *My school* in the menu, with five tabs:

- **Accounts and projects**: the school's teachers (create, reset password, activate and deactivate) and all the school's projects. The head doesn't appoint administrators or other heads.
- **Modules and exporters**: those the administration has enabled on the server. The ones disabled here disappear from the *Build model* step or the *Downloads* step in the school's projects. What the administration hasn't enabled can't be enabled here.
- **Expiry and quotas**: the school's own days for archiving and deleting unused projects (otherwise, the server's apply), with the list of affected projects; and the space used compared with the quota.
- **School backups**: a backup with only the school's accounts, groups, projects, examples and models. The last 5 are kept. It is restored with the same command as the other backups, on an empty installation (for example, to move the school to its own server); afterwards an administrator is created with `entrenamodelosml crear-admin`. It doesn't include administrator passwords.
- **Audit log**: the school's activity, with the same filters as the administration (see [Audit log](#audit-log)).

The head's **Dashboard** summarises their school: accounts, groups, projects, used space and the training queue of its projects. The head also sees and manages the groups and projects of all the teachers in the school.

![The school's modules and exporters](../img/guia/en/82-centro-modulos.webp)

## Modules

![Installing modules and list of algorithms](../img/guia/en/95-admin-modulos.webp)

- **Install a module or an exporter**: upload a .zip with the module's folder (or its files at the root). If it has `modulo.py` it is an algorithm; if it has `exportador.py`, an exporter. It is checked before copying: nothing outside its folder, 50 MB and 2000 files at most, a valid manifest and an `id` different from the built-in ones. To replace an installed version, tick *Replace if already installed*.
- An **algorithm** stays disabled and its test is queued with synthetic data of each type (it trains, predicts and, if it has targets, checks the portable model). If it passes, it is enabled by itself (unless `habilitar_al_instalar = false`); if it fails, it stays disabled with the reason.
- If it is missing Python packages, its row offers to install them with `pip` in the server's environment (the same as the workers') and then tests it. Only package names with a version are accepted (`scikit-learn>=1.3`); of pip's options, only the PyTorch index without CUDA (`pip_indice`) and `--ignore-requires-python` (`pip_ignorar_version_python`). It can be turned off with `[modulos] instalar_dependencias = false`. The manifest can give `paquetes_pip` when the name for pip doesn't match the import name (`dependencias = ["sklearn"]`, `paquetes_pip = ["scikit-learn"]`).
- **Disabling** an algorithm removes it from the students' list. **Removing** (only installed ones) deletes its folder; models already trained are kept, but can't be tested or downloaded until it is reinstalled.
- **Exporters**: they can be disabled (the target is served by another exporter or disappears from *Downloads*) and installed ones can be removed. If one is missing Python packages, its targets don't appear until they are installed with the button in its row (the dialog says how much disk they will take).
- **Experimental modules** (2.0): "Understands sentences", "Sound detector for boards", ESP-NN and ESP-DL don't come with the platform. Download their .zip from the repository's *releases* (or build it with `python modulos-experimentales/empaquetar.py`) and upload it here. They carry the "Experimental" label in the panel, when choosing an algorithm and in the downloads. ESP-DL needs PyTorch (version without CUDA, about 1.2 GB); "Understands sentences" downloads its sentence model (433 MB) the first time it is used. See `modulos-experimentales/README.md`.
- The example module `ejemplos/modulos/texto_centroide` is packaged with `python ejemplos/modulos/empaquetar.py` and is useful for trying all this.

A module is code the server runs: install only trusted modules.

## Server

![Server status and resource profile](../img/guia/en/97-admin-servidor.webp)

Processor, memory, data disk, queue and live workers (each worker sends a signal every 10 s; after a minute without a signal it is no longer counted). It updates every 5 seconds.

**Resource profile**: small, medium or large, with the recommended one according to cores and memory.

| Profile | Maximum epochs | Quota per project | Inputs per test |
|---|---|---|---|
| Small (less than 8 GB or 4 threads) | 100 | 200 MB | 10 |
| Medium | 200 | 500 MB | 20 |
| Large (32 GB and 12 threads or more) | no limit | 1000 MB | 30 |

The recommended workers are half the threads, with 4 GB per worker and 8 at most. All the values can be changed by hand (*Custom* profile). The maximum epochs limit each algorithm's epochs parameter (`coste.parametro_epocas` in the manifest). The number of workers is applied when the service restarts; the rest, immediately.

**Limits per training run**: in the `[cola]` section of `config.toml`, `max_minutos` and `max_memoria_mb` cap the time and memory of each training run (0, the initial value, means no limit). A run that goes over is stopped and marked as failed, with the reason shown. Pauses do not count. A neural network needs about 1000 MB, so do not set less than 2000. They are applied when the workers' service restarts.

The panel settings are saved in the database (`ajustes` table) and **take precedence over config.toml**. config.toml keeps the initial values.

**New version:** once a day the server asks GitHub which is the latest published version. If it is newer than the installed one, the teachers' sign-in page says so, with a link to the changes. Test versions do not count and no data is sent. Without internet access there is no notice. To turn it off, set `avisar_versiones = false` in `[general]` in config.toml and restart the service.

## Expiry

![Project expiry](../img/guia/en/98-admin-caducidad.webp)

For data protection (GDPR): archive projects after N days without anyone entering and delete them for good after M days archived. 0 turns off each step; it comes turned off. *See which projects it affects* shows the list before saving. It is checked every hour while the server is running; *Apply now* does it at once. Projects with a training running or queued are not touched. From the console: `entrenamodelosml caducidad --revisar` and `entrenamodelosml caducidad`. The days in this tab are the server's: schools that set their own in *My school* use theirs.

## Backups

![Backups](../img/guia/en/99-admin-copias.webp)

A backup is a .zip in `<data>/copias/` with the database (a logical copy, table by table, valid for SQLite and MySQL) and the files of the projects and of the installed modules and exporters. It doesn't include caches, pretrained networks, logs or temporary files.

- From the panel: create (with a progress bar), download and delete. Optional daily backup at the chosen time, keeping the last N.
- From the console: `entrenamodelosml copia crear`, `copia listar`.
- **Restoring** only from the console, with the service stopped: `entrenamodelosml copia restaurar copia-YYYYMMDD-HHMMSS.zip`. It must be an empty installation (or `--forzar`, which deletes what is there). A backup from an earlier version is restored on a new installation: the schema is updated before loading the rows.

## Database

![Migrating to MySQL or MariaDB](../img/guia/en/100-admin-bd.webp)

With SQLite, the panel lets you migrate to MySQL or MariaDB:

1. Create an empty database and a user:
   ```sql
   CREATE DATABASE entrenamodelosml CHARACTER SET utf8mb4;
   CREATE USER 'emml'@'localhost' IDENTIFIED BY 'a-password';
   GRANT ALL ON entrenamodelosml.* TO 'emml'@'localhost';
   ```
2. In *Database*, type the details and click *Test the connection* and then *Migrate*. The schema is created, all the tables are copied and it checks that no row is missing. SQLite is not touched.
   If the database is shared with other applications, enter a table prefix (for example, `ml_`): see [MySQL without root](installation-existing-server.md#case-4-mysql-without-root-with-a-database-already-created).
3. Put the lines shown by the panel in `[base_datos]` in config.toml and restart the service.

Do it when there are no classes: whatever changes during the copy doesn't go to MySQL. From the console: `entrenamodelosml migrar-bd "mysql+pymysql://emml:a-password@localhost/entrenamodelosml?charset=utf8mb4"` (with `--prefijo ml_` if needed).

## Audit log

![Audit log of the whole installation](../img/guia/en/101-admin-auditoria.webp)

What each user has done, when and from which IP address. The administration sees the whole installation; the head of a school, in *My school → Audit log*, only their school.

### Searching

The most recent records that match **all** the filters are shown. With no filters, the latest ones.

| Filter | What it searches |
| --- | --- |
| Profile | Administrator, head of school, teacher, students, system (automatic tasks and console) or unknown (someone who never signed in) |
| User | Part of the user name, ignoring case and accents. Students have no account: their "user" is the name of the project |
| School | One of them, or *None (whole server)* for what belongs to no school. Administration only |
| Group | Part of the group's name |
| Module | Part of the name or the `id` of the algorithm or exporter |
| Activity | A specific event (*Model deleted*) or a whole category (*Training and models (all)*) |
| From, To | Both days included, in your computer's time |
| Maximum records | 10, 20, 50, 100, 200, 500 or 1000. If there are more, it says so above the table |

The column headings sort the records shown. The filters are remembered until you sign out. What was attempted but not carried out appears in red as *Not done*, with the reason.

### What is recorded

| Category | Events |
| --- | --- |
| Sign-ins | Sign-ins, failed sign-ins, sign-outs, password and profile changes, access not allowed |
| Accounts, schools and groups | Creating, changing and deleting |
| Projects | Creating, opening (teachers, heads and administrators), changing, archiving, restoring, deleting and exporting |
| Classes and examples | Creating, changing and deleting classes; adding, moving, binning, restoring and deleting examples, with the number of examples |
| Training and models | Requesting, pausing, resuming, cancelling and how each training ends; changing, deleting, testing and downloading models |
| Modules and exporters | Installing, removing, enabling, disabling and checking; installing their packages |
| Server and backups | Settings, expiry, backups and database migration |

- Passwords, the content of the examples and what is tested are **not stored**. For a change, the log says which field changed, not its value.
- Viewing lists and details is not recorded. Consecutive tests of the same model are grouped (one per minute), and so are repeated openings of a project (one every 10 minutes).
- Heads also see what the administration does in their school. A failed sign-in with a project name that exists in several schools can't be attributed to any of them: only the administration sees it.
- A record keeps the names used at the time, even if the account or the group no longer exists.

### The files

The records are text files in `<data>/registros/`, one per month: `auditoria-YYYY-MM.log`. Each line is one event in JSON, with the time in UTC, so any tool can read them:

```bash
grep '"tipo":"sesion_fallida"' /var/lib/entrenamodelosml/registros/auditoria-2026-12.log
jq -r 'select(.usuario=="ana") | [.momento,.tipo,.proyecto] | @tsv' auditoria-2026-12.log
```

They can't be changed or deleted from the panel. 12 full months are kept besides the current one; this is changed in `config.toml` and takes effect after a restart:

```toml
[auditoria]
conservar_meses = 12   # 0 = forever
```

They contain user names and IP addresses, which are personal data: don't keep them longer than needed, and say so on the *Terms and privacy* page (it already has a section; if you change the period, change it there too). Backups don't include them: to keep them separately, copy the files. The audit log starts when 2.0 is installed (2.0.0rc3, if you used the pre-releases); there are no earlier records.
