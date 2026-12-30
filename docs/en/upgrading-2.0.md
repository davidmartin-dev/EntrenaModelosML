# Upgrading to 2.0 and 2.1

> English version of [actualizar-2.0.md](../actualizar-2.0.md). If the two differ, the Spanish version is the reference.

If you already have 2.1.1, go straight to [From 2.1.1 to 2.1.2](#from-211-to-212). If you have 2.1.0, to [From 2.1.0 to 2.1.2](#from-210-to-212). If you have 2.0, to [From 2.0 to 2.1](#from-20-to-21). The rest of the guide is for those coming from 1.0, who can go to 2.1 in one step.

2.0 installs on top of 1.0 without losing anything: accounts, passwords, groups, projects, examples, models and downloads stay the same. The database upgrades itself. This guide says what changes, how to upgrade and how to go back if needed.

## What 2.0 brings

- **Number projects** (sensors), with four new algorithms: decision tree, random forest, nearest neighbours and small neural network. They come enabled.
- **New downloads:** MicroPython (ESP32 and Raspberry Pi Pico) and tailored C code for the boards, smaller and faster.
- **Several schools** on the same server, with the **head of school** role. With a single school everything stays as in 1.0 (see [multi-school.md](multi-school.md)).
- **Nine languages** in the interface and the downloads: German, French, Italian and Portuguese arrive. The manuals, in Spanish and English.
- **Audit log:** a record of user activity, with filters, for the administration and the heads of school (see [administration.md](administration.md#audit-log)).
- **Servers already in use:** the installer respects the other Apache websites and supports a table prefix (see [installation-existing-server.md](installation-existing-server.md)).
- Optional **experimental modules** ("Understands sentences", "Sound detector for boards", ESP-NN and ESP-DL). They are not installed by themselves: see [administration.md](administration.md#modules).

The full list is in the [CHANGELOG](../../CHANGELOG.md) (in Spanish).

The requirements don't change: the same system, the same memory and the same Python dependencies.

## Before upgrading

1. Tell the teachers: the platform stops for a minute or two. Better outside class hours and with no trainings running (*Dashboard → queue*).
2. Make a backup and keep it off the server. `actualizar.sh` makes another one by itself, but it is worth having one at hand:

   ```bash
   sudo /opt/entrenamodelosml/instalacion/copia.sh exportar /media/usb        # classic installation
   docker compose exec api entrenamodelosml copia crear                       # Docker
   ```

## Upgrading

**Classic installation** (from the folder where you downloaded the code):

```bash
cd EntrenaModelosML
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh
```

**Docker:**

```bash
cd EntrenaModelosML/docker
git fetch --tags && git checkout v2.1.2
docker compose up -d --build
```

On start, the database goes through two migrations:

- 0007 adds the columns for number projects;
- 0008 creates the schools table and puts every account, group and project in a school called **"Centro por defecto"** (default school).

Sign in as administrator and check the version in *Administration → Server* (2.1.2).

## From 2.1.1 to 2.1.2

From the code folder:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # classic installation
docker compose up -d --build              # Docker, from the docker/ folder
```

There are no database migrations, and `config.toml` and the models you have already trained still work. Afterwards:

1. Reload the page in each browser with Ctrl + F5. Otherwise icons may be missing, or a text may show as "recursos.numeros_n", until the browser renews the files.
2. **Only if you use ESP-DL**, upload `espdl-0.2.1.zip` in *Administration → Modules* with the option to replace the installed one ticked, and press the button that installs its packages if you couldn't with 0.2.0. The other modules don't change.

To go back to 2.1.1: `git checkout v2.1.1` and the same upgrade command. The database is the same.

## From 2.1.0 to 2.1.2

**First, check the expiry settings of each school** in *My school → Expiry and quotas* (visible to the head of school). Up to 2.1.0 they were not applied if the expiry of the installation was off, which is the default. From 2.1.1 they are, and within the first minute after upgrading unused projects are archived and **those archived for longer than the days set are deleted for good**. To see the list beforehand, without changing anything:

```bash
sudo -u entrenamodelosml env ENTRENAMODELOSML_CONFIG=/etc/entrenamodelosml/config.toml /opt/entrenamodelosml/venv/bin/entrenamodelosml caducidad --revisar   # classic installation
docker compose exec api entrenamodelosml caducidad --revisar   # Docker, from the docker/ folder
```

If you don't want anything deleted, set the school's days before deletion to 0.

Then, from the code folder:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # classic installation
docker compose up -d --build              # Docker, from the docker/ folder
```

There are no database migrations, `config.toml` still works and only one module needs reinstalling, ESP-DL, if you use it (see the previous section). `actualizar.sh` may install a newer version of FastAPI, so the server needs internet access. Reload the page in each browser with Ctrl + F5.

To go back to 2.1.0: `git checkout v2.1.0` and the same upgrade command. The database is the same, but projects deleted by the expiry only come back with the earlier backup.

## From 2.0 to 2.1

First check the expiry settings of the schools, as explained in the previous section.

The command is the same, from the code folder:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # classic installation
docker compose up -d --build              # Docker, from the docker/ folder
```

There are no database migrations and no changes in `config.toml`, and the models you have already trained still work. Afterwards:

1. Reload the page in each browser with Ctrl + F5 if you can't see the new buttons.
2. To take models to the boards, install the .zip files of the release in *Administration → Modules*, without unzipping them (see [the experimental modules](../../modulos-experimentales/README.md)). Recording data with the boards needs none of them. Install only the ones you will use:

| Board | Modules |
| --- | --- |
| micro:bit V2, no kit | `numeros_microbit` and `microbit_makecode` |
| micro:bit V2, your own words | `audio_palabras` (needs TensorFlow) and `microbit_palabras` |
| CyberPi | `cyberpi_mblock` |
| Arduino UNO R4 WiFi kit | `numeros_kit_arduino` and `kit_arduino` |
| micro:bit V2 kit | `numeros_kit_microbit` and `kit_microbit` |

If you tried any of them before the final release, install the 2.1.2 .zip on top.

To go back to 2.0: `git checkout v2.0.1` and `sudo ./instalacion/actualizar.sh`. The database is the same. First delete the modules from the table that you have installed, because they need 2.1.

## From a pre-release

To go from 2.0.0rc1, rc2 or rc3 to 2.1.2, from the code folder:

```bash
git fetch --tags && git checkout v2.1.2
sudo ./instalacion/actualizar.sh          # classic installation
docker compose up -d --build              # Docker, from the docker/ folder
```

`git pull` doesn't work if the code is on a tag ("You are not currently on a branch"). The data and `config.toml` are kept. There are no new migrations.

`actualizar.sh` doesn't touch Apache. If another website on the server stopped showing when you installed rc1, see the troubleshooting table in [installation-existing-server.md](installation-existing-server.md#common-problems).

## After upgrading

1. **Name the school:** *Administration → Schools*, pencil on "Centro por defecto". Only the administration and the heads of school see the name.
2. If the server will serve **other schools**, create them and give each a head-of-school account (see [multi-school.md](multi-school.md)). Otherwise nothing else is needed: a single school works as in 1.0.
3. Check in *Administration → Modules* that the number algorithms are enabled (they come that way) and, if you like, install experimental modules.
4. 2.0 **records user activity** with the IP address (see [Audit log](administration.md#audit-log)). It is kept for a year; for another period, add `[auditoria]` and `conservar_meses` to `config.toml`. If you had changed the *Terms and privacy* page (`locales/paginas/terminos.*.md`), add the "Activity log" section.
5. Optional: in *My profile*, each teacher can choose one of the new languages.

Models trained with 1.0 can still be tested and downloaded, also in the new languages. They don't need retraining.

## 1.0 backups

A backup made with 1.0 can be restored into an empty 2.0 (`copia.sh restaurar`, or `entrenamodelosml copia restaurar` in Docker). Everything in it goes to the "Centro por defecto". Not the other way round: a 2.0 backup can't be restored into 1.0.

## Going back to 1.0

If something went wrong, go back to 1.0 with the backup from before upgrading. `actualizar.sh` keeps it in `/var/lib/entrenamodelosml/copias` with the date and time of the upgrade. The 2.0 database doesn't work with 1.0, so you have to start with an empty database:

1. Go back to the 1.0 code: `git checkout v1.0.0`.
2. Set the 2.0 database aside:
   - SQLite: stop the services and rename `/var/lib/entrenamodelosml/entrenamodelosml.sqlite` (and the `-wal` and `-shm` files, if there are any);
   - MySQL or MariaDB: create a new empty database and point `config.toml` to it.
3. Install 1.0 on top (`sudo ./instalacion/actualizar.sh --sin-copia`) and restore the earlier backup: `sudo /opt/entrenamodelosml/instalacion/copia.sh restaurar copia-YYYYMMDD-HHMMSS.zip`.

Whatever was done with 2.0 after upgrading (number projects, other schools) is lost when going back.

## How it was tested

With a 1.0.0 installation with data (administration, a teacher, a group, a text project with a trained model), upgraded to 2.0 with SQLite:

- the administration, the teacher and the students sign in with their 1.0 passwords;
- everything is in the "Centro por defecto" and the new algorithms appear enabled;
- the 1.0 model is tested and downloaded for TurboWarp, HTML, Python and MicroPython (in German);
- number projects are created and training works again;
- a 1.0 backup is restored into an empty 2.0, and going back to 1.0 with the earlier backup works.

With MySQL 8.0 and MariaDB 10.11, the database upgrade from 1.0.0 to 2.0.0 was tested with the same data: passwords, "Centro por defecto", the 1.0 model, trainings and number projects.

From 2.0.1 to 2.1.0, with SQLite and the same steps as `actualizar.sh`: the text and number models from 2.0 give the same answers and download as before, the module .zip files install and, going back to 2.0.1, everything still works.

From 2.1.0 to 2.1.1 and back, with `actualizar.sh` and MariaDB on Ubuntu 26.04 and with Docker and SQLite, both without TensorFlow: a text model gives the same answers, training works in each version and the expiry of a school archives and deletes exactly what `caducidad --revisar` listed.

From 2.1.1 to 2.1.2 and back, with MariaDB: with `actualizar.sh` on Ubuntu 26.04 and with the Docker images, both without TensorFlow. The text model gives the same answers and training works in each version.

Not tested: upgrading with a GPU, and with Docker and MySQL.
