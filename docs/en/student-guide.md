# Quick guide for students

> English version of [guia-alumnado.md](../guia-alumnado.md). If the two differ, the Spanish version is the reference.

You are going to teach a computer to recognise things: sentences, photos, sounds or sensor measurements. You don't program it: you give it **examples** and it learns from them. What it learns is called a **model**.

You can see every screen in the [visual guide](visual-guide.md#2-the-project).

## Signing in

1. Open in your browser the address your teacher gives you.
2. In **Enter my project**, type the project name and its password. Capital letters and accents in the name don't matter.
3. If your teacher has given you a **group code**, you can create your own project in **Create a new project**. Write down the name and the password carefully: without them you won't be able to get back in.

![Entering the project](../img/guia/en/01-portada.webp)

When you enter you will see your teacher's instructions. You can read them again with the **Instructions** button.

## The four steps

The four steps are always at the top. You can go back and forth between them whenever you like.

### 1. Data: collect examples

![Classes and examples](../img/guia/en/11-datos-imagen.webp)

- Create a **class** for each thing you want to recognise: "rock", "paper", "scissors". At least two are needed.
- Add **examples** to each class:
  - for images, photos with the **Camera** or files;
  - for sounds, recordings with the **Microphone** (each second is one example; with **Record words**, each word);
  - for texts, sentences, one per line;
  - for numbers, rows of measurements (for example, from a sensor), one per line, or a `.csv` file. Every row must have the same numbers, in the same order.
- Anything that isn't useful, tick it and send it to the **Bin**. It can be recovered from there.

> **The trick:** look for variety. Photos with different backgrounds, lighting and positions; different voices; short and long sentences. If you want it to recognise when there is nothing, create a "nothing" or "background" class.

### 2. Build model: train

![Build model](../img/guia/en/30-generar-modelo.webp)

1. Choose an algorithm. Start with a **Beginner** one. **How does it learn?** explains what it does.
2. Click **Train**. You will see how long is left; if other projects are training, you will wait your turn.
3. When it finishes, your model appears in **Project models**. Open its **sheet** (the bars icon) to see how well it does and which classes it mixes up.

### 3. Tests: has it learnt?

![Tests](../img/guia/en/51-pruebas-imagen.webp)

Test with **new** examples the model hasn't seen: a different photo, another voice, a made-up sentence, a newly measured row. Look at the class it chooses and how sure it is (the percentage).

- If it gets it wrong, go back to **1. Data**, add examples similar to the ones it fails on and train again.
- Press **Why?** to see which word, moment, part of the photo or measurement decided. Check that it looks at the right thing.
- With **Compare with another model** you can see whether the new model is better than the previous one.

What you test here is not saved in the project.

### 4. Downloads: take it with you

Choose the model and download it for what you are going to use: **TurboWarp**, **App Inventor**, a **board** (ESP32, Arduino, micro:bit or CyberPi), **MicroPython**, **Python** or a **web page**. The **Instructions** button tells you how to use it. It works without internet.

![Downloads](../img/guia/en/60-descargas.webp)

## If something goes wrong

| What happens | What to do |
| --- | --- |
| "Wrong name or password" | Check the project name. If you don't remember the password, ask your teacher to change it |
| The camera or the microphone won't turn on | Click the padlock in the address bar and allow the camera or the microphone |
| It won't let me train | You need two classes with 2 examples or more each |
| It takes a long time | There are other trainings ahead. Meanwhile, you can keep adding examples |
| It gets few right | More variety in the examples, classes more different from each other, or try another algorithm |
