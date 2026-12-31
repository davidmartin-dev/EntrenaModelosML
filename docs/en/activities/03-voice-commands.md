# Activity 3. A robot that obeys your voice

> English version of [03-ordenes-voz.md](../../actividades/03-ordenes-voz.md).

**Level:** 4th ESO, Bachillerato or vocational training (ages 15-18) · **Duration:** 3 or 4 sessions of 50 minutes · **Grouping:** teams of 3 · **Project type:** sounds

Each team trains a model that recognises four voice commands and silence, and uses it to move a TurboWarp character or, with more time, an ESP32-S3 board with a microphone. It is the most demanding of the first three: sounds vary a lot (voices, distance, noise) and the "background" class is essential.

## Objectives

- Collect representative audio data: several voices, distances and background noise.
- Compare algorithms (MFCC fingerprint versus spectrogram network) in hits, size and speed.
- Use the model in a system that acts: confidence threshold and continuous recognition.

## Preparation

- One sound project per team.
- Computers with a microphone (or headsets with a microphone). The address must start with `https://`.
- For the board option: an ESP32-S3 with a microphone (for example, XIAO ESP32S3 Sense) and the Arduino IDE with the ESP32 core installed. The **Downloads** instructions say what is needed.
- Optional: the *audio_ordenes* dataset in `ejemplos/` (240 English recordings from Speech Commands) to compare with a large dataset.

Instructions for the project (copy and paste):

```markdown
## Challenge: voice commands

Classes: **forward**, **back**, **left**, **right** and **background**.

1. Record each command **20 times** or more with the **Microphone**: each second is one example, so say the command once per second.
2. **Everyone in the team** should record, at different distances.
3. In **background**, record 30 seconds of silence, of classroom noise and of people talking about other things.
4. Train with *Sound fingerprint* and with *Sound recogniser (spectrogram)*, and compare.
```

## Session 1: recording

1. **(10 min) Warm-up.** Listen to the same word said by three people. Does it sound the same? What changes? Explain that the model doesn't receive the word, but one second of sound, which the platform turns into a kind of picture of the sound (spectrogram).
2. **(30 min) Recording.** Taking turns, in a quiet corner and then in the normal classroom. Each recorded second is one example: it is best to say the command in the middle of each second. Listen to some examples and send the cut-off ones to the bin.
3. **(10 min) Background.** Record the **background** class. Without it, the robot will move with any noise.

## Session 2: train and compare

1. **(15 min) Two models.** Train *Sound fingerprint (MFCC + trees)* and *Sound recogniser (spectrogram)*. Look at their sheets for the hits, the size and the training time.
2. **(20 min) Tests.** In **3. Tests**, *Compare with another model* and the continuous microphone. Have someone from another team test it: does it understand their voice?
3. **(15 min) Improve.** Record what fails (another voice, further away, more noise) and train again.

## Session 3 (and 4): a robot that obeys

**Option A, TurboWarp.** In **4. Downloads → TurboWarp**, load the extension and program:

- `keep listening [turn on]` when the green flag is clicked;
- `when [left] is recognised` → turn and move; the same with the other commands;
- ignore commands with `confidence of [recognised class]` lower than 70, so noise doesn't move the character.

**Option B, ESP32-S3 board.** In **4. Downloads → ESP32-S3**, choose your board and *The board's microphone*. Open the project in the Arduino IDE following the `LEEME.md` (board settings, PSRAM and partitions) and upload it. The serial monitor shows the recognised command and its confidence. Challenge: turn on a different LED for each command, or move two servos or a robot car.

**(15 min) Class discussion:**

- Which algorithm worked best with new voices? And on the board, which one fits and which one answers faster?
- What happened before there was a good "background" class?
- What are the risks of a voice assistant that is always listening? Where are this platform's recordings? (On the school's server, not on the internet.)

## Going further

- Use *YAMNet* (more accurate, but it doesn't fit on the board) and discuss the balance between accuracy and size.
- Measure on the board how long each recognition takes.
- Add a wake word ("robot") as a separate class, and make the robot obey only after hearing it.

## Assessment

| Criterion | Achieved | In progress |
| --- | --- | --- |
| Audio data | Several voices and distances, complete "background" class | A single voice or no "background" |
| Comparison | Compares two algorithms with data (hits, size, time) | Chooses without comparing |
| Testing with other people | Tests with other people's voices and improves | Only tests with their own voice |
| System | Uses a confidence threshold and responds well in the classroom | Triggers with any noise |
| Reflection | Talks about privacy and the model's limits | Doesn't relate it to real uses |
