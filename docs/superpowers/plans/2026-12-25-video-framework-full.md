> **Don't build this.** It's the full plan before it was cut to a first version on 2026-12-25. Kept for the details of the pieces that were left for later. The plan to build is `2026-12-25-video-framework.md`.

# Explainer Video Framework Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A command-line tool plus plain-Markdown agent instructions that turn a topic and course material into a narrated, animated video.

**Architecture:** A Python package, `videokit`, does everything mechanical: it parses and checks the script, generates voice with word times, draws scenes in parallel with Manim, and joins them. Files on disk are the only state. A skill in Markdown tells any agent how to research, write, review and animate, using those commands.

**Tech Stack:** Python 3.12, uv, Manim Community 0.22.1, faster-whisper 1.2.1, num2words 0.5.14, control 0.10.2, ffmpeg, LaTeX, pytest.

**Spec:** `docs/superpowers/specs/2026-12-25-video-framework-design.md`

## Global Constraints

- Linux only. No AMD code. No Docker. No sound effects or music.
- Code, comments and command output in English. Narration, writer and Spanish-editor instructions in Spanish.
- `.env`, `subjects/*/material/`, `build/`, `output/` never go into git. Generated voice does.
- Never print an API key. The project root already has a `.env` with `GEMINI_API_KEY`.
- Skill files name no harness, model or harness-specific tool.
- Voice: model `gemini-3.8-flash-tts`, voice `es-419-advisor-10`, empty style.
- Draft: 480p, 15 fps. Final: 1080p, 30 fps.
- Shared visuals are grouped by kind, never by course or chapter.
- Expected user mistakes raise `UserError`: one clear line, exit code 1, no traceback.
- Files other steps rely on are written to a temporary name, then renamed.

## Review Focus

1. Quota runs out or the network drops halfway through the voice: finished blocks are kept, the message says how many are left, and running again resumes. (Task 7)
2. A moment's phrase appears twice in its block: the first one after the previous moment is used. (Task 2)
3. One scene crashes or hangs while others draw: the others finish, the error names the scene, and the command fails. (Task 11)
4. A render is interrupted: the next run never reuses a half-written clip. (Task 11)
5. The GPU encoder works alone but fails with several scenes at once: detection tests it at the real parallel count and falls back. (Task 8)

## File Structure

```
pyproject.toml  videokit.toml  hardware.toml  workers.toml  .gitignore
AGENTS.md  learner.md  pronunciation.es.toml
style/spanish.md  style/banned-es.txt
skills/make-video/SKILL.md  skills/make-video/roles/*.md
src/videokit/
  cli.py          argument parsing only
  project.py      root, settings, Video paths, UserError, new_video
  script.py       parse script.md into dataclasses
  check.py        script and language rules
  gates.py        outline approval, review findings, status
  align.py        word times for known text
  voice/__init__.py  contract, cache     voice/silent.py  voice/gemini.py
  timeline.py     scene timing, scene audio, subtitles
  hardware.py     encoder, parallel count, renderer, benchmark
  scene.py        Manim base scene and on-screen checks
  draw.py         runs one scene in its own process
  render.py       clip cache, parallel run, join, output checks, frame sheets
  workers.py      run a role through its configured command
  doctor.py
  visuals/style.py  plots.py  formulas.py  diagrams.py
tests/            one test_*.py per module; tests/fixtures/
```

---

### Task 1: Project and video folders

**Files:** Create `pyproject.toml`, `.gitignore`, `videokit.toml`, `src/videokit/project.py`, `src/videokit/cli.py`, `tests/test_project.py`

**Interfaces (produces):**
```python
class UserError(Exception): ...
@dataclass(frozen=True)
class Video:
    root: Path; dir: Path          # subjects/<s>/topics/<t>/<video>
    # properties: subject_dir, topic_dir, outline, approval, script, calculations,
    #             reviews, scenes, voice, build, output, slug ("<topic>-<video>")
@dataclass(frozen=True)
class Settings: voice_source: str; voice: dict[str, dict]; quality: dict[str, dict]
def find_root(start: Path | None = None) -> Path      # nearest parent with videokit.toml
def load_settings(root: Path) -> Settings
def load_env(root: Path) -> dict[str, str]            # .env, real environment wins
def slugify(name: str) -> str
def new_video(root: Path, subject: str, topic: str, video: str = "01") -> Video
def resolve_video(arg: str, root: Path) -> Video      # a path, or "subject/topic/video"
```

- [ ] **Step 1:** `git init -b main`. Write `.gitignore` before adding anything: `.env`, `subjects/*/material/`, `build/`, `output/`, `__pycache__/`, `.venv/`. Run `git status --short` and confirm `.env` isn't listed.
- [ ] **Step 2:** Write `pyproject.toml` with the versions above, `pytest` as a dev dependency, a `slow` pytest marker, and the script `video = "videokit.cli:main"`. Write `videokit.toml`:
```toml
[voice]
source = "gemini"
[voice.gemini]
model = "gemini-3.8-flash-tts"
voice = "es-419-advisor-10"
style = ""
[quality.draft]
height = 480
fps = 15
[quality.final]
height = 1080
fps = 30
```
- [ ] **Step 3: Failing tests**
```python
def test_new_video_slugs_accents_and_spaces(root):
    v = new_video(root, "Sistemas de Control", "Régimen transitorio")
    assert v.dir == root / "subjects/sistemas-de-control/topics/regimen-transitorio/01"
    assert v.scenes.is_dir() and (v.subject_dir / "material").is_dir()
    assert (v.topic_dir / "request.md").exists() and (v.subject_dir / "conventions.md").exists()
def test_new_video_never_overwrites(root):
    v = new_video(root, "a", "b"); v.script.write_text("x")
    with pytest.raises(UserError): new_video(root, "a", "b")
    assert v.script.read_text() == "x"
def test_resolve_unknown_video_lists_existing(root):
    new_video(root, "a", "b")
    with pytest.raises(UserError, match="a/b/01"): resolve_video("a/c/01", root)
```
- [ ] **Step 4:** Implement. `cli.py` adds `video new <subject> <topic> [--video 01]`; `main()` turns `UserError` into one line on stderr and exit code 1.
- [ ] **Step 5:** `uv run pytest -q` passes. Commit, including `docs/` and `tests/fixtures/`: `feat: project layout and video folders`.

### Task 2: Script parser

**Files:** Create `src/videokit/script.py`, `tests/test_script.py`, `tests/fixtures/sample/script.md`

**Interfaces (produces):**
```python
@dataclass(frozen=True)
class Moment: phrase: str; name: str; shows: str; word: int; line: int  # word = index in block.words
class Pause:  seconds: float; name: str; shows: str; line: int
class Block:  id: str; text: str; moments: tuple[Moment, ...]; pause: Pause | None; sources: tuple[str, ...]; line: int
              # property words -> list[str], the text split on whitespace
class SceneScript: number: str; name: str; blocks: tuple[Block, ...]
class Script: path: Path; scenes: tuple[SceneScript, ...]
class Problem: level: str; where: str; message: str                     # "error" | "warning"
def parse_script(path: Path) -> tuple[Script, list[Problem]]
def spoken_hash(script: Script, calculations: Path) -> str
```

Syntax. The sample fixture is exactly this scene plus a second one, `Escena 02 — LazoAbierto`, with one block and one moment:
```
# Escena 01 — Perdidas
<!-- b1 -->
Cuanto más grande es la diferencia con el exterior, más calor se pierde.
- «la diferencia» → `diferencia`: una flecha marca los grados entre adentro y afuera
- «más calor» → `calor`: crecen las flechas que salen por la pared
- pausa 2 → `pensar`: queda solo el dibujo de la habitación
Fuentes: handout p.1; calculado
```
A pause always comes after its block's speech. Valid sources are `<file stem> p.<n>`, `calculado`, and `externo <url>`.

- [ ] **Step 1: Failing tests**
```python
def test_sample_parses_clean(sample):
    s, problems = parse_script(sample); assert problems == []
    b = s.scenes[0].blocks[0]
    assert [m.name for m in b.moments] == ["diferencia", "calor"] and b.pause.seconds == 2
    assert b.words[b.moments[1].word] == "más"
def test_repeated_phrase_uses_first_after_previous_moment():
    # text: "el error sube y el error baja"; moments: «sube», «el error»
    assert block.moments[1].word == 4
def test_all_problems_reported_at_once():
    # missing phrase, out-of-order phrase, name repeated in the scene, block with no sources
    assert len([p for p in problems if p.level == "error"]) == 4 and all(p.where for p in problems)
def test_spoken_hash_ignores_moments_but_not_text_or_calculations(): ...
```
- [ ] **Step 2:** Run them, expect failure. Implement. An out-of-order phrase and a missing phrase give different messages. `where` reads `scene 01 b1 (line 14)`.
- [ ] **Step 3:** Tests pass. Commit: `feat: script parser`.

### Task 3: Script and language checks

**Files:** Create `src/videokit/check.py`, `style/banned-es.txt`, `tests/test_check.py`

**Interfaces:** Consumes `parse_script`. Produces `check_script(video: Video, script: Script, times: dict[str, float] | None) -> list[Problem]` and `video check <video>` (exit 1 on any error). `times` maps `"<scene>/<moment>"` to seconds from the start of that scene, and comes from Task 6.

| Rule | Level |
|---|---|
| `:` `;` `—` `–` in narration, except digits on both sides (`10:30`) | error |
| A phrase from `style/banned-es.txt`, ignoring case and accents | error |
| "no es X, es Y" / "no se trata de X, sino de Y" in one sentence | warning |
| Sentence over 35 words, or three in a row under 6 words | warning |
| A cited material file that doesn't exist | error |
| No `scenes/s<NN>_*.py` for a scene, once any scene file exists | error |
| Over 4.0 s with no moment, outside pauses, when `times` is given | error |

`style/banned-es.txt` starts with: cabe destacar, es importante señalar, es importante mencionar, en el fascinante mundo, la magia de, sumerjámonos, adentrémonos, acompañame, sin más preámbulos, en resumen, en definitiva, en conclusión, ¿alguna vez te preguntaste, a fin de cuentas, juega un papel, no es casualidad, y ahí está la clave.

- [ ] **Step 1:** One failing test per row, each asserting the level and that `where` names the scene and block. Add `test_time_of_day_colon_allowed` and `test_sample_script_has_no_problems`.
- [ ] **Step 2:** Implement until they pass. Commit: `feat: script checks`.

### Task 4: Approval, findings and status

**Files:** Create `src/videokit/gates.py`, `tests/test_gates.py`

**Interfaces (produces):**
```python
def approve_outline(video: Video) -> None             # approval.json: outline sha256, date
def open_findings(video: Video) -> list[Finding]      # Finding: id, role, round, where, quote, problem, severity
def accept_facts(video: Video) -> None                # reviews/facts.json: spoken_hash
def require_ready(video: Video) -> None               # raises UserError; called by voice and render
def status(video: Video) -> list[tuple[str, str]]     # (step, "done" | "next" | "blocked: why")
```
Commands: `video approve`, `video findings`, `video accept-facts`, `video status`.

Review files, one per role, so parallel workers never share a file:
```toml
# reviews/r1/fact-checker.toml
[[finding]]
id = "fc1"
where = "scene 01 b1"
quote = "exact passage"
problem = "what is wrong and why"
severity = "serious"        # or "minor"
# reviews/r1/answers.toml      [[answer]]  id, action = "fixed" | "rejected", reason
# reviews/r1/referee.toml      [[ruling]]  id, decision = "upheld" | "dismissed", reason
```
A finding is closed when it's `fixed`, when it's minor and `rejected`, or when the referee dismissed it. Otherwise it's open. Roles `fact-checker` and `picture-fact-checker` are factual.

- [ ] **Step 1: Failing tests**
```python
def test_unapproved_outline_blocks(video)
def test_outline_edited_after_approval_blocks(video)
def test_writer_cannot_close_serious_finding_by_rejecting(video)
def test_referee_dismissal_closes_it(video)
def test_accept_facts_refused_with_open_serious_factual_finding(video)
def test_open_teaching_finding_does_not_block(video)
def test_changing_narration_or_calculations_after_accept_facts_blocks(video)
def test_changing_only_a_moment_does_not_block(video)
def test_malformed_review_file_names_file_and_field(video)
def test_status_of_new_video_says_outline_is_next(video)
```
- [ ] **Step 2:** Implement until they pass. `require_ready` needs a valid approval and a `facts.json` matching the current `spoken_hash`. `status` reads files only. Commit: `feat: approval and review gates`.

### Task 5: Voice contract, cache and silent source

**Files:** Create `src/videokit/voice/__init__.py`, `src/videokit/voice/silent.py`, `pronunciation.es.toml`, `tests/test_voice.py`

**Interfaces (produces):**
```python
@dataclass(frozen=True)
class Word: start: float; end: float
@dataclass(frozen=True)
class Clip: audio: Path; duration: float; words: tuple[Word | None, ...]   # one per block.words entry
class VoiceSource(Protocol):
    name: str
    def settings(self) -> dict                         # everything that changes the sound
    def synthesize(self, text: str, out_wav: Path) -> list[Word | None] | None   # None: needs alignment
def get_source(settings: Settings, root: Path, override: str | None = None) -> VoiceSource
def voice_block(video: Video, block: Block, source: VoiceSource) -> Clip
def voice_video(video: Video, script: Script, source: VoiceSource) -> dict[tuple[str, str], Clip]   # (scene, block)
```
Command: `video voice <video> [--source silent]`. The cache is `voice/<key>.opus` (64 kbit/s) plus `voice/<key>.json`. The key is the first 16 hex digits of the sha256 of the text after pronunciation, the source name and `settings()`.

- [ ] **Step 1: Failing tests**, with a fake source that counts calls:
```python
def test_second_run_generates_nothing(video)
def test_editing_a_moment_generates_nothing(video)
def test_editing_one_sentence_regenerates_one_block(video)
def test_pronunciation_change_only_affects_blocks_that_use_it(video)
def test_pronunciation_with_a_space_is_rejected(video)     # it would break the one-to-one word match
def test_silent_source_gives_one_time_per_word(video)      # 3.0 words/s, plus 0.25 s after . , ?
def test_voice_refuses_when_not_ready(video)
```
- [ ] **Step 2:** Implement until they pass. `pronunciation.es.toml` maps whole words, for example `Nyquist = "Náikuist"`, and starts empty. Times are measured on the final opus file. Commit: `feat: voice cache and silent source`.

### Task 6: Word times and scene timeline

**Files:** Create `src/videokit/align.py`, `src/videokit/timeline.py`, `tests/test_align.py`, `tests/test_timeline.py`. Use the existing `tests/fixtures/align/`: two ElevenLabs clips with exact character times, their text, and one Gemini clip.

**Interfaces (produces):**
```python
ALIGN_OFFSET_S = 0.09
def align(audio: Path, words: list[str]) -> list[Word | None]
LEAD_IN_S, BLOCK_GAP_S, TAIL_S = 0.4, 0.35, 0.6
@dataclass(frozen=True)
class Timeline: scene: str; duration: float; moments: dict[str, float]; blocks: dict[str, tuple[float, float]]; pauses: list[tuple[float, float]]; audio: Path
def build_timeline(video: Video, scene: SceneScript, clips: dict) -> Timeline   # build/s<NN>/timeline.json, audio.wav
def write_srt(script: Script, timelines: list[Timeline], clips: dict, starts: list[float], out: Path) -> None
```

- [ ] **Step 1: Failing alignment tests** (marked `slow`)
```python
@pytest.mark.parametrize("voice", ["sarah", "george"])
def test_word_times_match_reference(voice):
    found, errors = compare(voice)              # errors: absolute seconds
    assert found >= 0.94 and median(errors) <= 0.06 and p95(errors) <= 0.20 and max(errors) <= 0.45
def test_gemini_clip_is_located_in_order(): ... # at least 0.94 found, starts never decrease
```
- [ ] **Step 2:** Implement `align`. A trial of this exact method located 143 of 150 words in the worst clip:
  1. Decode to 16 kHz mono float with ffmpeg and pass the array. Passing a path crashes with av 19.
  2. `WhisperModel("small", device="cpu", compute_type="int8")`, `language="es"`, `word_timestamps=True`, and `suppress_tokens` set to `-1` plus every token containing a digit. Don't pass `initial_prompt`: it makes the model skip the opening words.
  3. Spell out digits in the known text with `num2words(lang="es")`, compare lowercase without accents or punctuation, and match with `difflib.SequenceMatcher(autojunk=False)`.
  4. Add `ALIGN_OFFSET_S`. If a word starts inside a silence of 0.15 s or more, move it to the next sound. This targets the largest errors, 0.5 to 0.7 s, all seen right after pauses.
- [ ] **Step 3: Failing timeline tests**
```python
def test_moment_time_is_lead_in_plus_word_start()
def test_pause_delays_the_next_block_by_its_seconds()
def test_moment_uses_second_word_when_first_was_not_located()
def test_moment_with_neither_word_located_is_an_error()   # UserError names scene, block and phrase
def test_scene_audio_length_equals_duration()
def test_subtitles_use_original_spelling_and_never_overlap()  # at most 84 characters each
```
- [ ] **Step 4:** Implement until they pass. `voice_video` calls `align` when a source returns `None`. `video voice` ends by building timelines and running `check_script` with their times. Commit: `feat: word times and timeline`.

### Task 7: Gemini voice

**Files:** Create `src/videokit/voice/gemini.py`, `tests/test_gemini.py`

**Interfaces:** Produces `class GeminiSource` implementing `VoiceSource`; `synthesize` returns `None`.

Request, already tested on this account: `POST https://generativelanguage.googleapis.com/v1beta/interactions`, header `x-goog-api-key`, body
`{"model": M, "input": [{"type": "user_input", "content": [{"type": "text", "text": T}]}], "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": V}]}}`.
The audio is base64 WAV in `steps[type=model_output].content[type=audio].data`. A non-empty style goes in the text item as `"annotations": [{"type": "speech_metadata", "style": S}]`.

- [ ] **Step 1: Failing tests** against a local `http.server`:
```python
def test_per_minute_limit_waits_the_time_in_the_message()   # "limit: 3 requests per minute ... retry in 58s"
def test_daily_limit_stops_at_once()                        # "limit: 10 requests per day": no retry
def test_interrupted_run_keeps_finished_blocks_and_resumes() # message says "3 of 8 blocks left"
def test_503_retries_three_times()
def test_missing_or_rejected_key_message_never_contains_the_key()
def test_response_without_audio_is_an_error()
```
- [ ] **Step 2:** Implement with `urllib`, no SDK, one request at a time. Tests pass.
- [ ] **Step 3:** Real check: `uv run video voice` on the sample video. Expect two `.opus` files and moment times printed in order. This uses 2 of the 10 free daily requests.
- [ ] **Step 4:** Commit: `feat: gemini voice`.

### Task 8: Hardware, benchmark and doctor

**Files:** Create `src/videokit/hardware.py`, `src/videokit/doctor.py`, `hardware.toml`, `tests/test_hardware.py`

**Interfaces (produces):**
```python
@dataclass(frozen=True)
class RenderSetup: codec: str; options: dict[str, str]; pixel_format: str; parallel: int; renderer: str
ENCODERS = [("h264_nvenc", {"preset": "p5", "cq": "21"}), ("h264_qsv", {"global_quality": "21"}), ("libx264", {"crf": "20"})]
def encoder_works(codec: str, options: dict, sessions: int) -> bool   # really encodes, `sessions` at once
def detect(root: Path) -> RenderSetup                                 # hardware.toml overrides win
def benchmark(root: Path) -> None                                     # prints a table, writes hardware.toml
```
Commands: `video benchmark`, `video doctor`. No other module may name an encoder or a GPU.

- [ ] **Step 1: Failing tests**, replacing `encoder_works`:
```python
def test_order_is_nvidia_then_intel_then_cpu()
def test_encoder_failing_at_real_parallel_count_falls_back()
def test_override_in_hardware_toml_wins()
def test_unusable_override_is_an_error_not_a_silent_fallback()
```
- [ ] **Step 2:** Implement. With no `hardware.toml`, `parallel` is half the logical CPUs, limited to one per 2 GB of free memory.
- [ ] **Step 3:** `benchmark` draws a 6-second scene with a formula, axes, a moving curve and a camera move, at 1080p30. It times each working encoder, 1, 2, 4 and 8 scenes at once, and Cairo against OpenGL. It saves one frame per renderer to `build/benchmark/`. Look at both: choose OpenGL only if it's faster at the best parallel count and text, formulas and framing match.
- [ ] **Step 4:** `doctor` checks ffmpeg, the encoders, that a one-line formula really converts with latex and dvisvgm (dvisvgm can be installed and still fail to start, as on 2026-12-25), free disk space, the Gemini key (listing models only, never printing the key) and every command in `workers.toml`. It says what to install and installs nothing.
- [ ] **Step 5:** Run both commands. Commit code and results: `feat: hardware setup and benchmark`.

### Task 9: Base scene and on-screen checks

**Files:** Create `src/videokit/scene.py`, `src/videokit/draw.py`, `src/videokit/visuals/style.py`, `tests/test_scene.py`, `tests/fixtures/scenes/*.py`

**Interfaces (produces):**
```python
class VideoScene(MovingCameraScene):        # authors implement animate(self), never construct
    LEAD_S = 0.3                            # visuals start slightly before the word
    def at(self, name: str) -> None         # wait for a moment or pause
    def show(self, name: str, *animations, t: float = 0.6) -> None  # at() + play, shortened to fit before the next moment
    def remaining(self) -> float            # seconds until the next moment, or the scene's end
```
`python -m videokit.draw <job.json>` draws one scene. The job has the scene file, timeline, quality, `RenderSetup`, output path and report path. It sets Manim's `video_codec`, `pixel_format` and `video_encoder_options`, and adds the video folder to `sys.path` so scenes can `from calculations import ...`. The report is JSON: `{"problems": [{"kind", "t", "moment", "detail"}], "seconds": float}`.

Kinds: `late` (over 0.2 s after its moment), `overrun` (visuals pass the end of the audio), `overlap`, `off-frame`, `unused-moment`. A name missing from the script raises an error listing the valid ones.

Overlap, after each `play`: compare the bounding box of each visible `Text`, `MathTex` and `Tex`, taken whole, with every other one and with closed shapes such as rectangles and circles. It's a problem when they share between 2% and 95% of the text's area. Full containment is fine, as with text in a box. Lines, arrows and curves are skipped, because their boxes say nothing useful; the picture reviewers cover them. `mobject.overlap_ok = True` skips one object.

- [ ] **Step 1: Failing tests** (marked `slow`), drawing small fixtures at draft quality:
```python
def test_clean_scene_has_no_problems_and_exact_duration()   # within one frame of the timeline
@pytest.mark.parametrize("fixture,kind", [("late","late"), ("overrun","overrun"), ("overlap","overlap"), ("offframe","off-frame"), ("unused","unused-moment")])
def test_planted_problem_is_caught(fixture, kind)
def test_text_inside_box_is_not_overlap()
def test_off_frame_follows_the_moved_camera()
def test_unknown_moment_lists_valid_names()
```
- [ ] **Step 2:** Implement until they pass. `visuals/style.py` holds the only colors, fonts and text sizes. Commit: `feat: base scene with automatic checks`.

### Task 10: Shared visuals

**Files:** Create `src/videokit/visuals/plots.py`, `formulas.py`, `diagrams.py`, `tests/test_visuals.py`

**Interfaces (produces):**
```python
def plot(xs, *series, x_label: str, y_label: str, x_range=None, y_range=None) -> Plot     # Plot.axes, .curves, .labels, .marker(x, i)
def build_formula(*parts: str) -> Formula       # Formula[i] is one part; Formula.write(i) animates only it
def block_diagram(blocks: dict[str, str], links: list[tuple[str, str, str]], feedback: tuple[str, str] | None = None) -> Diagram   # Diagram["name"], Diagram.link(a, b)
```

- [ ] **Step 1: Failing tests:** curves pass through the given data points; `Formula[i]` positions match the same formula written whole; blocks in a four-block closed loop don't overlap; feedback runs below the blocks; every label stays in frame.
- [ ] **Step 2:** Implement. Save one frame of each to `build/visuals/` and look at it. Commit: `feat: shared plots, formulas and block diagrams`.

### Task 11: Render, join and frame sheets

**Files:** Create `src/videokit/render.py`, `tests/test_render.py`, `tests/fixtures/sample/scenes/`

**Interfaces (produces):**
```python
def clip_key(video: Video, scene: SceneScript, timeline: Timeline, quality: str, setup: RenderSetup) -> str
def render(video: Video, quality: str, scenes: list[str] | None, source: str | None) -> RenderResult   # .video .subtitles .problems .drawn
def frame_sheets(video: Video) -> list[Path]    # build/frames/s<NN>.png, one labeled cell per moment
```
Commands: `video render <video> [--final] [--scenes 01,03] [--source silent]`, `video frames <video>`.

The clip key covers the scene file, its script section, timeline, `calculations.py`, every file in `visuals/`, `scene.py`, quality, setup and Manim's version. Clips live at `build/clips/<key>.mp4` with their report.

- [ ] **Step 1: Failing tests** (drawing replaced by a fake, except the last two)
```python
def test_unchanged_video_draws_nothing()
def test_changing_a_moment_redraws_one_scene_and_voices_nothing()
def test_failed_scene_is_named_and_others_finish()          # exit code 1
def test_hung_scene_is_killed_and_named()                   # limit: 20 minutes, settable
def test_half_written_clip_is_never_reused()
def test_final_refuses_with_check_errors_or_without_a_clean_draft()
def test_silent_output_is_named_mudo()
def test_sample_end_to_end_silent()                         # slow: real drawing
def test_audio_and_video_lengths_match_within_one_frame()   # slow
```
- [ ] **Step 2:** Implement. One `videokit.draw` process per scene, `setup.parallel` at a time. Trim or pad each scene's audio to its clip's exact length, so sync error can't build up. Join video with `-c copy`, then loudness-normalize the audio to -16 LUFS and encode it as AAC. Names: `output/<slug>[-borrador][-mudo].mp4` and `.srt`.
- [ ] **Step 3:** After joining, check that lengths match, the last subtitle ends before the video does, and the audio isn't silent unless the source is `silent`.
- [ ] **Step 4:** `frame_sheets` takes each frame 0.8 s after its moment and labels it with Pillow. Look at the sample's sheet.
- [ ] **Step 5:** Commit: `feat: parallel cached rendering`.

### Task 12: Roles with their own command

**Files:** Create `src/videokit/workers.py`, `workers.toml`, `tests/test_workers.py`

**Interfaces:** Produces `video worker <role> --input F... --task TEXT --output F`. It sends the role file, the inputs with their names, and the task to the role's command, and saves what it prints. Next to the output it writes `<output>.meta.json` with the command, model, date and duration.

`workers.toml` ships with only this commented example:
```toml
# [writer]
# command = ["agy", "--model", "gemini-4-neon-high", "--sandbox", "--disable-slash-commands", "-p", "{prompt}"]
# model = "gemini-4-neon-high"
# timeout_minutes = 20
```
Real runs took from 6 to more than 12 minutes for a full script, so 20 is the default.

- [ ] **Step 1: Failing tests** using small shell commands:
```python
def test_output_and_metadata_are_written()
def test_failed_timed_out_or_empty_command_stops_and_keeps_previous_output()
def test_unconfigured_role_exits_3_and_says_to_use_a_fresh_worker()
def test_prompt_goes_to_stdin_without_placeholder()
def test_prompt_over_120000_bytes_as_argument_is_a_clear_error()   # Linux limits one argument to 128 KiB
```
- [ ] **Step 2:** Implement until they pass, running in an empty temporary folder with stdin closed unless used. Commit: `feat: per-role commands`.

### Task 13: Agent instructions

**Files:** Create `AGENTS.md`, `skills/make-video/SKILL.md`, `learner.md`, `style/spanish.md`, `tests/test_skill.py`, and `skills/make-video/roles/`: `researcher`, `writer`, `fact-checker`, `teacher`, `student`, `spanish-editor`, `visual-planner`, `referee`, `animator`, `visual-reviewer`, `picture-fact-checker` (`.md`)

- [ ] **Step 1: Failing tests:** SKILL.md links every role file, and every link exists; every `video ...` command mentioned exists in the CLI; no file names a harness, a model or a harness-specific tool; every reviewer role includes the findings format from Task 4.
- [ ] **Step 2:** Write `SKILL.md`, at most 200 lines, following "How a video gets made" in the spec in order. Each step gives the command, the role, its input files and the file it writes. It must state:
  - Use `video worker` for a role. If it exits with code 3, hand the role file to a fresh worker with whatever the harness offers. With no workers, do the roles one at a time, write each file before starting the next, and tell the user the reviews were less independent.
  - Run `video approve` only after the user says yes.
  - The writer fixes its own text. Nobody else edits narration.
  - What to report in the chat at the end, and how to redo one part from a comment like "I got lost at 4:10", including the note in `learner.md`.
- [ ] **Step 3:** Write the roles. Each has its goal, what it receives, what it must not see, the file it writes and its format. Take the content from the spec's reviewer table and rules. `writer.md` and `spanish-editor.md` are in Spanish. The writer first lists its ideas in order, with why each follows from the last, and writes prose only after that.
- [ ] **Step 4:** Write `style/spanish.md` in Spanish from the spec's rules. Include the "12 grados más" passage as a rejected example, with the reason. Leave a section for approved examples and one for the user's corrections (before, after, why).
- [ ] **Step 5:** Tests pass. Commit: `feat: agent workflow and roles`.

### Task 14: Prove it works

**Files:** Create `tests/fixtures/handout/handout.md`, `tests/fixtures/planted/script.md`, `docs/acceptance.md`

- [ ] **Step 1:** Write a one-page made-up handout on heating a room, with one deliberate sign error. Write the planted script with a wrong number, wrong notation, a term used before it's explained, a formula with no intuition, and a paragraph full of AI habits.
- [ ] **Step 2:** Run the reviewers on the planted script. All five mistakes must appear in the findings or in `video check`. If one is missed, fix that role's instructions and run again.
- [ ] **Step 3:** Follow `SKILL.md` alone, from request to final video, on the handout: once with workers, once without, in two harnesses if available. The sign error must be corrected in the script and reported in the chat.
- [ ] **Step 4:** Check the spec's ten "Ready when" items one by one. Record in `docs/acceptance.md` the command run and what came out, including anything that failed.
- [ ] **Step 5 (user):** Set the writer in `workers.toml` to `gemini-4-neon-high` through `agy`. In the blind comparison the user accepted Claude Opus 5.6 and Gemini 4 Neon, and found that Gemini 4 Carbon read too many numbers aloud. Give the user about one minute of narration from the handout. If they approve it, it becomes the first approved example. If not, record the corrections and repeat.
- [ ] **Step 6:** Commit: `test: acceptance run`.
