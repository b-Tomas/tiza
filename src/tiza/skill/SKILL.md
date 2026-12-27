---
name: make-video
description: Make a narrated, animated explainer video from a topic and course material. Use when the user asks for a video about something, or for changes to one already made.
---

# Make a video

The viewer is one person who wants to understand a subject. The video must be correct, easy to follow, and sound like a good teacher. Follow the steps in order.

**Before anything else, run `tiza doctor`.** It says what this computer still needs. Help the user install what's missing, and ask before installing anything yourself. If only the voice key is missing, you can start without it: it's needed in step 7, and there's a voice without a key for drafts. Never ask for the key in the chat, and never open or print the `.env` file it goes in. Tell the user where that file is.

This folder comes with Tiza. Read it, but don't change it. The user's own files are in the settings folder. `tiza doctor` says which of these exist:

- `roles.md`: commands that run some roles on another model. Check now that those commands exist.
- `<code>.md`, such as `en.md` or `es.md`: the user's corrections to how the narration sounds in that language. They win over everything else that says how to write it.

## The video's language

The video is in the language the user writes in, unless they ask for another. Each language has a folder in [languages](languages), named with its code. It has a `guide.md` with how the narration sounds and how things are written on screen, a `banned.txt`, and a `language.toml` with its voices. If there's no folder for the user's language, tell them which ones there are and let them choose.

[narration.md](narration.md) and the role files are the same for every language.

## How to work

- **Hand each role to a fresh worker**, with whatever your harness offers. Give it the role file, the input files listed in the step, and the file to write. If the user's `roles.md` gives a command for that role, run that command instead.
- Workers see only what the step or their role file lists. Reviewers never see the writer's reasoning or each other's findings.
- With no workers, do the roles one at a time and save each result before starting the next. Tell the user at the end that the reviews were less independent.
- If you can't look at images, say so before starting. Nobody would check the picture.
- Files are the only state. To continue someone else's video, see which files exist and take the next step.

## Folders

Work in the folder that has the user's material, such as slides and books. Everything you make goes in a `tiza` folder inside it. Never change, move or copy the material.

```
<the user's folder>/
  slides.pdf  book.pdf  ...
  tiza/
    notes/             research notes, reused by later videos
    conventions.md     the course's notation, symbols and definitions
    <topic>/
      request.md  outline.md
      <video>/         usually just 01; this is the folder commands take
        script.md  calculations.py  drawings.py  reviews/  scenes/
        voice/  build/  output/       made by the commands
```

Name `<topic>` in lowercase, with no spaces or accents. Write the request and the outline in the language the user writes in, and the notes and conventions in the language of the material. If the video is in another language, `conventions.md` also gives each term in the video's language. If `tiza/` already exists, read what's there first and reuse the notes and conventions.

## Steps

### 1. Request
You need the topic, the material, what the user already knows, and where they're stuck. If the last two are missing, ask once and wait for the answer. If they'd rather not say, assume something reasonable. Then write it all in `request.md`, with the video's language, the length if they asked for one, and what you assumed.

### 2. Research
Split the material and give each part to a [researcher](roles/researcher.md). In: the part, `request.md`. Out: `notes/<source>.md`. Skip parts that already have notes covering the topic. Write or update `conventions.md` from what they report.

### 3. Outline
Write `outline.md`: the question the video answers, the ideas in order with why each follows from the one before, the example used throughout, what it assumes, what it leaves out, the video's language, and how long it should be.

- Use the length the user asked for. Otherwise, aim for 10 minutes or less. If it needs more, propose splitting it into several videos, all in this one outline.
- The material leads. If something comes from outside it, say so in the outline.
- Have the [teacher](roles/teacher.md) review the outline. In: `request.md`, `outline.md`. Out: `<video>/reviews/outline-teacher.md`. Fix what it finds. If anything was serious, have a fresh teacher review it once more.

**Then show the user a short version of the outline, with the video's language, what it leaves out, what comes from outside the material, and where the file is. Stop there. Go on only after they approve it.** If it changes later, show it again. With several videos, make one, and wait for the go-ahead before the next.

### 4. Calculations
Write `calculations.py` with every number and curve the video uses, and make it print them. Run it with `uv run --no-project --with numpy <folder>/calculations.py`. Nobody types a computed value by hand after this.

### 5. Script
Give it to the [writer](roles/writer.md). In: `outline.md`, the notes, `conventions.md`, what `calculations.py` prints, `narration.md`, the files in `languages/<code>/` and the user's own `<code>.md`. Out: `script.md`. Run `tiza check <folder>` and give the writer any problems until it passes.

### 6. Review rounds
Three reviewers in parallel: the [fact checker](roles/fact-checker.md), the [teacher](roles/teacher.md) and the [language editor](roles/language-editor.md). In: what each role file lists. Out: `reviews/r<N>-<role>.md`.

- Give the writer all the findings together. It fixes the script and answers each one. What follows `=== ANSWERS ===` in its reply goes in `reviews/r<N>-answers.md`, not in `script.md`. Nobody else edits the narration.
- If the writer rejects a serious finding, check it yourself against the material and decide.
- Repeat with fresh reviewers until nothing serious is left, or after three rounds.
- If the same passage gets a serious finding two rounds in a row, it's trying to do too much. Decide what to leave out, change the outline, and tell the writer what to cut. Don't ask for another patch.
- After the last edit, run the fact checker once more on what changed.
- **Don't generate the voice while a serious factual finding is open.** Have the writer remove the claim. If the video can't work without it, ask the user a question that doesn't need expertise, such as which source to follow.

### 7. Voice
Run `tiza voice <folder>`. It prints when each moment falls. The first time, it also downloads a speech recognition model of about 500 MB. If it can't find a phrase in the audio, tie that moment to other words. There's a daily limit on voice requests, so finish the reviews first. If it runs out, what's done is kept, and the same command continues later.

**For drafts, or when the limit runs out**, add `--voice edge` to `tiza voice` and `tiza render`. That voice has no key or known limit, but it sounds robotic. Each voice has its own timing, so use the same one for the whole video, and don't fix small timing problems until you have the final voice. Changing voice draws every scene again, so do one more picture review after it. Make the final video with the voice in the user's settings, unless they agree to the other one.

Look at the times. More than about 8 seconds with no moment, outside a pause, usually means the viewer has nothing to look at. Add a moment. That doesn't use voice requests, as long as the paragraphs stay exactly as they are: splitting or joining them generates the voice again.

Check the end too. A scene stops 0.6 seconds after its last word, so a moment on the last words is barely seen. Tie it to earlier words, or end the scene with a pause, which uses no voice request there. The last scene always ends with one.

### 8. Scenes
One [animator](roles/animator.md) per scene. In: `script.md`, the scene's moment times, `calculations.py`, `conventions.md`, the language's `guide.md`, `drawings.py` and the scenes already made. Out: `scenes/s<NN>_<name>.py`.

Do the first scene alone. Its animator also writes `drawings.py`, with what other scenes will use again, so the same thing always looks the same. Then do the rest in parallel.

Then run `tiza render <folder>`. Fix every problem it reports. Only scenes that changed are drawn again.

### 9. Picture review
Give the draft's images to the [picture reviewer](roles/picture-reviewer.md). In: every image in `build/frames/`, `script.md`, `conventions.md`, `calculations.py`, the language's `guide.md`. Out: `reviews/picture-<N>.md`. Give each scene's findings to its animator, render again, and repeat until nothing serious is left.

### 10. Final
Run `tiza render <folder> --final`. Tell the user where the video is, and list:

- Mistakes found in their material, with the page and the reason.
- Anything that came from outside the material.
- Any finding left unresolved.
- Any word whose pronunciation you doubt.

Leave out the lists that are empty.

## Mistakes in the material
Teach the correct version and don't mention the difference in the video. List it only in the chat. Before calling the material wrong, confirm it with an independent calculation or a reliable outside source. A different sign convention or symbol isn't a mistake: follow the course.

## When the user comments on a video
- Turn "I got lost at 4:10" into a scene with the durations in `build/s<NN>.json`.
- Change only that part, review it and its links to what's around it, and render again.
- If they correct a sentence, add it to the user's own `<code>.md`, in the settings folder, with the before, the after and why.
- If the change affects the plan, show the new outline first.
