# Tiza

Makes narrated, animated explainer videos from a topic and course material. Agents research, write, review and animate. The `tiza` command does the mechanical part.

**To make or change a video, follow [skills/make-video/SKILL.md](skills/make-video/SKILL.md).** Run commands from this folder, with `uv run` in front: `uv run tiza check <folder>`.

## Commands

- `tiza check <folder>`: check `script.md` and report every problem.
- `tiza voice <folder>`: generate the missing voice and time every moment.
- `tiza render <folder>`: draw what changed and make a draft. `--final` makes the full-quality video.
- `--silent` on the last two uses silence instead of the voice, and spends no requests.

The free voice allows 3 requests a minute and 10 a day. Each scene is one request, plus one for each pause that isn't at its end.

## Roles that run on another model

Run these as commands instead of handing them to a worker. Put the role file and every input, each under its file name, in one text file. Run the command in the background from an empty folder, and save what it prints to a new file. Replace `script.md` only once that file is complete. If the command fails twice, stop and say so. Don't switch models silently.

| Role | Command | Limit |
|---|---|---|
| writer | `agy --model gemini-4-neon-high --sandbox --disable-slash-commands -p "$(cat prompt.md)"` | 20 minutes |

## Working on the code

- Python 3.12 with `uv`. Tests: `uv run pytest -q -m "not slow"`, and `uv run pytest -q` before committing.
- `script.py` parses and checks, `voice.py` makes audio, `timing.py` places words in time, `scene.py` and `draw.py` draw one scene, `render.py` puts it together.
- A new voice is a class with `settings` and `synthesize` in `voice.py`, added to `get_source`.
- New hardware is a change to `[render]` in `tiza.toml`.
- What's deliberately not built, and when to add it, is under "First version" in `docs/superpowers/specs/2026-12-25-video-framework-design.md`.

**`.local-lib`:** on 2026-12-25, `dvisvgm` 3.6.1 didn't start because `woff2` had been updated without it, and no formula could be drawn. A link in `.local-lib/` gives it the library under the old name, and `render.py` uses that folder when it exists. Once `dvisvgm --version` works by itself, delete `.local-lib/`. To make it again:

```
mkdir -p .local-lib && ln -s /usr/lib/libwoff2enc.so .local-lib/libwoff2enc.so.1.0.2
```

Never print or commit `.env`, and never commit anything under a subject's `material/`.
