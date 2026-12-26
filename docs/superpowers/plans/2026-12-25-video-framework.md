# Explainer Video Framework: First Version

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (recommended) or superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Three commands plus plain-Markdown agent instructions that turn a topic and course material into a narrated, animated video.

**Architecture:** A Python package, `videokit`, does the mechanical part: it parses and checks the script, generates voice with word times, draws scenes in parallel with Manim, and joins them. Files on disk are the only state. A Markdown skill tells any agent how to research, write, review and animate.

**Tech Stack:** Python 3.12, uv, Manim Community 0.22.1, faster-whisper 1.2.1, num2words 0.5.14, ffmpeg, LaTeX, pytest.

**Spec:** `docs/superpowers/specs/2026-12-25-video-framework-design.md`. Its "First version" section says what's in and what waits, and wins over the rest of the document.

## Global Constraints

- Linux only. No AMD code. No Docker.
- Code, comments and command output in English. Narration, writer and Spanish-editor instructions in Spanish.
- `.env`, `subjects/*/material/`, `build/`, `output/`, `.local-lib/` never go into git. Generated voice does.
- Never print an API key. The project root already has a `.env` with `GEMINI_API_KEY`.
- Skill files name no harness, model or harness-specific tool. `AGENTS.md` may name a role's command.
- Voice: model `gemini-3.8-flash-lite-tts`, voice `es-419-advisor-10`, no style. Free tier: 3 requests a minute, 10 a day.
- Draft: 480p, 15 fps. Final: 1080p, 30 fps.
- Expected user mistakes raise `UserError`: one clear line, exit code 1, no traceback.
- Voice files and clips are written to a temporary name, then renamed.
- Nothing from the spec's "Later" list gets built, even partly.

## Review Focus

1. The daily voice limit or the network fails halfway: finished blocks are kept, the message says how many are left, and running again resumes. (Task 3)
2. A moment's phrase appears twice in its block: the first one after the previous moment is used. (Task 1)
3. A moment's phrase can't be found in the audio: an error naming scene and phrase, never a guessed time. (Task 2)
4. One scene crashes or hangs while others draw: the others finish, the error names the scene, and the command fails. (Task 5)
5. A render is interrupted: the next run never reuses a half-written clip. (Task 5)

## File Structure

```
pyproject.toml  videokit.toml  .gitignore  AGENTS.md
style/spanish.md  style/banned-es.txt
skills/make-video/SKILL.md  skills/make-video/roles/*.md
src/videokit/
  cli.py       check, voice, render: argument parsing only
  project.py   settings, .env, UserError
  script.py    parse script.md, check it
  voice.py     VoiceSource, silent and Gemini sources, cache
  timing.py    word times, scene timeline and audio
  scene.py     Manim base scene, colors, text sizes
  draw.py      draws one scene in its own process
  render.py    clip cache, parallel run, join, frames
tests/         one test_*.py per module; tests/fixtures/
```

A video is any folder with a `script.md`. The agent creates it as `subjects/<subject>/topics/<topic>/<video>/`. Commands take its path.

---

### Task 1: Project and script

**Files:** Create `pyproject.toml`, `.gitignore`, `videokit.toml`, `style/banned-es.txt`, `src/videokit/{project,script,cli}.py`, `tests/test_script.py`, `tests/fixtures/sample/script.md`

**Interfaces (produces):**
```python
class UserError(Exception): ...
def load_settings() -> dict                      # nearest parent videokit.toml, plus "root": Path
def load_env(root: Path) -> dict[str, str]       # .env; the real environment wins
@dataclass(frozen=True)
class Moment: phrase: str; name: str; word: int  # word = index in block.words
class Block:  text: str; moments: tuple[Moment, ...]; pause: tuple[float, str] | None   # seconds, name
              # property words -> list[str], the text split on whitespace
class Scene:  number: str; name: str; blocks: tuple[Block, ...]; source_text: str        # its section of script.md
def parse_script(path: Path) -> list[Scene]      # raises UserError listing every problem at once, with line numbers
```
Command: `video check <folder>`.

`videokit.toml`:
```toml
[voice]
source = "gemini"
model = "gemini-3.8-flash-lite-tts"
voice = "es-419-advisor-10"
[render]              # the only place that names an encoder
parallel = 6
codec = "libx264"
options = { crf = "20" }
```

Script syntax. The sample fixture is this scene plus a second one, `Escena 02 — LazoAbierto`, with one moment and no pause:
```
# Escena 01 — Perdidas
Cuanto más grande es la diferencia con el exterior, más calor se pierde.
- «la diferencia» → `diferencia`: una flecha marca los grados entre adentro y afuera
- «más calor» → `calor`: crecen las flechas que salen por la pared
- pausa 2 → `pensar`: queda solo el dibujo de la habitación
Por eso la calefacción nunca puede apagarse del todo.
- «apagarse» → `apagarse`: el calefactor baja, pero no llega a cero
Fuentes: handout p.1; calculado
```
Paragraphs and their moments may alternate. Everything up to a pause, or to the end of the scene, is one block, and one block is one voice request.

- [ ] **Step 1:** `git init -b main`. Write `.gitignore` first. Run `git status --short` and confirm `.env` isn't listed.
- [ ] **Step 2: Failing tests**
```python
def test_sample_parses(sample):
    a, b = parse_script(sample)
    assert len(a.blocks) == 2 and a.blocks[0].pause == (2.0, "pensar")
    assert a.blocks[0].words[a.blocks[0].moments[1].word] == "más"
def test_repeated_phrase_uses_first_after_previous_moment():
    # text: "el error sube y el error baja"; moments: «sube», «el error»
    assert block.moments[1].word == 4
def test_all_problems_reported_at_once():
    # phrase not in the text, phrase out of order, moment name repeated in the scene, scene with no sources
    with pytest.raises(UserError) as e: parse_script(path)
    assert str(e.value).count("line ") == 4
def test_colon_semicolon_and_dash_in_narration_are_problems(): ...   # "10:30" is allowed
def test_banned_phrase_ignores_case_and_accents(): ...
```
- [ ] **Step 3:** Implement. `banned-es.txt` starts with: cabe destacar, es importante señalar, es importante mencionar, en el fascinante mundo, la magia de, sumerjámonos, adentrémonos, sin más preámbulos, en resumen, en definitiva, en conclusión, alguna vez te preguntaste, a fin de cuentas, juega un papel, no es casualidad, y ahí está la clave.
- [ ] **Step 4:** Tests pass. Commit, including `docs/` and `tests/fixtures/`: `feat: project and script`.

### Task 2: Voice contract, word times and timeline

**Files:** Create `src/videokit/voice.py`, `src/videokit/timing.py`, `tests/test_voice.py`, `tests/test_timing.py`. Use the existing `tests/fixtures/align/`.

**Interfaces (produces):**
```python
class VoiceSource(Protocol):                               # voice.py
    def settings(self) -> dict                             # everything that changes the sound
    def synthesize(self, text: str, out_wav: Path) -> list[float | None] | None
        # start of each word if the source knows them; None means they get located in the audio
@dataclass(frozen=True)
class Clip: audio: Path; duration: float; words: tuple[float | None, ...]
def voice_block(folder: Path, block: Block, source: VoiceSource) -> Clip     # cached

def locate(audio: Path, words: list[str]) -> list[float | None]              # timing.py
LEAD_IN_S, TAIL_S = 0.4, 0.6
@dataclass(frozen=True)
class Timeline: scene: str; duration: float; moments: dict[str, float]; audio: Path   # pauses are moments too
def build_timeline(folder: Path, scene: Scene, clips: list[Clip]) -> Timeline   # build/s<NN>.json and .wav
```
Command: `video voice <folder> [--silent]`. Cache: `voice/<key>.opus` and `.json`, where the key is a hash of the text and `settings()`.

- [ ] **Step 1: Failing tests**
```python
def test_second_run_generates_nothing()
def test_editing_a_moment_generates_nothing()
def test_editing_one_sentence_regenerates_one_block()
def test_silent_source_times_every_word()                  # silence, 3 words per second
@pytest.mark.parametrize("voice", ["sarah", "george"])     # slow
def test_word_times_match_reference(voice):                # exact character times are in the .json files
    assert found >= 0.94 and median(errors) <= 0.06 and p95(errors) <= 0.20
def test_long_lite_clip():                                 # slow: gemini-lite-long, 4 minutes
    assert found >= 0.96 and starts == sorted(starts)
def test_moment_time_is_lead_in_plus_word_start()
def test_pause_delays_what_follows_by_its_seconds()
def test_moment_uses_its_second_word_when_the_first_was_not_located()
def test_moment_with_neither_word_located_is_an_error()    # names scene and phrase
```
- [ ] **Step 2:** Implement `locate`. A trial of this method located 143 of 150 words in the worst short clip and 711 of 726 in the long one:
  1. Decode to 16 kHz mono float with ffmpeg and pass the array. Passing a path crashes with av 19.
  2. `WhisperModel("small", device="cpu", compute_type="int8")`, `language="es"`, `word_timestamps=True`, and `suppress_tokens` set to `-1` plus every token containing a digit. No `initial_prompt`: it makes the model skip the opening words.
  3. Spell out digits in the known text with `num2words(lang="es")`, compare lowercase without accents or punctuation, and match with `difflib.SequenceMatcher(autojunk=False)`.
  4. Add 0.09 s, the measured bias.
- [ ] **Step 3:** Implement the rest until tests pass. Commit: `feat: voice contract, word times and timeline`.

### Task 3: Gemini voice

**Files:** Modify `src/videokit/voice.py`. Create `tests/test_gemini.py`

**Interfaces:** Produces `class Gemini` implementing `VoiceSource`; `synthesize` returns `None`.

Request, already used on this account: `POST https://generativelanguage.googleapis.com/v1beta/interactions`, header `x-goog-api-key`, body
`{"model": M, "input": [{"type": "user_input", "content": [{"type": "text", "text": T}]}], "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": V}]}}`.
The audio is base64 WAV in `steps[type=model_output].content[type=audio].data`.

- [ ] **Step 1: Failing tests** against a local `http.server`:
```python
def test_per_minute_limit_waits_and_continues()               # "limit: 3 requests per minute ... retry in 58s"
def test_daily_limit_stops_keeps_finished_blocks_and_resumes() # "limit: 10 requests per day"; says "3 of 8 blocks left"
def test_503_retries_three_times()
def test_error_messages_never_contain_the_key()
```
- [ ] **Step 2:** Implement with `urllib`, one request at a time. Tests pass.
- [ ] **Step 3:** Real check: `uv run video voice tests/fixtures/sample`. Expect three `.opus` files and moment times printed in order. Uses 3 of the day's 10 requests.
- [ ] **Step 4:** Commit: `feat: gemini voice`.

### Task 4: Scenes synced to the voice

**Files:** Create `src/videokit/scene.py`, `src/videokit/draw.py`, `tests/test_scene.py`, `tests/fixtures/sample/scenes/s01_perdidas.py`, `s02_lazo_abierto.py`

**Interfaces (produces):**
```python
class VideoScene(MovingCameraScene):        # authors implement animate(self), never construct
    def at(self, name: str) -> None         # wait for a moment or pause, 0.3 s early
    def show(self, name: str, *animations, t: float = 0.6) -> None   # at() + play, shortened to fit before the next moment
    def remaining(self) -> float            # seconds until the next moment, or the scene's end
```
`python -m videokit.draw <job.json>` draws one scene and writes the clip plus a list of problems. The job has the scene file, timeline, size, fps, codec, options and output path. The video folder goes on `sys.path`, so scenes can `from calculations import ...`. The base scene waits until the timeline's duration at the end.

- [ ] **Step 1: Failing tests** (slow, draft quality, small fixtures)
```python
def test_scene_lasts_as_long_as_its_timeline()       # within one frame
def test_late_visual_is_reported()                   # over 0.2 s after its moment; names it and says by how much
def test_visuals_past_the_audio_are_reported()
def test_unknown_moment_is_an_error_listing_valid_names()
```
- [ ] **Step 2:** Implement. `scene.py` also holds the shared colors and text sizes. Scenes use only what ManimGX also supports: no imports from Manim's internal modules and no custom LaTeX packages.
- [ ] **Step 3:** The sample's first scene includes a formula. On this machine `dvisvgm` 3.6.1 doesn't start, because it needs `libwoff2enc.so.1.0.2` and the system has 1.0.3. Link the installed one under the old name in `.local-lib/`, and have `render.py` add that folder to `LD_LIBRARY_PATH` for drawing when it exists. Delete it once `dvisvgm --version` works without it.
- [ ] **Step 4:** Tests pass. Commit: `feat: scenes synced to the voice`.

### Task 5: Render

**Files:** Create `src/videokit/render.py`, `tests/test_render.py`

**Interfaces (produces):** `render(folder: Path, final: bool, silent: bool) -> Path`
Command: `video render <folder> [--final] [--silent]`. It generates any missing voice first.

Clips are cached at `build/clips/<key>.mp4`. The key covers the scene file, the scene's section of the script, its timeline, `calculations.py`, `scene.py`, quality and the `[render]` settings except `parallel`.

- [ ] **Step 1: Failing tests** (drawing replaced by a fake, except the last)
```python
def test_unchanged_video_draws_nothing()
def test_changing_a_moment_redraws_one_scene_and_voices_nothing()
def test_failed_or_hung_scene_is_named_and_others_finish()   # exit code 1; limit 20 minutes per scene
def test_half_written_clip_is_never_reused()
def test_final_refuses_while_a_scene_has_problems()
def test_sample_end_to_end_silent()                          # slow: audio and picture lengths match within a frame
```
- [ ] **Step 2:** Implement. One `videokit.draw` process per scene, `parallel` at a time. Trim or pad each scene's audio to its clip's length, join with `-c copy`, then normalize the audio to -16 LUFS. Output: `output/<topic>-<video>[-borrador][-mudo].mp4`.
- [ ] **Step 3:** A draft also writes one image per moment, 0.8 s after it, to `build/frames/s<NN>-<moment>.png`. Look at the sample's.
- [ ] **Step 4:** Time six copies of the sample scene at 1080p, once each with `libx264` and `h264_nvenc`, at `parallel` 4 and 8. Put the fastest in `videokit.toml`, with a comment giving the four times. In one earlier run NVENC used 60% less CPU, but was slower alone and made files 7 times bigger, so set a quality that gives a similar size.
- [ ] **Step 5:** Commit: `feat: parallel cached rendering`.

### Task 6: Agent instructions

**Files:** Create `AGENTS.md`, `skills/make-video/SKILL.md`, `style/spanish.md`, `tests/test_skill.py`, and `skills/make-video/roles/`: `researcher`, `writer`, `fact-checker`, `teacher`, `spanish-editor`, `animator`, `picture-reviewer` (`.md`)

- [ ] **Step 1: Failing tests:** every role file is linked from SKILL.md and every link exists; every `video ...` command mentioned exists; no file under `skills/` names a harness or a model.
- [ ] **Step 2:** Write `SKILL.md`, at most 150 lines: request, research, outline, **stop until the user approves the outline**, script and `calculations.py`, review rounds, voice, scenes, draft, picture review, final, report in the chat. Each step gives the role, its input files and the file it writes. It must also say:
  - Hand each role to a fresh worker with whatever the harness offers. If `AGENTS.md` gives a command for that role, run that command instead. With no workers, do the roles one at a time, saving each result before the next.
  - Reviewers write `reviews/r<N>-<role>.md`: exact passage, problem, serious or minor. The writer answers each one in the same file. Stop when nothing serious is left, or after three rounds.
  - Don't generate voice while a serious factual finding is open. Remove the claim, or ask the user.
  - Mistakes in the material: teach the correct version, and list them only in the chat.
- [ ] **Step 3:** Write the roles from the spec's reviewer table. `teacher` also does the student's job, reporting the first point where the user would get lost. `picture-reviewer` looks at every frame for overlaps, text outside the frame, and formulas or curves that don't match the script. `writer` and `spanish-editor` are in Spanish. `writer` lists its ideas in order, with why each follows from the last, before any prose. It aims for 6 to 8 scenes and at most 2 pauses in 10 minutes, so a video fits in one day of free voice.
- [ ] **Step 4:** Write `style/spanish.md` in Spanish from the spec's rules, with the "12 grados más" passage as a rejected example and a section for approved ones.
- [ ] **Step 5:** `AGENTS.md` points to the skill and sets the writer's command: `agy --model gemini-4-neon-high --sandbox --disable-slash-commands -p "$(cat prompt.md)"`, with a 20-minute limit.
- [ ] **Step 6:** Tests pass. Commit: `feat: agent workflow and roles`.

### Task 7: Prove it works

**Files:** Create `tests/fixtures/handout/handout.md`, `docs/acceptance.md`

- [ ] **Step 1:** Write a one-page made-up handout on heating a room, with one deliberate sign error.
- [ ] **Step 2:** Follow `SKILL.md` alone, from request to final video of about one minute, with the real voice. The sign error must be corrected in the script and reported in the chat.
- [ ] **Step 3:** Change one moment, then one sentence. Confirm that the first redraws one scene with no voice request, and the second makes one request.
- [ ] **Step 4:** Record in `docs/acceptance.md` what was run and what came out, including anything that failed. Commit: `test: acceptance run`.
- [ ] **Step 5 (user):** The user watches it. What they approve or correct goes into `style/spanish.md`.
