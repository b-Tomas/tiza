# Explainer video framework: design

Date: 2026-12-25. Status: approved. Voice and writer sections updated
after listening tests the same day.

## Intent

The user wants to understand topics from their university subjects by watching
videos made for them. They tell an AI agent what the topic is and which material
to use (slides, books, notes), and the agent produces a narrated, animated video.

The user is the only viewer. Nothing is published. They want their own framework,
under their control, inspired by
[an existing one](https://github.com/juanignaciopineda-dot/ProcesamientoDeSenales/tree/main/Animaciones)
but separate from it, with its own code.

The first real subject will be control systems. The framework must not be tied to it.

**The fact that shapes the design:** the viewer is learning the topic, so they
can't be relied on to notice mistakes. The process has to catch them.

## First version

The user asked for the smallest version that works, with the rest left as a direction.
This section says what gets built now. Where the rest of the document disagrees, this
section wins.

**Built now:** the script format and its check, a pluggable voice with Gemini and a
silent source, word times, scenes synced to the voice, parallel cached rendering, and
the agent workflow with seven roles. Four commands: `check`, `voice`, `render`, and
`doctor`, added when Tiza was made to work from any folder. An agent installs it once and
works in the folder that has the material. The current layout is in `README.md` and
`src/tiza/skill/SKILL.md`.

**Later, each with the reason to add it:**

| Piece | Add it when |
|---|---|
| Hardware detection and benchmark command | It runs on a second machine. Until then the encoder and parallel count are settings, timed once by hand |
| Commands that enforce approval and closed findings, and `status` | An agent skips one of those steps |
| Automatic checks for overlaps and text outside the frame | The picture reviewer misses them |
| Shared plots, formulas and block diagrams | A second video needs the same one |
| Subtitles, pronunciation file, `learner.md` | A video shows the need |
| Separate student, referee, visual-planner and picture-fact-checker roles | The merged roles miss things |
| `video worker` and `workers.toml` | Running a role's command by hand gets in the way. Until then the user's `roles.md` lists it |
| ManimGX | It stops crashing on NVIDIA |

**It's ready when** items 1, 2, 3 and 9 of "Ready when" hold, and the workflow has been
followed once from the instructions alone.

## Goals

- From a request to a finished video with one required stop: approving the outline.
- Correct content that follows the user's own course material and notation.
- Scripts that teach well, not only scripts that are accurate.
- Redoing a part ("I got lost at 4:10") is cheap and only touches that part.
- Rendering uses the available hardware well.
- Works from any agent harness that can read files and run terminal commands.

## Non-goals

- Publishing: YouTube titles, descriptions, chapters, thumbnails.
- Music and sound effects.
- Operating systems other than Linux. AMD hardware.
- Docker, for now. Revisit with a second machine, or when a system update breaks
  rendering. It would wrap the same commands.
- Local voice, for now. It comes later, after a listening test.
- A second drawing tool, for now.
- Making the first real video. That's a separate step the user will start once
  the framework is ready.

## Anti-goals

These would make it a failure even if it runs:

- A confident, good-looking video that teaches something wrong.
- The user having to babysit the process or review content they don't know yet.
- Repeating the original's mess: one giant shared figures file, helper files
  named after specific chapters, a README that doubles as a status tracker,
  and a voice, style or path hardcoded for one course.

## Constraints

- Linux. NVIDIA GPU with CUDA, and an Intel CPU with integrated GPU. Exact models
  haven't been checked yet.
- Source material may be copyrighted and large. It never goes into git.
- API keys never go into git.

## How a video gets made

1. **Request.** The user gives the topic, the material, what they already know
   and where they're stuck. If the last two are missing, the agent asks once.
2. **Research.** Workers each read one part of the material and write notes. Every
   note has a page reference.
3. **Outline.** What the video covers, in what order, with which examples, what it
   assumes, and what it skips. The teacher reviewer checks it before the user does.
4. **User approves the outline.** The only required stop.
5. **Script and calculations.** One writer drafts the script, along with the code that
   computes its numbers and curves. Review rounds follow (see Script review).
6. **Voice.** Generated from the script, with the time of each word.
7. **Animation.** One code file per scene.
8. **Draft render.** Low quality. Automatic checks run, then two workers look at
   frames next to the script. The visual reviewer judges whether the picture is
   readable and helps. The picture fact checker compares every formula, diagram and
   curve on screen with the material and the course conventions. Problems are fixed
   and only the affected scenes are rendered again.
9. **Final render.** Runs once the draft is clean. The user gets the video and a
   separate subtitle file. The agent lists in the chat: mistakes found in the
   material, anything unresolved, anything that came from outside the material, and
   any pronunciation it's unsure of.
10. **Feedback.** The user watches and comments. The agent redoes that part.

**Length:** aim for 10 minutes or less. If the topic needs more, the outline
proposes splitting it into several videos. The user approves the whole split once. Then
the agent makes one video at a time and waits for the go-ahead before the next, so
feedback on one improves the next. If that feedback changes the plan, the agent shows
the changed outline for approval.

**Outside sources:** the user's material leads. If it has a gap, or contradicts
itself, the agent may use other sources, and the outline or script says so.

**Mistakes in the material:** the video teaches the correct version and doesn't
mention the difference. The agent lists each one in the chat, with the page and the
reason. Because calling a textbook wrong is itself risky, it takes two confirmations:
an independent calculation or a reliable outside source, and the referee's agreement.
A different convention, such as a sign or a symbol, isn't a mistake. There the video
follows the course.

## What's stored where

```
AGENTS.md                      entry point for any agent
skills/make-video/
  SKILL.md                     the workflow above
  roles/                       one file per worker role
workers.toml                   optional: which command runs each role
learner.md                     what the user knows, and where past videos lost them
style/spanish.md               how the narration is written, with approved examples
pronunciation.<language>.*     words the voice gets wrong, and how to say them
subjects/<subject>/
  material/                    slides and books (not in git)
  notes/                       research notes with page references, reused by later videos
  conventions.md               the course's notation, symbols and definitions
  topics/<topic>/
    request.md  outline.md     the outline covers every video of the topic
    <video>/                   usually just one
      script.md
      reviews/                 findings and the writer's answers, by round
      calculations.py          every number and curve shown in the video
      scenes/                  one file per scene
      voice/                   cached audio and word times
      output/                  video and subtitles (not in git)
```

Progress is worked out from these files, never from a hand-written status note.
So a video can be started in one agent and finished in another.

## The script

One Markdown file that a person can read, and that a command can validate. It's
the source of truth for narration, visuals and sources. Each scene has narration
blocks, and each block has:

- **The spoken text**, with formulas written as they're said aloud.
- **Moments:** an exact phrase from the text, plus what appears on screen when the
  voice reaches it.
- **Pauses, when needed:** a named silence of a few seconds, with what's on screen
  during it. Used to let the viewer predict an answer or watch a motion finish. The
  timeline, subtitles and checks all treat it as intended.
- **Sources:** page references, or `outside source` with a link, or `calculated`.

Example, translated:

```
# Scene 03: ClosedLoop
<!-- b1 -->
The controller compares what you asked for with what you got.
- "what you asked for" -> `reference`: the reference arrow enters from the left
- "what you got" -> `output`: the output line loops back to the comparison point
Sources: slides-02 p.14
```

## Script review

One writer keeps the voice consistent. Five reviewers work in parallel. Each starts
fresh and sees only the script, the calculations, the outline, the source notes and
material, the course conventions, the style file and `learner.md`. They never see the writer's
reasoning.

| Reviewer | Looks for |
|---|---|
| Fact checker | Claims that are wrong or don't match the material, mistakes in the material itself, wrong notation, worked examples that fail when recomputed independently |
| Teacher | Ideas out of order, too much at once, formula before intuition, no concrete example, common misconceptions left alone, no chance to predict an answer where it would help |
| Student | The first point where someone at the user's level gets lost, including any result that appears without its reason or its calculation. Works through the script in order, without looking ahead. Also answers questions built from the outline's goals, citing the script line behind each answer |
| Spanish editor | Anything that breaks `style/spanish.md`: sentences nobody would say, translated English, filler, drama, badly linked ideas. Also names what can be cut |
| Eye | Stretches with nothing useful to see, visuals that decorate instead of explain |

**Rules**

- A finding names the exact passage, the problem, and whether it's serious or minor.
  Vague findings are not accepted.
- The writer fixes each finding or rejects it with a reason. Both are written down.
- The writer can't overrule a serious finding alone. A fresh worker acts as referee:
  it sees the finding, the rejection and the material, and decides.
- Rounds stop when no serious finding is left, or after three.
- After the last edit, the fact checker runs once more. If that leads to an edit, it
  checks that edit, twice at most.
- If a serious **factual** finding is still open, the writer first tries to remove the
  claim. If the video can't work without it, the process stops, and voice and
  rendering refuse to run. The user gets a plain choice that needs no expertise, such
  as which source to follow, or leaving that part out.
- Other unresolved findings are listed in the chat at the end, without stopping.
- When one part is redone, only that part and its links to the rest are reviewed.

**Known limit:** the student reviewer already knows most subjects, so its confusion
is simulated. The user's own feedback is the better signal. It's saved in
`learner.md`, and the writer and reviewers read it for every later video.

**Teaching style:** concrete case, then the numbers, then the picture, then the
formula as a summary. Formulas are built piece by piece as they're spoken. On-screen
text is limited to key terms, formulas, numbers and questions. Subtitles are a
separate file, off by default, because reading the narration while hearing it
competes with the picture.

## Narration in Spanish

The user has seen many AI scripts in Spanish that are unpleasant to listen to: full of
colons, badly built sentences, ideas in a poor order, and embarrassing. They want a
normal, clear video with no fuss. This is a requirement of the same weight as correct
content.

Rules alone don't fix this, so it's handled in five places:

1. **Order before prose.** The writer first lists the ideas in order, with the reason
   each follows from the one before. Prose starts after that list holds up.
2. **Written directly in Spanish.** The writer's and Spanish editor's instructions are
   in Spanish. Nothing is drafted in English and translated.
3. **A style file with approved examples.** `style/spanish.md` holds short rules and
   narration the user has approved. The examples carry more weight than the rules.
4. **A Spanish editor** in every review round.
5. **A command that flags the mechanical part:** colons, dashes and semicolons in
   narration, very long sentences, and a list of banned phrases.

**Rules in the style file**

- One idea per sentence, linked to the previous one with ordinary connectors. No runs
  of clipped sentences, and no long ones that need rereading.
- No colons in narration.
- No "it isn't X, it's Y", dramatic one-line endings, automatic groups of three,
  questions asked only for effect, "imagine that", "let's dive in", or "the magic of".
- No greeting, no jokes, no praise for the topic, no closing summary that adds nothing.
  Start with the problem and end when the explanation ends.
- Every term is introduced before it's used. Metaphors only when they explain.
- The screen shows the numbers and the voice explains what they mean. The voice says a
  number only when the idea depends on it. When a concept is being explained, or the
  formula is on screen, it says what changes and why, without reading values aloud.
- Nothing arrives without support. A listener can't go back and reread, so a calculation
  is said before its result, and a statement comes with its reason. "It's 10 degrees
  outside, so the room has to be 12 degrees warmer" fails: the subtraction from 22 is
  never said, and neither is why the difference matters.
- Technical terms follow the course. Everyday verbs over formal ones.
- When a sentence doesn't sound like something a good teacher would say, rewrite it.
  Don't patch it.

When the user corrects a sentence, the before, the after and the reason are added to the
style file, so the correction applies to every later video.

**Where the rules come from:** mostly the user's own `redactar` skill, which already
covers these complaints for written coursework. It can't be used as it is, because it's
formal, impersonal and meant for a professor reading. Public Spanish "humanizer" skills
add a useful list of patterns and English calques, but they're new, little used and made
for posts and articles, not for listening. The framework gets its own file and depends on
none of them. If text is copied from one, its MIT license notice is kept.

**Which model writes** is decided by a blind comparison between a Gemini model through
`agy` and the main agent's model. A first round with about 700 words each found no clear
difference, partly because the order of ideas was given to them. The next round gives
each model only loose notes and a goal. Each one decides the structure and writes a full
script. The user compares the outlines first, then listens, without knowing which is
which. It runs after the voice is chosen, since a bad voice hides the differences. If
one model is better at structure, it also writes the outline. The winner goes in
`workers.toml`. If neither is good, fix the style file and compare again.

**The writer model does its own rewriting.** Reviewers only report findings. If another
model patched the text, its habits would creep back in. The writer works from the research
notes and the ordered ideas, and can't add a claim that has no source.

## Working with any agent harness

- Instructions are plain Markdown and name no harness, model or harness-specific tool.
- They say "hand this to a fresh worker" and give three things: the role file, the
  input files, and the file to write. The agent running the skill maps that to what
  it has: Orca workers under Orca, subagents elsewhere.
- **Any role can use a different model.** An optional settings file, `workers.toml`,
  gives a role its own terminal command. For example, the writer can run on a Gemini
  model through `agy` while everything else runs in the main agent. Roles with no entry
  use the harness's own workers, so the file can be empty.
  - The role files stay the same whichever model runs them.
  - It uses command-line tools the user is already logged into. The framework stores no
    accounts or keys for them.
  - If the command fails, the process stops and says so. It never swaps in another model
    silently.
  - Each result records which command and model produced it.
- If workers aren't available, the agent does the roles one at a time and writes
  each result to its file before starting the next. Reviews are then less
  independent, and the agent says so at the end.
- The agent needs to be able to look at images, for frames, slides and book figures.
  If it can't, the draft's visual reviews are skipped, and the agent tells the user
  first thing that nobody checked the picture.
- Every action is a terminal command. Every check lives in a command, never in a
  harness hook or plugin.

## Commands

Names are up to the builder. The functions are:

- **New video:** create the folder for a subject and topic.
- **Status:** say what's done and what's next, from the files.
- **Approve outline:** record the approval. Used only after the user says yes. If
  the outline changes afterwards, the approval no longer counts, and voice and
  rendering refuse to run.
- **Check:** validate the script and report every problem at once.
- **Voice:** generate what's missing.
- **Render:** draft or final, all scenes or some. It redoes only what changed, so
  there's no separate "redo" command.
- **Doctor:** say which system tools, GPU features or keys are missing and how to
  install them. It doesn't install system packages itself.

## Voice

Every voice source follows one rule: text in, audio plus the time of each word out.
Scenes never know which source was used. Switching is one setting.

- **Gemini TTS** is the first real source: model `gemini-3.8-flash-lite-tts`, library voice
  `es-419-advisor-10` (male, Argentine). The user chose it by ear. The user
  chose the free tier. Paid, a 10-minute video costs about 18 US cents from January 2027.
  ElevenLabs v4 was tested and rejected on cost. Microsoft's standard voices were rejected as robotic, and added later only for drafts, with `--voice edge`.
- **Silent placeholder** is the second: silence with estimated word times. It lets
  the pipeline run with no key or network. Its videos are labeled as silent in the
  file name, so they can't be mistaken for finished ones.
- A source with no word times gets them from a shared alignment step. Gemini's
  documentation doesn't mention word times, so this step is needed from the start. It
  matches the known text to the audio.
  - A quick test with `faster-whisper` (small model, CPU, about 5 seconds per minute of
    audio) shows it's workable. Against ElevenLabs' own timings on two one-minute clips,
    words came out 80 to 100 ms early. With that offset removed, half were within 40 ms
    and 95% within 180 ms. There's no reference to measure the Gemini voice directly, but
    it located 145 of 148 words there.
  - Numbers written as digits were often missed. Spelling them out on both sides before
    matching fixed most of it: 143 of 150 words located in the worst clip.
  - The largest errors, up to 0.7 s, are words right after a silence. Snapping a word
    that starts inside a silence to the next sound should remove them.
  - A moment whose phrase can't be located is an error, never a guess.
- **Quota:** the free tier allows 3 requests a minute and 10 a day. A block is a whole
  scene, split only at pauses, so a 10-minute video needs about 6 to 10 requests. The cost
  is that fixing one sentence regenerates its scene. Word times were tested on a 4-minute
  Lite clip: 711 of 726 words located, all in order. Hitting the limit stops with a clear
  message, keeps what's done, and resumes later.
- Long narration is generated block by block. Google warns that long style instructions
  make the voice drift, so the style is left empty or kept to one short fixed phrase.

Audio is cached per block. It's generated again only if the spoken text, the voice
or a pronunciation it uses changes. Editing a moment doesn't regenerate audio.
Real audio is kept in git, so a video can be rebuilt with identical timing.

The pronunciation file affects audio only. Subtitles keep the normal spelling.

## Drawing and rendering

- Manim Community draws each scene as its own process, several at once.
- Voice is generated before drawing, outside Manim. A scene receives its script,
  audio and word times, and returns a clip. Another drawing tool could later handle
  a single scene through the same contract.
- Scenes wait for moments by name. Fixed times in seconds are not used to sync with
  speech, so a voice change doesn't break them.
- A clip is reused unless its code, script section, audio, calculations, shared
  visuals or quality changed.
- Values and curves come from `calculations.py`, never typed into a scene.
- Draft is 480p at 15 fps. Final is 1080p at 30 fps, with 60 as an option.

**Hardware lives in one place.** One file decides the encoder, the number of
parallel scenes and Manim's renderer. The default encoder order is NVIDIA, Intel
integrated GPU, CPU. Each can be overridden. Adding hardware means changing that
file only.

**Measure first.** Before settling the render setup, time on the real machine:
drawing against encoding, one scene against several, and Manim's CPU renderer
against its GPU one. Use the GPU renderer only if whole videos finish sooner and
text, formulas and camera moves look right. Expect parallel drawing to matter most
and GPU encoding less.

## Automatic checks

- **Script:** the language rules a command can check (see Narration in Spanish). Each
  moment's phrase exists in the text, in order. Every block has
  sources. References point to files that exist. No unexplained gap over about 4
  seconds without a visual change, once word times exist.
- **Scene:** visuals more than 0.2 s late, visuals running past the audio, text
  partly overlapping something else, text outside the frame.
- **Output:** the length matches the audio, subtitles line up, and the voice is audible
  unless the silent placeholder was chosen.

A failure names the scene and the moment, so an agent can fix it without guessing.

## Shared visuals

Start with only what most videos need: base scene, colors and text styles, axes with
curves, step-by-step formulas, and block diagrams. A visual made for one video stays
in that video. It moves to the shared folder when a second video needs it. Shared
files are grouped by kind of visual, never by course or chapter.

## Approaches considered

**Drawing tool (user picked A)**

- **A. Manim Community.** Strong for equations, graphs and diagrams. Low risk, since
  the original made full episodes with it. It draws on the CPU, so the GPU helps
  mainly with encoding.
- **B. ManimGL.** Draws on the GPU, but the one speed comparison found had it slower.
  Running without a screen is unconfirmed, and there's less documentation.
- **C. Remotion.** Good layout and text. Equation animation is more manual, and it
  adds a second language.
- **D. ManimGX 0.1.1.** Manim Community's API, drawn on the GPU. Measured here on two
  30-second scenes: 3 to 4 s on NVIDIA against 10 to 12 s for Community. It crashed in
  3 of 19 NVIDIA runs, inside the NVIDIA driver, and picks another GPU by default.
  Not used for now. Scenes avoid Community-only features, so it can be added later.

**Workers:** a tool of ours could launch them, identically everywhere. Rejected: it
means managing model accounts and keys, and rebuilding what harnesses already do. The
exception is a role with its own command in `workers.toml`, which only runs a tool the
user already has set up.

## Who decided what

**The user:** private and separate from the original; Linux only; no AMD support;
hardware support easy to extend; any voice can be plugged in; scripting done by
workers with review rounds on facts and teaching; research by workers too; usable
from any harness; Manim Community; framework before any test video; mistakes in the
material are corrected in the video and listed only in the chat; one approval per split,
then one video at a time; narration in Spanish that's plain, clear and free of AI habits;
different models for different roles, with Gemini through `agy` as a candidate writer;
Gemini TTS Lite, free tier, with the voice `es-419-advisor-10`; the smallest version first.

**Accepted in conversation, proposed by the assistant:** no Docker for now;
outline approval in place of full script approval; reviewers by role and the
three-round limit; no publishing extras.

**The assistant's calls, for the user to check:**

- Argentine Spanish, with "vos" on the few occasions the viewer is addressed. The user
  asked for Spanish without naming an accent.
- A fifth reviewer only for the Spanish.
- The writer model is chosen by a blind comparison, not assumed.
- Two confirmations before treating the material as wrong.
- 10-minute target length.
- Final quality of 1080p at 30 fps.
- No sound effects.
- Unresolved factual problems stop the process. Teaching ones don't.
- A referee settles disputes between the writer and a reviewer.
- The picture gets its own fact check after the draft render.
- Scripts can include short deliberate pauses.
- The agent must be able to see images for the full process.
- The final render starts without the user approving the draft.
- Generated audio is kept in git.

**Left to the builder:** Python project layout, command names, exact script syntax,
libraries for control calculations, how clips are joined without needless
re-encoding, and how scanned pages are read.

## Ready when

No real video is needed to prove the framework. Tests use a made-up one-page handout
and throwaway samples, and the samples' outlines are approved by the test itself. The
user takes part only in choosing the voice and in item 9. It's ready when:

1. A two-scene throwaway sample of about 20 seconds goes from script to final video
   with the silent voice, and again with the chosen real voice.
2. Changing one moment re-renders one scene and generates no audio. Changing one
   sentence regenerates one block of audio and one scene.
3. Switching voice source changes one setting and no scene code.
4. A sample built with a late visual, overlapping text and off-screen text is caught
   by the checks.
5. A sample script with planted mistakes (a wrong number, wrong notation, a term used
   before it's explained, a formula with no intuition, a paragraph full of AI habits)
   has all of them caught by the reviewers or the script check.
6. The benchmark has run on the user's machine, and its result is in the hardware file.
7. The whole workflow, from request to final video, has been followed on the handout
   from the instructions alone: once with workers and once without, in two different
   harnesses if available.
8. Voice and rendering refuse to run with an unapproved outline, an outline changed
   after approval, or an open serious factual finding.
9. The user has listened to about one minute of narration written by the workflow from
   the handout, and says it sounds like a normal, clear explanation. This is the winner
   of the blind comparison, and it becomes the first approved example.
10. Changing the writer's model changes one line in `workers.toml`, and a failing command
   stops the process with a clear message.
