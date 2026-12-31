# Visual guide

> English version of [guia-visual.md](../guia-visual.md). If the two differ, the Spanish version is the reference.

Every screen of EntrenaModelosML, in the order they are used and grouped by who can see them. Each screenshot has a short comment; the details are in the [teacher manual](teacher-manual.md), the [student guide](student-guide.md) and the [administration panel](administration.md).

## Who sees each part

| Part | Students | Teacher | Head | Administration |
| --- | :-: | :-: | :-: | :-: |
| [1. Screens before signing in](#1-screens-before-signing-in) | ✓ | ✓ | ✓ | ✓ |
| [2. The project: data, model, tests and downloads](#2-the-project) | ✓ (their own) | ✓ (those of their groups) | ✓ (those of their school) | ✓ (all) |
| [3. Teacher: dashboard, groups and projects](#3-teacher) | | ✓ | ✓ | ✓ |
| [4. Head: My school](#4-head) | | | ✓ | ✓ (from *Schools*) |
| [5. Administration](#5-administration) | | | | ✓ |

Students enter with the name and password of their project, with no account or email. Everyone else signs in with a user name and password from **Teacher sign-in**.

The schools, people and projects in the screenshots are made up. The class names (“margarita”, “andando”...) are written by each project, so they do not change with the language.

## 1. Screens before signing in

### Home page

On the left, you enter an existing project. On the right, you create a new one with the code given by the teacher; the administrator can remove that form. The **Teacher sign-in** link is below.

![Home page](../img/guia/en/01-portada.webp)

### Creating a project with the group code

The code links the project to the teacher's group. You choose what it will recognise (texts, images, sounds or numbers), and that cannot be changed later. Write down the name and the password: without them you cannot get back in.

![Creating a new project](../img/guia/en/05-crear-proyecto.webp)

### Footer: language, theme and colours

It is on every screen. What you choose here is saved only in that browser and takes precedence over the teacher's profile.

![Footer](../img/guia/en/02-pie.webp)

This is the **Colourful** style, where each step has its own colour, with the light theme and with the dark one:

![Colour style with the light theme](../img/guia/en/06-estilo-color.webp)

![Colour style with the dark theme](../img/guia/en/07-estilo-oscuro.webp)

### About and Terms of use

![About EntrenaModelosML](../img/guia/en/03-acerca.webp)

The terms say what is stored, where and for how long. They are worth reading in class before starting.

![Terms of use and privacy](../img/guia/en/04-terminos.webp)

## 2. The project

This is what students see in their project. The teacher, the head and the administration see the same when they open it. The four steps are always at the top and you can go back and forth between them.

### The teacher's instructions

They appear by themselves the first time you enter. Later, open them with the **Instructions** button.

![Project instructions](../img/guia/en/10-instrucciones.webp)

### Step 1. Data

#### Images

The classes are on the left, with their number of examples. On the right, the examples of the chosen class. At the top, the space used and the buttons to import a .zip, export the project and open the bin. The yellow strip gives advice depending on the data.

![Classes and image examples](../img/guia/en/11-datos-imagen.webp)

Ticking examples enables the buttons to move them to another class or send them to the bin. They can also be dragged to another class.

![Examples ticked to move or throw away](../img/guia/en/12-seleccionar-mover.webp)

**Camera** opens this window. **Take photo** takes one; **Burst** takes four per second while held down.

![Taking photos with the camera](../img/guia/en/13-camara.webp)

#### Sounds

Each example lasts one second and can be played with its ▶ button. A long recording is cut into one-second pieces or, if the box is ticked, into one per word.

![Classes and sound examples](../img/guia/en/14-datos-sonido.webp)

![Recording with the microphone](../img/guia/en/15-microfono.webp)

#### Texts

Type or paste one sentence per line, or upload a .txt or .csv file. Repeated sentences are discarded.

![Classes and text examples](../img/guia/en/16-datos-texto.webp)

#### Numbers (sensors)

Each example is a row of measurements. The first row sets how many columns there are. The column names are changed with the pencil.

![Classes and rows of numbers](../img/guia/en/17-datos-numeros.webp)

![Column names](../img/guia/en/18-columnas.webp)

### Capturing data with boards

Number projects have four more buttons, one per board: **micro:bit V2**, **CyberPi**, **Arduino kit** and **micro:bit kit**. They are all experimental. The path is always the same:

1. Create the classes in the project.
2. Choose the sensors and download the program for the board.
3. The board measures one row per second and gives it the class you choose.
4. Save a CSV file and upload it with **Import**. Each row goes to its class by itself.

![Board buttons in a number project](../img/guia/en/20-botones-placas.webp)

**micro:bit V2.** With a single board, the rows are stored in its memory. Below the sensors you can see which columns each row will have. More in [micro:bit V2](microbit.md).

![Recording with one micro:bit](../img/guia/en/21-microbit-una-placa.webp)

With two boards, one measures and sends by radio and the other, connected to the computer, stores. This way buttons A and B can also be used as data. Each pair in the class needs a different radio group.

![Recording with two micro:bit boards by radio](../img/guia/en/22-microbit-dos-placas.webp)

**CyberPi.** Works with any combination of the board's sensors, mBuild modules, camera and mBot2. If there are several identical modules, say how many. More in [CyberPi](cyberpi.md).

![Recording with CyberPi](../img/guia/en/23-cyberpi.webp)

**Arduino UNO R4 WiFi kit.** Next to each sensor you can read which port it goes in. The download includes the program, the reader and a page with the connections. More in [Arduino kit](arduino-kit.md).

![Recording with the Arduino kit](../img/guia/en/24-kit-arduino.webp)

**micro:bit kit.** Mixes the kit's modules with the board's own sensors and assigns the pins. More in [micro:bit kit](microbit-kit.md).

![Recording with the micro:bit kit](../img/guia/en/26-kit-microbit.webp)

The **conexiones.html** page included in the kits' download says where each module is connected and which steps to follow:

![Kit connections](../img/guia/en/27-conexiones.webp)

And **lector.html** receives the rows through the USB cable, draws the measurements live and saves the CSV. Open it with Chrome or Edge. In this screenshot, the board is simulated.

![Board data reader](../img/guia/en/25-lector-placa.webp)

### Bin

What you throw away is no longer used for training, but it is not deleted: it can be restored to its class. **Delete permanently** and emptying the bin cannot be undone. The bin also takes up project space.

![Project bin](../img/guia/en/19-papelera.webp)

### Step 2. Build model

On the left, the data that will be used. In the middle, the algorithms for that type of data, with their level: *Beginner* or *Advanced*. Below the form you can read how long it will take and when it will start. The models already trained are at the end of the page.

![Build model](../img/guia/en/30-generar-modelo.webp)

**How does it learn?** opens inside the chosen algorithm and explains it in two sentences:

![How does it learn?, open](../img/guia/en/31-como-aprende.webp)

**Learn more...** opens the full explanation, with advice on when to use it:

![The “Learn more...” window](../img/guia/en/32-saber-mas.webp)

**Show advanced options** adds the algorithm's parameters. Each one has its explanation. **Default values** goes back to the recommended ones.

![Advanced options of a convolutional network](../img/guia/en/33-opciones-avanzadas.webp)

#### While training

You can close the page: training carries on in the server. The two buttons are pause and cancel.

![Training](../img/guia/en/34-entrenando.webp)

![Training paused](../img/guia/en/35-en-pausa.webp)

#### Project models

Each training creates a new model and does not delete the previous ones. The icons in each row are: view the model card, test, download, rename and delete.

![Project models](../img/guia/en/36-modelos.webp)

**Recent trainings** also keeps those that were cancelled or failed.

![Recent trainings](../img/guia/en/37-historial.webp)

### The model card

The hits are measured with examples the model did not see while learning. In the confusion matrix, each row is the real class and each column, the answer: the mistakes are off the diagonal. At the end there is a box for notes.

![Card of an image model](../img/guia/en/40-ficha-modelo.webp)

#### How the model decides

The drawings change with the algorithm. For number models they appear by themselves; for the others, press **Draw the model**. They can all be downloaded as SVG to use in a report.

**Tree.** Each box is a question about a measurement. Choosing a row highlights its path and explains each step.

![Decision tree with the path of a row](../img/guia/en/41-ficha-arbol.webp)

**Importance of each column.** How much the model used each measurement. A column with 0 % was no use to it.

![Importance of each column](../img/guia/en/49-importancia-columnas.webp)

**Forest.** Many small trees that vote. Click one to see it large.

![Random forest](../img/guia/en/42-ficha-bosque.webp)

**Neural network.** Thick lines weigh more and dashed ones subtract. **More detail** shows the full sum of one neuron, for older students.

![Neural network with the sum of one neuron](../img/guia/en/43-red-neuronal.webp)

**Zone map.** The colour says what the model would answer at each point. Near a border, a small change alters the answer. You choose the two measurements to cross.

![Zone map of a tree](../img/guia/en/44-mapa-zonas.webp)

For the neighbours model, the map also shows the rows most similar to the one being tested:

![Zone map of the nearest neighbours](../img/guia/en/45-vecinos.webp)

**Words.** Those that push most towards each class. If one appears that should not matter, varied examples are missing.

![Most important words of each class](../img/guia/en/46-palabras.webp)

**Average sound.** The average of the recordings of each class. The more different the drawings, the easier it is for the model.

![Average sound of each class](../img/guia/en/47-sonido-medio.webp)

**How it is built.** Available for every model: what goes in, which numbers it becomes, how it decides and what it answers. If there is a network, it shows its layers.

![How an image model is built](../img/guia/en/48-como-esta-hecho.webp)

### Step 3. Tests

Test with new examples, which are not saved in the project.

![Testing with sentences](../img/guia/en/50-pruebas-texto.webp)

![Testing with a photo](../img/guia/en/51-pruebas-imagen.webp)

With the camera you can test photo by photo or **live**:

![Testing with the camera live](../img/guia/en/52-camara-en-vivo.webp)

![Testing with sounds](../img/guia/en/53-pruebas-sonido.webp)

In number projects, a CSV with the “clase” column gives the hits of each class and, below, the rows it gets wrong:

![Testing with a CSV file](../img/guia/en/57-pruebas-csv.webp)

#### Comparing two models

Both receive the same thing. In this example they disagree: one sees a sunflower and the other, a daisy. It is a good moment to ask why.

![Comparing two models](../img/guia/en/54-comparar-modelos.webp)

#### Why?

The **Why?** button on each result shows what weighed in the answer: the words of a sentence, the parts of a photo, the moments of a sound or the path of a row.

![Why?, with a sentence](../img/guia/en/55-porque-texto.webp)

![Why?, with a photo](../img/guia/en/56-porque-imagen.webp)

### Step 4. Downloads

Choose the model and a card appears for each place it can be taken to. Only those that support that algorithm are shown.

![Downloads of a text model](../img/guia/en/60-descargas.webp)

**Instructions** explains how to use each download:

![Instructions for TurboWarp](../img/guia/en/61-descargas-instrucciones.webp)

The downloads for the classroom boards appear when the model is trained with that board's algorithm:

![Downloads of a model for the Arduino kit](../img/guia/en/62-descargas-placas.webp)

With the model on the board, its page says which class it recognises at each moment. In this screenshot, the board is simulated.

![Page showing what the board recognises](../img/guia/en/65-placa-reconoce.webp)

![Download for micro:bit V2](../img/guia/en/64-descarga-microbit.webp)

The **web page** is a single file that opens with a double click and works without internet:

![Downloaded web page](../img/guia/en/63-pagina-html.webp)

## 3. Teacher

### Signing in

Accounts are created by the administration or the head. If there is a new version of the platform, this page says so.

![Teacher sign-in](../img/guia/en/70-acceso-docentes.webp)

### Dashboard

This is the main panel. At the top, the training queue, with buttons to pause and cancel. Below, how many projects are open, the recent activity, those not used for two weeks and those that take up most space. It updates by itself.

![The teacher's dashboard](../img/guia/en/78-panel-docente.webp)

### My groups

Choosing a group shows its projects. Next to the **code** there are two buttons: change it for another one and close the group to new projects. The crossed-out project is archived.

![My groups](../img/guia/en/71-mis-grupos.webp)

![New project with instructions](../img/guia/en/72-nuevo-proyecto.webp)

A .zip with one folder per class, or one exported from another project, becomes a new project:

![Importing a project from a .zip](../img/guia/en/73-importar-proyecto.webp)

The icons in each row open windows like these:

![Viewing and editing the instructions](../img/guia/en/74-editar-instrucciones.webp)

![Moving a project to another group](../img/guia/en/75-mover-proyecto.webp)

![Changing a project's quota](../img/guia/en/76-cuota-proyecto.webp)

### My profile

The language and style chosen here are also used in the projects of their groups.

![My profile](../img/guia/en/77-perfil.webp)

### A project opened by the teacher

It is the same as the students', with the **My groups** link to go back.

![A project seen by the teacher](../img/guia/en/79-proyecto-docente.webp)

## 4. Head

The head's account manages one school. It has everything the teacher has, but with the groups and projects of the whole school, plus **My school**.

### The school's dashboard

![The head's dashboard](../img/guia/en/80-direccion-panel.webp)

### My school: accounts and projects

Here teachers' accounts are created, their passwords changed and accounts deactivated.

![The school's accounts and projects](../img/guia/en/81-centro-cuentas.webp)

### My school: modules and exporters

What is disabled disappears from the school's projects. Installing or removing modules is up to the administration.

![The school's modules and exporters](../img/guia/en/82-centro-modulos.webp)

### My school: expiry and quotas

![The school's expiry and quotas](../img/guia/en/83-centro-caducidad.webp)

### My school: backups

![School backups](../img/guia/en/84-centro-copias.webp)

### My school: audit log

Who did what and when, only in their school.

![The school's audit log](../img/guia/en/85-centro-auditoria.webp)

## 5. Administration

### First start

It is only seen once, when opening the newly installed platform.

![Creating the administration account](../img/guia/en/90-instalacion.webp)

### Dashboard of the whole installation

It adds the failed sign-ins and the server's disk. With more than one school, the selector at the top shows all of them or one.

![The administration's dashboard](../img/guia/en/91-admin-panel.webp)

### Accounts and projects

![Accounts and projects of the whole installation](../img/guia/en/92-admin-cuentas.webp)

### Schools

From here you enter the view of each school, the same one its head sees. With a single school, the platform shows no selector.

![Schools](../img/guia/en/93-admin-centros.webp)

![Quotas of a school](../img/guia/en/94-admin-cuotas.webp)

### Modules

Algorithms and exporters are installed by uploading a .zip. An algorithm is tested before being enabled.

![Installing modules and list of algorithms](../img/guia/en/95-admin-modulos.webp)

If one is missing Python packages, it says so in orange and offers a button to install them:

![Exporters](../img/guia/en/96-admin-exportadores.webp)

### Server

Processor, memory and disk use, running workers and resource profile. The number of workers takes effect when the service restarts.

![Server status and resource profile](../img/guia/en/97-admin-servidor.webp)

### Expiry

It is off by default. **See which projects are affected** shows the list before saving.

![Project expiry](../img/guia/en/98-admin-caducidad.webp)

### Backups

They are restored from the server's console, with the command shown at the end.

![Backups](../img/guia/en/99-admin-copias.webp)

### Database

![Migrating to MySQL or MariaDB](../img/guia/en/100-admin-bd.webp)

### Audit log

With filters by profile, user, school, group, module, activity and dates.

![Audit log of the whole installation](../img/guia/en/101-admin-auditoria.webp)

---

Screenshots taken with version 2.1.2 and sample data. The flower photos are from “flower_photos” (TensorFlow), under the [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) licence; those in the tests are by [Manu](https://www.flickr.com/photos/seven_of9/5994586159/) and [Audrey](https://www.flickr.com/photos/audreyjm529/175638423/). The authors of the others are in the `CREDITOS.txt` file of the sample set. The sounds are from “Speech Commands” (Google, CC BY 4.0).
