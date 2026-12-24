# Activity 1. An assistant that understands

> English version of [01-asistente-texto.md](../../actividades/01-asistente-texto.md).

**Level:** 1st and 2nd ESO (ages 12-14) · **Duration:** 2 sessions of 50 minutes · **Grouping:** pairs · **Project type:** texts

Students train a model that recognises the intention of a sentence (greeting, saying goodbye, asking for help or saying thanks). Then they program a character in TurboWarp that answers according to what is typed to it.

## Objectives

- Understand that a model learns from examples and makes mistakes with what it hasn't seen.
- Tell apart training, testing and using a model.
- Use a model's confidence to make decisions in a program.

## Preparation

- One text project per pair. Create them yourself or hand out the group code.
- Computers with a browser and access to [TurboWarp](https://turbowarp.org) (the desktop version also works, offline).
- Optional: the `ejemplos/texto_asistente` dataset (30 Spanish sentences per class), to compare at the end with an "outside" dataset.

Instructions for the project (copy and paste):

```markdown
## Challenge: an assistant that understands

Create four classes: **greeting**, **goodbye**, **asking_for_help** and **thanks**.

1. Write at least **15 different sentences** in each class. Make them up: formal, informal, short, long, with spelling mistakes...
2. Train with *Word counts* and test with new sentences in **3. Tests**.
3. Write down three sentences it gets wrong.
4. Download it for **TurboWarp** and make your character answer.
```

## Session 1: data, training and tests

1. **(10 min) Warm-up.** Ask the class how a computer would know that "hey, what's up!" is a greeting. Collect ideas: a list of words? And if I type "hiya"? Introduce the idea of learning from examples.
2. **(20 min) Data.** Each pair enters its project, creates the four classes and writes its sentences. Insist on variety.
3. **(10 min) Train.** In **2. Build model**, with *Word counts (Naive Bayes)*. It takes a few seconds. Open the model sheet: what percentage of hits does it give? Which classes does it mix up?
4. **(10 min) Test.** In **3. Tests**, turning on "test while I type". Each pair looks for sentences that fool the model and writes them down.

## Session 2: improve and use

1. **(10 min) Improve.** Add examples similar to the sentences that failed and train again. Compare the new model with the previous one in **Tests** (*Compare with another model*).
2. **(25 min) TurboWarp.** In **4. Downloads → TurboWarp**, download the .zip and follow the **Instructions**: open the example project (`File → Load from your computer`, accepting the extension **without sandbox**) or load the extension in your own project (extensions button → **Custom Extension** → **File** tab). Challenges:
   - The character asks with "ask and wait", recognises the `answer` with `recognise the text [answer]` and says something different depending on the `recognised class`.
   - If the `confidence of [recognised class]` is lower than 60, it says "I didn't understand you".
3. **(15 min) Class discussion.** Questions:
   - Which sentences fooled the model? Why do you think it failed?
   - If all the "greeting" sentences are written by the same person, will it understand someone else?
   - What is the difference between this assistant and one that just looks for the word "hello"?

## Going further

- Add a class **something_else** with sentences that belong to none of the four, so the assistant can say it didn't understand.
- Try *Important words (logistic regression)* and compare it with word counts.
- Swap models between pairs: does another pair's model work as well with your sentences?

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Data | 4 classes with 15 or more varied sentences | Few sentences or very similar ones |
| Tests | Finds and explains the model's mistakes | Only tests sentences that were already there |
| Improvement | Adds examples on purpose and compares models | Trains again without changing anything |
| Program | The character answers and uses the confidence | The character always answers the same |
| Reflection | Links the mistakes to the examples | Doesn't explain the mistakes |
