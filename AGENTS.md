# Tiza

Makes narrated, animated explainer videos from a topic and course material. Agents research, write, review and animate. The `tiza` command does the mechanical part.

**To make a video, don't work in this folder.** Follow "If you're an agent" in [README.md](README.md). The rest of this file is for changing Tiza itself.

## Commands

- `tiza doctor`: say what this computer still needs, and where the instructions are.
- `tiza check <folder>`: check `script.md` and report every problem.
- `tiza voice <folder>`: generate the missing voice and time every moment.
- `tiza render <folder>`: draw what changed and make a draft. `--final` makes the full-quality video.
- `--voice edge` on the last two uses Microsoft Edge's voice, which needs no key and has no known limit. `--silent` uses silence.

To run them from this code, put `uv run` in front. The Gemini voice allows 3 requests a minute and 10 a day. Each scene is one request, plus one for each pause that isn't at its end.

## Working on the code

- Python 3.12 with `uv`. Tests: `uv run pytest -q -m "not slow"`, and `uv run pytest -q` before committing.
- `project.py` reads settings and keys, `script.py` parses and checks, `voice.py` makes audio, `timing.py` places words in time, `scene.py` and `draw.py` draw one scene, `render.py` puts it together, `doctor.py` checks the computer.
- `src/tiza/skill/` is what an agent follows to make a video. It's installed with the package, so it can't link to anything outside its folder. It names no model or harness: those go in the user's `roles.md`.
- A new voice is a class with `settings` and `synthesize` in `voice.py`, added to `get_source`.
- A new language is a folder in `src/tiza/skill/languages/`, named with its code, such as `fr`. Copy `en`, write `guide.md` and `banned.txt` from scratch in the new language instead of translating them, and choose the voices in `language.toml`. Keep the guide's last section last, because the animator and the picture reviewer look for it there. Then make one short video with it, have someone who speaks the language listen to it, and put passages they approved and rejected in the guide. Set `words_per_minute` to the words in that video's script divided by its minutes of voice. The instructions and the script's format are shared, so they don't change. It has to be a language that puts spaces between words.
- New hardware is a change to `[render]` in `defaults.toml`, or in the user's `tiza.toml`.
- `examples/heating/` and `examples/calefaccion/` are complete videos, in English and Spanish. Their handouts have a sign error on purpose.
- What's deliberately not built, and when to add it, is under "First version" in `docs/superpowers/specs/2026-12-25-video-framework-design.md`.

Never print or commit an API key, and never commit course material that isn't yours.
