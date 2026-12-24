# Activity 2. Which bin does it go in?

> English version of [02-reciclaje-imagenes.md](../../actividades/02-reciclaje-imagenes.md). The bin colours follow the Spanish system (yellow for packaging, blue for paper, brown for organic waste); adapt them to your area.

**Level:** 2nd to 4th ESO (ages 13-16) · **Duration:** 3 sessions of 50 minutes · **Grouping:** teams of 3 or 4 · **Project type:** images

Each team trains a model that recognises, with the camera, which bin a piece of waste goes in. Then they use it in a web page or a phone app. The activity is a chance to talk about data variety, the "nothing" class and the confusion matrix.

## Objectives

- Collect a varied and balanced set of images.
- Interpret the hits per class and the confusion matrix.
- Recognise the biases in a dataset (background, lighting, repeated objects).

## Preparation

- One image project per team.
- Computers with a webcam (or laptops). The platform address must start with `https://` for the camera to work.
- Clean waste of each type: cans, cartons, plastic bottles, paper and cardboard, plastic or drawn fruit peel... About 5 or 6 different objects per class.
- Optional, for session 3: Android phones with [MIT App Inventor](https://ai2.appinventor.mit.edu) and the MIT AI2 Companion app.

Instructions for the project (copy and paste):

```markdown
## Challenge: which bin does it go in?

Classes: **yellow** (packaging), **blue** (paper and cardboard), **brown** (organic) and **nothing** (the empty desk).

1. Take **30 photos** of each class with the **Camera** (use burst and move the object).
2. Use **different objects** and change the background and the lighting now and then.
3. Train with *Image recogniser (MobileNet)*.
4. Look at the **sheet**: which classes does it mix up?
```

## Session 1: collecting images

1. **(10 min) Warm-up.** Show a can and ask: how does a person know it goes in the yellow bin? By its colour, its shape, its material? What would a computer have to see?
2. **(30 min) Photos.** Each team creates the classes and takes the photos with the camera. Share out roles: one holds, one shoots and one checks. Insist on the **nothing** class: without it, the model will always name a bin, even if there is nothing in front of it.
3. **(10 min) Review.** Delete blurred photos or ones where the object can't be seen (select them and use the **Bin**).

## Session 2: train, measure and improve

1. **(10 min) Train** with MobileNet. While it trains, look at the queue in your **Dashboard**: there are several teams at once.
2. **(15 min) Read the model sheet.**
   - What percentage of hits does the model have, and with how many photos was it measured?
   - In the **confusion matrix**, each row is the real class and each column is the model's answer. Which classes does it mix up? Does it make sense (a carton and a cardboard box look alike)?
3. **(15 min) Test with what it hasn't seen.** In **3. Tests**, with the live camera, use objects that were not in the photos and write down what happens. Then swap desks with another team: another background and other lighting.
4. **(10 min) Improve.** Add photos of the cases that fail, train again and compare the two models.

## Session 3: using it outside

Choose one of the two options:

- **Web page (simpler):** in **4. Downloads → Web page (HTML)**, download the page and open it with a double click. It works offline, with the computer's camera. Challenge: print posters of the bins and check whether the page gets it right with waste brought from home.
- **App Inventor (more complete):** in **4. Downloads → App Inventor**, import the example `.aia` app, test it with the Companion and change it so that, depending on the class, it changes the screen colour and says the bin out loud (`TextToSpeech`).

**(15 min) Class discussion:**

- Which team got the model that works best with new objects? What did they do differently?
- If all the "yellow" photos are red cans, what has the model really learnt?
- Would you use this model in a real recycling plant? What would be needed?

## Going further

- Train with *MobileNet 96 px* and take it to an ESP32-S3 board with a camera (for example, the XIAO ESP32S3 Sense). The **Downloads** instructions explain how to compile it on the computer.
- Try *Closest examples (k nearest neighbours)*, which is almost instant after training with MobileNet, and discuss why.

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Dataset | Balanced classes, varied objects and backgrounds, "nothing" class | Few photos, a single object per class or no "nothing" |
| Interpretation | Explains the confusion matrix with examples | Only looks at the overall percentage |
| Improvement | Spots a bias and fixes it with new data | Repeats the training without changes |
| Use | The page or the app works with new waste | It only works with the objects in the photos |
| Teamwork | Roles shared out and rotated | One person does everything |
