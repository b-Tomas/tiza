# English, and a folder per language: design

Date: 2026-12-26. Status: approved on 2026-12-27, with the instructions shared
between languages.

## Why

Tiza is going to be open source, and today it only makes videos in Spanish. English opens
it to many more people. A folder per language lets others add theirs without touching the
code.

The code is the small part. In the first three real videos, about two thirds of the serious
review findings were about how the Spanish sounded. A language is only supported when it
has its own guide to how narration should sound.

## Goals

- Videos in English with the same process and care as the Spanish ones.
- Adding a language means adding one folder.
- Spanish videos already made or in progress don't change: no new voice requests and no
  scenes drawn again.

**Not included:** translating a finished video, more languages than these two, and
languages written without spaces between words, such as Chinese, Japanese and Thai. Tiza
finds each word by the spaces.

## How a video's language is chosen

The video is in the language the user writes in, unless they ask for another. The agent
says which one in the outline, which the user approves. If that language has no folder, the
agent says so and offers the ones that exist.

The material can be in another language. Then `conventions.md` also says what each term is
called in the video's language.

The script says its language on the first line, and `tiza` reads it from there:

```
Language: en

# Scene 01 — Losses
The bigger the difference with the outside, the more heat is lost.
- «the difference» → `difference`: an arrow marks the degrees between inside and outside
- pause 2 → `think`: only the drawing of the room stays
Sources: handout p.1; calculated
```

- The format's own words are `Scene`, `pause` and `Sources` in every language. `Escena`,
  `pausa` and `Fuentes` keep working, because the videos made before this use them.
- A script without the line is an error, except when it starts with `# Escena`. Those are
  the videos made before this, and they're in Spanish.

## The language folder

```
src/tiza/skill/
  narration.md        rules for any narration, such as one idea per sentence
  roles/              all seven roles, in English
  languages/
    es/
      guide.md        how it should sound in this language, with approved and rejected
                      examples, and how numbers and names go on screen
      banned.txt      phrases that `tiza check` rejects
      language.toml   the voices, and how many words a minute they say
    en/
      ...
```

The folder's name is the language's code, which the speech recognition and the number
words also use. Everything in the folder is written in that language, and says only what's
specific to it.

The writer's and the editor's instructions are now shared, in English. About two thirds of
the Spanish ones, and of the Spanish guide, wasn't about Spanish: the script's format, how
long a scene is, how to explain an idea, how to answer a reviewer. The writer is told to
write directly in the video's language, and never to draft in English and translate. Each
guide lists what sounds translated in that language.

```toml
# languages/en/language.toml
gemini = "..."                  # chosen by listening, see below
edge = "en-US-AndrewNeural"
words_per_minute = 166          # measured with the Gemini voice
```

The user changes a voice in their `tiza.toml`, under the language's code. This replaces
`voice` and `edge_voice` under `[voice]`:

```toml
[en]
edge = "en-GB-OliverNeural"
```

Their corrections go in `~/.config/tiza/en.md` or `es.md`. This replaces `spanish.md`,
which nobody has yet.

## What changes in the code

| Where | Change |
|---|---|
| `script.py` | Reads the language, accepts both sets of format words, and uses that language's banned phrases |
| `timing.py` | Uses the script's language to recognize speech and to turn numbers into words. Splits words at hyphens |
| `voice.py` | Uses that language's voices. Tries Edge again when it cuts the connection |
| `project.py` | Loads each language's `language.toml` along with the settings |
| `cli.py` | `check` estimates the length with that language's speed. `doctor` lists the new preference files |
| `render.py` | Files are called `-draft` and `-silent` instead of `-borrador` and `-mudo` |

The rule against colons, semicolons and dashes in narration applies to every language.

**Measured on 2026-12-26 with three English Edge voices, on a text of 120 words:**

- Tiza's times work without any change. The middle error after a silence was 0.04 s or
  less with Edge's own times, and 0.05 s or less when locating words by listening.
- When locating by listening, a few words that start a sentence come out 0.2 to 0.5 s
  early. Two Spanish voices did much the same (up to 0.3 s), so it isn't a problem of
  English and nothing changes here.
- "twenty-two" got lost when located by listening. Splitting at hyphens fixed it.
- The voices spoke at 170 to 194 words a minute, so the speed belongs to the language's
  settings.
- Edge cut the connection in 3 of 7 requests. Trying again worked, and Tiza doesn't do
  that yet.

## Approaches considered

**Where the language is said**

- **In the script (chosen).** The files are the only state, so any agent that continues
  the video gets it right, and one user can make videos in both languages.
- *An option on every command.* Forgetting it once would spend voice requests in the wrong
  language.
- *A setting of the user's.* It would have to change with every video in another language.

**Where the writer's and editor's instructions go**

- **Shared, in English, with a guide in each language (chosen).** A change to the script's
  format is made once, and someone who adds a language writes only about how it sounds. The
  risk is that the Spanish gets worse, so it's checked: the writer does the demo's script
  with the old instructions and with the new ones, and a Spanish editor reviews both without
  knowing which is which. If the new one is worse, Tomás decides with both in front of him.
- *A full set in each language's folder.* It was the first idea, because the Spanish
  instructions were written in Spanish on purpose. But it repeats most of the text in every
  language, and with those instructions the editor still found 85 serious problems in three
  videos.

## The English guide and voice

- I write the English guide with the same ideas as the Spanish one: one idea per sentence,
  nothing without its reason, no drama. The banned phrases are the ones AI overuses in
  English, such as "let's dive in", "delve into" and "it's important to note".
- The guide needs examples someone approved. They come from the demo's narration, once
  Tomás has read it.
- The Gemini voice is the same as in Spanish, `es-419-advisor-10`, as Tomás asked. Google
  lists it as an Argentine Spanish speaker, so it may have an accent in English. If the demo
  sounds wrong with it, `algieba` is the closest American one: also male, low and calm.

## The English demo

`examples/heating/` is the heated room again, from an English handout with the same
deliberate sign error. It goes through the whole process, from the notes to the picture
review. It starts from the Spanish demo's calculations and drawings, with the words on
screen changed.

It proves the English works, and it becomes the README's main video. It's also the most
expensive part: in the Spanish demo, one animator and two picture reviewers used about
600,000 tokens.

## For people who add a language

`AGENTS.md` explains it in one paragraph: copy the `en` folder, write everything in the new
language, choose voices, and make one short video with it. Tests check that every folder
has its three files, and that the speech recognition and the number words support its code.

## Ready when

1. On copies of the three finished videos of the control systems series, `tiza check`
   passes, and `voice` and `render` make 0 voice requests and draw 0 scenes.
2. A test adds a third language with only a folder.
3. The English demo is finished with the Gemini voice, its last picture review has nothing
   serious, and Tomás has watched it.
4. The README says videos can be in English or Spanish, and shows the English demo.
5. All the tests pass.

## Merging

The `tiza` command on Tomás's computer uses the main folder's code, and the series is being
made with it. The work happens in a separate copy, on the branch `languages`. It's merged
when no video of the series is in progress. At that moment, `sc1/subtitular.py` is updated
for the new file names, and `sc1/escena.py` for asking for the voice of a language.
