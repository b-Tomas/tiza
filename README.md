# Tiza

Tiza turns your course material into a short narrated, animated video that explains one topic. You point an AI agent at a folder with your slides or book chapters. It reads them, writes a script, has it reviewed, and draws the animations in sync with the voice.

**The videos can be in English or Spanish.** Your material can be in another language. Adding a language takes [a folder with three files](AGENTS.md#working-on-the-code), mostly about how a good explanation sounds in it.

<!-- demo video: drag heating-01.mp4 here in GitHub's web editor, and delete the image below -->
![The end of the demo video: a heated room, its temperature curve, and the equation that explains why it stops warming](docs/demo.png)

The [demo](examples/heating) explains why a heated room warms more and more slowly and then stops. The only material it was given is a [one-page handout](examples/heating/handout.md) with a wrong sign in its main equation, put there on purpose. The agents found it, checked it with a calculation, and taught the right version. There's [another demo in Spanish](examples/calefaccion), on the same topic.

## Get started

Open your AI agent in the folder that has your material, and paste this:

> Use https://github.com/b-Tomas/tiza to make an explainer video about **[topic]** from the material in this folder.

It installs Tiza if you don't have it, and asks what you already know and where you're stuck. Then it shows you an outline, and starts writing only after you approve it. Everything it makes goes in a new `tiza` folder, and your files stay as they are.

The agent has to be able to run commands and look at images. It works best if it can also start other agents, so that whoever reviews the script isn't the one who wrote it.

## How it works

1. **Research.** Agents take notes from your material, with the page each fact came from.
2. **Outline.** You approve it, or ask for changes.
3. **Script.** One agent writes it. Others check the facts, whether a student would follow it, and whether it sounds natural, for up to three rounds.
4. **Voice.** Google's Gemini reads it aloud, and Tiza finds when each word is said. For drafts there's also Microsoft Edge's voice, which sounds more robotic but needs no key.
5. **Animation.** Each drawing is tied to words in the script, so it appears when they're said. It's all drawn with [Manim](https://www.manim.community).
6. **Picture review.** Another agent looks at images of every moment and sends back what's wrong.

If the material has a mistake, the video teaches the correct version and the agent tells you about it.

## What to expect

- **It uses a lot of tokens.** In the Spanish demo, which lasts 74 seconds, one animator and two picture reviewers used about 600,000 between them, and there were several more agents.
- **The Gemini voice allows 10 free requests a day.** Each scene takes one, so a ten-minute video fits in a day. If you run out, `--voice edge` lets you keep working on a draft.
- **Your material goes to the AI service your agent uses**, and the narration goes to Google or Microsoft to make the voice.
- **The longest videos made so far are about nine minutes long.**
- **The agent can get things wrong.** The reviews catch a lot, but don't use a video as your only source.

## Requirements

Linux, [uv](https://docs.astral.sh/uv/), ffmpeg, LaTeX with dvisvgm, the Noto Sans font, and what's needed to build Manim's drawing libraries.

Ubuntu:

```
sudo apt install git build-essential pkg-config libcairo2-dev libpango1.0-dev ffmpeg texlive-latex-extra dvisvgm fonts-noto-core
```

Arch:

```
sudo pacman -S --needed git base-devel cairo pango ffmpeg texlive-latexextra dvisvgm noto-fonts
```

Then install Tiza and see what's still missing:

```
uv tool install --managed-python --python 3.12 git+https://github.com/b-Tomas/tiza
tiza doctor
```

That installs a copy, which you update with `uv tool upgrade tiza`. If you want to change Tiza itself, install it from your own clone instead. The command then uses the code in that folder, so your changes work right away:

```
git clone https://github.com/b-Tomas/tiza
uv tool install --managed-python --python 3.12 --editable ./tiza
```

If the shell can't find `tiza`, run `uv tool update-shell` and open a new terminal.

If `tiza doctor` says a tool doesn't start because it can't find a library, a system update probably replaced that library. Until your system fixes it, put a link with the old name in `~/.config/tiza/lib/`, where Tiza looks first. For example, when `dvisvgm` needed an old name of `libwoff2enc`:

```
mkdir -p ~/.config/tiza/lib
ln -s /usr/lib/libwoff2enc.so ~/.config/tiza/lib/libwoff2enc.so.1.0.2
```

The Gemini voice needs a free [API key](https://aistudio.google.com/apikey). Put it in `~/.config/tiza/.env`:

```
GEMINI_API_KEY=your-key
```

The first video with that voice also downloads a speech recognition model of about 500 MB, which runs on your computer.

Without a key, add `--voice edge` to `tiza voice` and `tiza render`. It uses Edge's read-aloud service, which Microsoft doesn't offer for this, so it could stop working.

## If you're an agent

1. If the `tiza` command doesn't exist, ask the user before installing it as shown above. In the same message, ask what they already know about the topic and where they're stuck, if they haven't said. To update Tiza, run `uv tool upgrade tiza`.
2. Run `tiza doctor`.
3. Read the file it prints after `instructions:`, and follow it from the user's folder. Don't clone this repository to make a video.

## Your preferences

These files go in `~/.config/tiza/` and apply to all your videos. They're all optional.

| File | What it's for |
|---|---|
| `tiza.toml` | Change a [setting](src/tiza/defaults.toml), such as the video encoder, or a [language's voice](src/tiza/skill/languages) |
| `en.md`, `es.md` | Your corrections to how the narration sounds in that language. The agent adds them when you correct a sentence |
| `roles.md` | Commands that run a role, such as the writer, on another model |

## License

[MIT](LICENSE)
