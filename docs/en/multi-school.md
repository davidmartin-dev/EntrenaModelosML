# Several schools on one server

> English version of [multicentro.md](../multicentro.md). If the two differ, the Spanish version is the reference.

A guide for the administration that wants to serve **several schools** from a single installation (for example, a server shared by the schools of an area) and for each school's head. The details of each screen are in the [administration panel](administration.md#schools).

With a single school none of this is needed: the platform works as in 1.0 and no school selector appears.

## How it works

- Each school has its own **accounts, groups and projects**. Nobody in one school sees anything of another: not in the dashboard, the lists or the API.
- **Students** sign in as always, with the project name and its password. Two schools can have a project with the same name; they enter the one with that password.
- The **administration** manages the whole installation: the schools, their quotas, the installed modules and exporters, the server and the full backups.
- The **head of school** (role *Head of school*) manages their school: its teachers, its groups and projects, which algorithms and downloads it uses, its expiry and its backups. They don't install anything or change quotas.

| Who | What they see and do |
| --- | --- |
| Administration | Everything: schools, quotas, modules and exporters, server, full backups, database migration, audit log of every school |
| Head of school | Their school: teachers, groups and projects, the school's modules and exporters, expiry, school backups, the school's audit log |
| Teacher | Their groups and projects |
| Students | Their project |

![Schools](../img/guia/en/93-admin-centros.webp)

## Before you start

- **Someone responsible for the server.** The administration has access to the data of every school. Agree in writing who that is, which data is kept and for how long, and review the *Terms and privacy* page (in `locales/paginas/terminos.<language>.md`) so that it names the data controller.
- **Resources.** The training queue is **a single one for all schools**, first come, first served. A 16 GB server without GPU handles one or two groups training at once well. If several schools will use it at the same time of day, raise the workers and the memory (*Administration → Server*, resource profile) and set quotas.
- **Disk space.** Work out each school's space: images and sounds take up much more than texts or numbers. Per-school quotas stop one school from filling everyone's disk.

## Step by step (administration)

1. **Rename the existing school.** *Administration → Schools*: the "Centro por defecto" is yours (or the first one that used the platform).
2. **Create the other schools** in the same tab.
3. **Set each school's quotas** (disk icon): total space and the default quota for its projects.
4. **Create one head-of-school account per school.** *Administration → Accounts and projects*, with role *Head of school* and their school. Send each head their user name and a temporary password through a secure channel, and ask them to change it when they sign in.
5. **Enable the modules and exporters** everyone will use (*Administration → Modules*). Each head can disable in their school the ones they don't want.
6. **Turn on the daily full backup** (*Administration → Backups*). The heads' backups only cover their school and don't replace this one.

## Step by step (head of school)

![The school's accounts and projects](../img/guia/en/81-centro-cuentas.webp)

1. Sign in with your account and change the password (*My profile*).
2. **Add your teachers** in *My school → Accounts and projects*.
3. **Choose the school's algorithms and downloads** in *My school → Modules and exporters*. For example, disable the board downloads if the school has none.
4. **Decide the expiry** in *My school → Expiry and quotas*: how many days without use before projects are archived and deleted. If you set nothing, the server's days apply.
5. **Download a school backup** at the end of each term (*My school → School backups*) and keep it off the server.
6. **See who did what** in *My school → Audit log*: sign-ins, changes, training and downloads in your school, with filters by person, group, activity and dates (see [Audit log](administration.md#audit-log)).

## Common situations

| Situation | What to do |
| --- | --- |
| A teacher moves to another school | The administration moves them with *Change role or school*. Only possible if they have no groups: first, another teacher in the school takes them over or they are archived |
| A school stops using the platform for a while | *Disable* the school: nobody from it can sign in and nothing is deleted. Anyone who tries with the right password is told that the school is disabled |
| A school moves to its own server | The head downloads a school backup; on the new, empty server it is restored with `entrenamodelosml copia restaurar` and an administrator is created with `entrenamodelosml crear-admin`. Then the administration deletes the school from the shared server |
| A school runs out of space | New examples are rejected with the notice "The school's storage is full". The administration raises the quota, or the head deletes old projects |
| The head of school leaves | The administration makes another account *Head of school* and disables the previous one |
| A student can't sign in with a project name that exists in another school | Normal if the password doesn't match: each school has its own projects. Check the name and password with their teacher |
