# Tiza

Makes narrated, animated explainer videos from a topic and course material. Agents research, write, review and animate. The `tiza` command does the mechanical part.

**To make a video, don't work in this folder.** Follow "If you're an agent" in [README.md](README.md). The rest of this file is for changing Tiza itself.

## Commands

- `tiza doctor`: say what this computer still needs, and where the instructions are.
- `tiza check <folder>`: check `script.md` and report every problem.
- `tiza voice <folder>`: generate the missing voice and time every moment.
- `tiza render <folder>`: draw what changed and make a draft. `--final` makes the full-quality video.
- `--silent` on the last two uses silence instead of the voice, and spends no requests.

To run them from this code, put `uv run` in front. The free voice allows 3 requests a minute and 10 a day. Each scene is one request, plus one for each pause that isn't at its end.

## Working on the code

- Python 3.12 with `uv`. Tests: `uv run pytest -q -m "not slow"`, and `uv run pytest -q` before committing.
- `project.py` reads settings and keys, `script.py` parses and checks, `voice.py` makes audio, `timing.py` places words in time, `scene.py` and `draw.py` draw one scene, `render.py` puts it together, `doctor.py` checks the computer.
- `src/tiza/skill/` is what an agent follows to make a video. It's installed with the package, so it can't link to anything outside its folder. It names no model or harness: those go in the user's `roles.md`.
- A new voice is a class with `settings` and `synthesize` in `voice.py`, added to `get_source`.
- New hardware is a change to `[render]` in `defaults.toml`, or in the user's `tiza.toml`.
- `examples/calefaccion/` is a complete video. Its handout has a sign error on purpose.
- What's deliberately not built, and when to add it, is under "First version" in `docs/superpowers/specs/2026-12-25-video-framework-design.md`.

**If `dvisvgm` can't find a library:** a system update can replace a library that `dvisvgm` still expects under its old name, and then no formula can be drawn. `tiza doctor` shows which one. Until the system fixes it, put a link with the old name in `~/.config/tiza/lib/`, which Tiza looks in first. On 2026-12-25 it was this one. Delete it once `dvisvgm --version` works by itself.

```
mkdir -p ~/.config/tiza/lib && ln -s /usr/lib/libwoff2enc.so ~/.config/tiza/lib/libwoff2enc.so.1.0.2
```

Never print or commit an API key, and never commit course material that isn't yours.
