# Teacher manual

> English version of [manual-docente.md](../manual-docente.md). If the two differ, the Spanish version is the reference. The screenshots show the Spanish interface; the buttons are in the same place in every language.

EntrenaModelosML lets your students teach a computer to recognise texts, images or sounds. It works in four steps:

1. Collect examples of each **class**: "cat" and "dog", "greeting" and "goodbye", "yes" and "no"...
2. **Train** a model with them.
3. **Test** it with new examples.
4. **Take it away** to TurboWarp, App Inventor, an ESP32 or Arduino board, Python or a web page.

Everything happens on the school's server: your students' photos and voices never leave it.

This manual explains what a teacher can do. For students there is a [short guide](student-guide.md) you can hand out, and [activities/](activities/) has three ready-made classroom activities.

## Contents

1. [Signing in](#1-signing-in)
2. [Groups and projects](#2-groups-and-projects)
3. [What students do](#3-what-students-do)
4. [Following the class's work](#4-following-the-classs-work)
5. [Classroom tips](#5-classroom-tips)
6. [Frequently asked questions](#6-frequently-asked-questions)

---

## 1. Signing in

Open in your browser the address given to you by whoever manages the platform, for example `https://aula-ml.local`. On the home page, students enter their project. You click **Teacher sign-in** at the bottom and sign in with your user name and password: your account is created by whoever manages the platform.

![Home page](../img/manual/01-portada.png)

![Teacher sign-in](../img/manual/02-acceso-docente.png)

- The first time, change your password with **Change my password**.
- After 5 failed attempts in 10 minutes, the account is locked for a while.
- The language (Spanish, Catalan, Basque, Galician, English, German, French, Italian or Portuguese), the theme (light, dark or same as the system) and the colours (monochrome or colour) are changed at the bottom right. What you choose there is saved only in that browser.
- With **My profile** you choose the default language and style for your sessions and for the students in your groups (if someone chooses another one in the footer, theirs is used).
- The footer also has "About EntrenaModelosML" and the "Terms of use and privacy", which are worth reading with the class.

![“Colour” style: each project step has its own colour](../img/manual/24-estilo-color.png)

## 2. Groups and projects

### Groups

A group is a class: "Year 8 B", "Robotics Year 10"... Create it by typing its name in **Groups** and clicking **+**. When you choose a group you will see its projects and its **code**.

![Groups and projects](../img/manual/03-grupos-y-proyectos.png)

- **The group code** (for example `3UGJRG`) lets students create their own projects from the home page (*Create a new project*). If it spreads outside the class, generate another one with the arrows button: the old one stops working.
- **Closing the group**: the button next to it stops the code from creating projects, for example once everyone has one. The existing projects keep working and the group can be opened again.
- If you prefer to create all the projects yourself, don't give out the code. Whoever manages the platform can even remove that form from the home page.

### Projects

Each project has a **name**, a **type** (texts, images or sounds) and a **password** of at least 8 characters. Students enter with the name and password, with no personal account or email address.

- **One project per person** if each student makes their own.
- **One project per team** if they work in groups: they all enter with the same password at the same time and see each other's changes.

To create a project, fill in **New project** and click the create button. The **instructions** are optional. They are written in Markdown (headings with `##`, lists with `1.` or `-`, **bold** with `**`) and the **Preview** tab shows how they will look. Students see them in a window when they enter and later with the **Instructions** button.

![New project with instructions](../img/manual/04-nuevo-proyecto.png)

Buttons for each project in the list. Hovering the mouse over an icon shows its name:

| Icon | What it does |
| --- | --- |
| Folder | Opens the project: you see and do the same as the students |
| Document | View or write the instructions |
| Pencil | Change the name |
| Key | Change the password. It closes the open sessions: useful if someone outside knows it |
| Disk | Change the storage quota of that project (by default, the school's general one) |
| Folder with an arrow | Move the project to another group (shown if the school has more than one). It keeps the data, the models and the password |
| Box | Archive: the project becomes read-only and nobody can enter. It can be restored |
| Bin | Delete completely (only shown for archived projects) |

The list has a search box and you can choose how many projects to see per page.

**Import a project from a .zip** (at the bottom, in the group) creates a project with the examples in a .zip: each folder in the .zip is a class. It is useful to hand out a prepared dataset or to recover a project exported in another school year. Students and teachers can **export** a project to .zip from its data page.

## 3. What students do

When you open a project (press its name) you see the same as your students. The four steps are at the top.

### Step 1: Data

![Classes and image examples](../img/manual/12-clases-imagen.png)

- **Classes:** they are created on the left, renamed with the pencil and reordered with the arrows. At least two are needed, with two examples or more each.
- **Image examples:** upload files, drag them onto the page or take photos with the **Camera**. With **Burst**, it takes 4 photos per second while the button is held down.

  ![Camera](../img/manual/12b-camara.png)

- **Sound examples:** files or the **Microphone**. Each recorded second is one example. With **Record words**, or by ticking **Save each word in the recording as an example** before uploading a file, each example is a whole word: leave one second of silence between words. It is a good idea to have a "background" class with silence and classroom noise.

  ![Classes and sound examples](../img/manual/23-clases-audio.png)

- **Text examples:** type or paste sentences, one per line, or upload `.txt` files.

  ![Classes and text examples](../img/manual/21-clases-texto.png)

- **Number examples** (*Numbers (sensors)* projects): each example is a row of measurements, for example from an accelerometer. Type or paste them, one row per line (separated by commas, semicolons or spaces; with semicolons, the comma is the decimal mark), or upload `.csv` files. The first row sets how many numbers each row has; if the `.csv` has a header, it names the columns. Rename them with the pencil next to **Columns**.

  ![Classes and rows of numbers](../img/manual/25-clases-numeros.png)

  If the `.csv` has a `class` column, **Import** puts each row in its class. With micro:bit V2 boards, the **Record with micro:bit** button (experimental) prepares the program that measures and creates that file: see [Recording data with the micro:bit V2](microbit.md). **Record with CyberPi** (experimental) does the same with the Makeblock board and its modules: see [Recording data with CyberPi](cyberpi.md). **Record with the Arduino kit** (experimental) is for the Arduino UNO R4 WiFi with the modules of the school kit: see [Arduino kit](arduino-kit.md). **Record with the micro:bit kit** (experimental) mixes the modules of its kit with the sensors on the board: see [micro:bit kit](microbit-kit.md).

- **Move and delete:** tick examples and move them to another class or send them to the **Bin**. From the bin they can be restored or deleted completely.
- **Duplicates:** the platform discards repeated examples.
- **Privacy:** photos are saved without location or camera data.
- At the top you can see the project's **used space** and its quota.

### Step 2: Build model

![Build model](../img/manual/13-generar-modelo.png)

- Students choose an **algorithm**. The *Beginner* ones work well with few examples; the *Advanced* ones are for experimenting or for boards. Each one explains how it learns in **How does it learn?** and in the **Learn more...** window.
- **Show advanced options** shows more parameters: epochs, data augmentation, examples kept aside for validation... **Default values** sets them back to the recommended ones.
- Before training you can see how long it will take and when it will start, depending on the server queue.
- While training, the progress is shown. It can be **paused**, **resumed** or **cancelled**. If the server restarts, training carries on by itself afterwards.

  ![Training](../img/manual/14-entrenando.png)

- Each training creates a model in **Project models**. The icons in each row let you see its model card, test it, download it, rename it or delete it.

  ![Project models](../img/manual/15-registro-modelos.png)

- The **model card** says how well it does, measured with examples the model did not see while learning. It also shows the hits per class and the **confusion matrix**, which shows which classes it mixes up. It is a good starting point for talking in class about why it makes mistakes.

  ![Model card](../img/manual/16-ficha-modelo.png)

- In number projects, the **decision tree** card draws the tree: the questions it asks each row until it reaches a class. Trees and forests also show the **importance of each column**, how much the model used it to decide. It is the most direct way to see inside how a model decides (see [activity 4](activities/04-movement-sensors.md)).

  ![Decision tree in the model card](../img/manual/26-ficha-arbol.png)

#### How the model decides

The model card draws the model from the inside. For number projects it appears by itself; for the others, press **Draw the model**.

| Drawing | Models | What to look at |
| --- | --- | --- |
| **Tree** | Decision tree | What it asks first and where the classes mix |
| **Forest** | Random forest | Which trees disagree. Click one to see it large |
| **Neural network** | Small network | Which measurements weigh most. Dashed lines subtract |
| **Zone map** | All number models | Which rows are close to a border |
| **Words** | Bayes and regression | Whether there are words that should not matter |
| **Average sound** | All sound models | Whether you can tell the classes apart by eye |
| **How it is built** | All | What goes in, what it becomes, how it decides and what it answers. If there is a network, its layers |

- **How it is built** shows the figures of the model (weights, layers, stored examples). The pictures on its cards are made up. If the model cannot be read, for instance because its algorithm was removed, you see the theoretical model, without figures.
- **Follow the path of a row** highlights where it goes and explains each step.
- **More detail** adds percentages, weights and the sum of one neuron, for older students.
- **Download the drawing** gives an SVG file for a report or a presentation. It stays sharp at any size.
- The marks are project rows that were already there when training. If you delete them later, they disappear.

In **Tests**, the **Why?** button on each result follows the path of that row. With text, sound or photos, it shows which word, moment or part decides. It helps to uncover tricks, such as a model that looks at the background of the photo. None of this is stored on the server.

### Step 3: Tests

Here the model is checked with new examples: files, the camera (photo by photo or live), the microphone (one second or continuously) or typed sentences, which can also be tested while typing. What is tested is not saved in the project.

![Testing with an image](../img/manual/17-pruebas-imagen.png)

![Testing with text](../img/manual/22-pruebas-texto.png)

In number projects, type new rows (with several lines, each one is tested) or upload a `.csv`. If the `.csv` has a “class” column, like the one a micro:bit stores, the hits per class are counted and the rows the model gets wrong are shown.

![Testing with rows of numbers](../img/manual/27-pruebas-numeros.png)

With **Compare with another model**, two models are tested with the same inputs, for example two algorithms, or the same one before and after adding examples.

![Comparing two models](../img/manual/18-comparar-modelos.png)

Look at the percentage, not just the winning class. If the model is right but not very sure (for example, 44 %), ask the class why: are there photos like this one among the examples, with the same light and framing?

### Step 4: Downloads

The model works outside the platform and offline.

![Downloads](../img/manual/19-descargas.png)

| Target | What for |
| --- | --- |
| TurboWarp | Extension with blocks ("recognised class", "confidence"...) and an example project |
| App Inventor | `.aix` extension and an example `.aia` app for the phone |
| ESP32-S3, ESP32-P4, Arduino UNO R4 | Arduino project to upload to the board (only models that fit; for example, MobileNet 96 for images) |
| MicroPython | Python module for ESP32 or Raspberry Pi Pico with MicroPython, uploaded with Thonny (numbers, and text with *word counts* or *important words*) |
| Python 3 library | For a program on the computer or on a Raspberry Pi |
| Web page (HTML) | A page that opens with a double click and tests the model with the camera, the microphone or the keyboard |

Each target has an **Instructions** button with the steps to use it. Downloads include a `LEEME.md` with a technical summary of the model.

![TurboWarp instructions](../img/manual/20-instrucciones-turbowarp.png)

## 4. Following the class's work

**Dashboard** (at the top) summarises your groups. It updates by itself:

- the training queue of your projects, with pause, resume and cancel;
- projects with students connected now and recent activity;
- projects with no activity in 14 days and the ones that take up most space.

![Dashboard](../img/manual/05-seguimiento.png)

From **My groups** you can open any project to help or review. You see the models with their cards and who trained them (*teacher* or *students*).

![A project opened by the teacher](../img/manual/06-proyecto-desde-docente.png)

### If you are the head of the school

When the server serves several schools, each school has a head account. With it you also see **My school** in the menu:

- **Accounts and projects**: you create the school's teacher accounts, reset their passwords or deactivate their accounts, and see all the school's projects.
- **Modules and exporters**: you can disable in your school algorithms or downloads you don't want to use (for example, the experimental ones). Installing or removing them is up to whoever manages the server.
- **Expiry and quotas**: how many days without use projects wait before being archived and deleted, and how much space the school uses.
- **School backups**: a copy of the school's data to download and keep.

The **Dashboard** and **My groups** show you the whole school. Nobody from another school sees anything of yours, nor you of theirs. Students enter as always; two schools can have projects with the same name.

![My school, head's view](../img/manual/07-mi-centro.png)

## 5. Classroom tips

- **Start with texts.** Training takes seconds and it is immediately clear what an example is. Then images; sounds are the hardest.
- **Few, very different classes** at first: 2 or 3. Later, adding a class similar to another one is a good experiment.
- **Variety before quantity.** Twenty photos with different backgrounds, lighting and angles are worth more than a hundred identical ones. The same goes for voices and sentences.
- **A "nothing" or "background" class.** For the camera (the empty desk) and the microphone (silence and classroom noise), so the model knows when there is nothing to recognise.
- **Test with what it hasn't seen.** In *Tests*, always use new examples or someone else's. The model card already measures with examples kept aside, but seeing the mistake live teaches more.
- **Talk about bias.** If all the "cat" photos are of a black cat, what happens with a white cat? If only one person records the voice commands, does it work with someone else?
- **The queue is shared.** With 30 projects training at the same time, each one waits its turn. The time estimate already takes this into account. For many images, "k nearest neighbours" is almost instant if MobileNet was trained before.
- **Privacy.** Avoid photos of students' faces if they are not necessary. Archive or delete projects at the end of the school year; the platform can do it by itself if whoever manages it turns on expiry.

## 6. Frequently asked questions

**Students don't remember the project password.** Change it with the key icon and give it to them again.

**The camera or the microphone don't work.** The address must start with `https://`. The browser asks for permission the first time: if it was denied, change it in the padlock in the address bar.

**A training has been "queued" for a long time.** Look at the queue in the **Dashboard**: there are other projects ahead. If nothing moves at all, tell whoever manages the server.

**"Training needs at least two classes with 2 examples".** An empty class or one with a single example doesn't count.

**The model scores well on the card but fails in Tests.** It is usually a lack of variety: the test examples are different from the training ones (other lighting, other background, other voice). Add examples like those and train again.

**The board download doesn't appear.** That algorithm doesn't fit on it. For ESP32 boards, train images with *MobileNet 96 px* or the *small convolutional network*, and sounds with the *sound recogniser (spectrogram)* or the *sound fingerprint*. The Arduino UNO R4 only supports text models with *word counts* or *important words*.

**"There is no space left in the project".** Empty the project's bin or delete models you don't use. You can also raise its quota with the disk icon.

**Can it be used at home?** Only if the server is open to the internet. That is up to the school (see [installation.md](installation.md#opening-the-platform-outside-the-school-nat-and-https)).
