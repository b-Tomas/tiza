# English and Language Folders: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (recommended) or superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Tiza makes videos in English as well as Spanish, and a new language is one new folder.

**Architecture:** The script's first line says its language. `parse_script` puts it on every `Scene`, and the voice, the word timing and the banned phrases follow from it. The instructions are shared, in English, and only what is specific to a language lives in `src/tiza/skill/languages/<code>/`.

**Tech Stack:** Python 3.12, uv, edge-tts 7.4.2, faster-whisper 1.2.1, num2words 0.5.14, pytest. No new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-26-languages-design.md`

## Global Constraints

- Work only in this worktree, on the branch `languages`. The main folder's `src/` is in use by the series.
- Don't change `scene.py` or `draw.py`: their contents are part of every clip's cache key, so every scene would be drawn again.
- `Block.text`, `Scene.source_text` and the voices' `settings()` stay exactly the same for Spanish videos.
- Code, comments, output and shared instructions in English. Each language folder is written in its own language, and says only what is specific to it.
- Skill files name no model or harness.
- Gemini requests: only the 3 samples in Task 5 and the 2 scenes in Task 6, each after Tomás says yes.
- Before each commit, every test passes, including the slow ones. Run the test files in parallel.

## Review Focus

1. Curly apostrophes: "let’s dive in" is caught by the banned phrase "let's dive in". (Task 1)
2. The language line is missing or names an unknown language: the error says what to write, and the script's other problems are still listed. (Task 1)
3. Edge cuts the connection after sending part of the audio: the next try starts clean, with no repeated sound or words. (Task 2)
4. English numbers in digits or with a hyphen, like "30" and "twenty-two", are found in the audio. (Task 2)
5. A Spanish video from before this change asks for no voice and draws nothing. (Tasks 1 and 4)

---

### Task 1: The script's language

**Files:** Modify `src/tiza/{project,script,cli}.py`, `src/tiza/defaults.toml`, `tests/{test_script,test_timing,test_doctor}.py`. Move `src/tiza/skill/banned-es.txt` to `languages/es/banned.txt`. Create `languages/es/language.toml`, `languages/en/{language.toml,banned.txt}`.

**Interfaces (produces):**
```python
# project.py
LANGUAGES = SKILL / "languages"      # other modules read it as project.LANGUAGES, so tests can replace it
def languages() -> list[str]         # the folders' names, sorted
def load_settings() -> dict          # also has one section per language: settings["en"]["edge"]
# script.py
class Scene: number; name; blocks; source_text; language: str    # new last field, no default
def parse_script(path: Path) -> list[Scene]                      # unchanged signature
```

`es/language.toml` has `gemini = "es-419-advisor-10"`, `edge = "es-AR-TomasNeural"`, `words_per_minute = 180`. `en/language.toml` has `gemini = "en-us-tutor-1"` until Task 5, `edge = "en-US-AndrewNeural"`, `words_per_minute = 180`. `voice` and `edge_voice` stay in `defaults.toml` until Task 2.

`en/banned.txt`: let's dive in, dive into, delve, it's important to note, it's worth noting, in the fascinating world, the magic of, without further ado, buckle up, in conclusion, to sum up, in summary, have you ever wondered, at the end of the day, plays a crucial role, plays a key role, game changer, the key takeaway, a testament to, ever-evolving.

- [ ] **Step 1: Write the failing tests**

```python
ENGLISH = "Language: en\n\n# Scene 01 — Losses\nMore heat is lost.\n- «heat» → `heat`: x\n- pause 2 → `think`: x\nSources: calculated\n"

def test_the_first_line_says_the_language(tmp_path):      # writes ENGLISH and parses it
    assert scene.language == "en" and scene.blocks[0].pause == (2.0, "think")
    assert scene.source_text.startswith("# Scene 01")

def test_scripts_from_before_the_language_line_are_spanish():
    assert {s.language for s in parse_script(SAMPLE / "script.md")} == {"es"}

def test_missing_language_is_reported_with_the_other_problems():   # ENGLISH without line 1, and «heat» changed to «cold»
    assert "line 1" in message and "Language: en" in message and "«cold»" in message

def test_unknown_language_names_the_ones_there_are():     # "Language: xx"
    assert "'xx'" in message and "en, es" in message

@pytest.mark.parametrize("text", ["Let's dive in.", "Let’s dive in."])
def test_each_language_has_its_banned_phrases(text):      # an error in English; "En resumen" is fine in English
    ...

def test_check_uses_the_languages_speed(config):          # tiza.toml: [es]\nwords_per_minute = 31
    assert "about 1.0 min" in output                      # the sample has 31 words

def test_doctor_names_each_languages_corrections(ready, config):   # with es.md in the settings folder
    assert "es.md" in line and "en.md" not in line
```

- [ ] **Step 2: Run them and see them fail**, with `uv run pytest -q tests/test_script.py tests/test_doctor.py`. Expected: the new tests fail because of the missing language, not because of a mistake in the test.
- [ ] **Step 3: Implement.**
  - The language line is the first one that isn't blank, matches `Language: (\S+)`, and is lowercased.
  - Both sets of format words are accepted in every script. Messages name the English ones.
  - `_plain` in `script.py` turns `’` into `'`.
  - `doctor` lists `tiza.toml`, `roles.md` and `<code>.md` for each language.
  - `cli.WORDS_PER_MINUTE` goes away.
- [ ] **Step 4: Run every test.** Expected: all pass. Add `"es"` to the `Scene` built in `test_timing.py`.
- [ ] **Step 5: Commit** `feat: the script says its language`.

### Task 2: Voice and timing in the script's language

**Files:** Modify `src/tiza/{voice,timing,render,cli}.py`, `src/tiza/defaults.toml`, `tests/{test_voice,test_timing,test_edge,test_gemini,test_render}.py`. Create `tests/fixtures/align/edge-andrew.{mp3,json}`.

**Interfaces:**
- Consumes: `Scene.language`, `load_settings()[code]`.
- Produces:
```python
def get_source(settings: dict, language: str, name: str | None = None) -> VoiceSource
class Edge: def __init__(self, voice: str, language: str)      # settings() doesn't change
def voice_block(folder: Path, block: Block, source: VoiceSource, language: str) -> Clip
def locate(audio: Path, words: list[str], language: str) -> list[float | None]
def match_words(words: list[str], heard: list[tuple[str, float]], language: str) -> list[float | None]
```
`voice_video(folder, scenes, source)` keeps its signature and takes the language from each scene. `language` has no default anywhere: forgetting it has to fail instead of using the wrong voice.

- [ ] **Step 1: Write the failing tests**

```python
def test_hyphenated_numbers_are_found():
    heard = [("It's", 0.1), ("twenty", 0.5), ("-two", 0.7), ("degrees", 1.0)]
    assert match_words(["It's", "twenty-two", "degrees"], heard, "en") == [0.1, 0.5, 1.0]

def test_digits_are_said_in_the_scripts_language():
    assert match_words(["30", "degrees"], [("thirty", 0.1), ("degrees", 0.5)], "en") == [0.1, 0.5]

def test_each_language_has_its_voice(config):
    assert get_source(load_settings(), "es", "edge").settings() == {"source": "edge", "voice": "es-AR-TomasNeural"}
    assert get_source(load_settings(), "es").settings()["voice"] == "es-419-advisor-10"
    assert get_source(load_settings(), "en", "edge").settings()["voice"] == "en-US-AndrewNeural"
    # and with [en]\nedge = "en-GB-OliverNeural" in tiza.toml, that one

def test_words_are_located_in_the_scripts_language():     # a source without word times and an English script
    assert asked == ["en"]                                # what the replaced `locate` received

def test_a_cut_connection_is_tried_again_from_the_start(service, tmp_path):
    service.cuts = 2                                      # each cut sends the sound and one word, then raises
    # the third try is complete: every word has its time, and the file has the size of one reply
    assert waits == [1, 2]

def test_an_edge_service_that_keeps_failing_is_a_clear_error():    # 4 tries
    assert waits == [1, 2, 4]                             # and UserError matches "Microsoft"

@pytest.mark.slow
def test_word_times_match_reference_in_english():         # edge-andrew: about 20 s, with "twenty-two" in it
    assert located / len(words) >= 0.94 and median(errors) <= 0.08
```
In `test_render.py`, the names become `calor-01-draft-silent.mp4`, `-draft` and `-silent`.

- [ ] **Step 2: Run them and see them fail**, with `uv run pytest -q tests/test_timing.py tests/test_voice.py tests/test_edge.py tests/test_render.py -m "not slow"`.
- [ ] **Step 3: Implement.** `_spoken` uses `re.findall(r"\d+|[^\d-]+", word)` and `re.split(r"[\s-]+", text)`. Each try at Edge opens the file again and starts with no words. `voice` and `edge_voice` leave `defaults.toml`, whose first comment shows how to change a language's voice.
- [ ] **Step 4: Run every test**, slow ones included. Expected: all pass, and the two Spanish listening tests keep their limits.
- [ ] **Step 5: Commit** `feat: voice and word times in the script's language`.

### Task 3: Shared instructions and the language folders

**Files:** Create `skill/narration.md`, `languages/en/guide.md`. Move `skill/spanish.md` to `languages/es/guide.md` and `skill/roles/spanish-editor.md` to `skill/roles/language-editor.md`. Modify `skill/SKILL.md`, `skill/roles/{writer,language-editor,teacher,animator,picture-reviewer}.md`, `AGENTS.md`, `README.md` (links only), `tests/test_skill.py`.

**Interfaces:** Consumes `project.LANGUAGES`, `languages()`, `parse_script`.

- [ ] **Step 1: Write the failing tests**
  - For each language: its three files exist and nothing else does. `language.toml` has exactly the three keys. Its code is in `num2words.CONVERTER_CLASSES` and `faster_whisper.tokenizer._LANGUAGE_CODES`.
  - The example in the shared `writer.md` is a valid script.
  - `test_a_new_language_is_only_a_folder`: copies the folders to a temporary place, adds `fr/` with its own voices, speed and banned phrase, and replaces `project.LANGUAGES`. A French script then passes `tiza check`, its banned phrase is an error, `get_source(load_settings(), "fr", "edge")` uses its voice, and `doctor` lists `fr.md`.
  - `ROLES` has `language-editor` instead of `spanish-editor`. Every role is still shared.
- [ ] **Step 2: Run them and see them fail**, with `uv run pytest -q tests/test_skill.py`.
- [ ] **Step 3: Write the shared files, in English.**
  - `narration.md`: the rules of `spanish.md` that hold for any language.
  - `writer.md`: the current one's content, and the `Language:` line. Write directly in the video's language, never draft in English and translate.
  - `language-editor.md`: the current one's content. Report what sounds translated, or written by an AI.
- [ ] **Step 4: Write each guide, in its language, with only what's specific to it.**
  - Spanish: who it should sound like, connectors, common verbs, "vos", phrases to avoid, what sounds translated from English, the approved and rejected examples unchanged, and what goes on screen (decimal comma, labels in lowercase, function names as the course writes them).
  - English: the same sections. Contractions, American spelling, "we" by default and "you" rarely, and a decimal point on screen. Its examples wait until Tomás approves the demo's narration.
- [ ] **Step 5: Change the other shared files.**
  - `SKILL.md`: the video is in the user's language unless they ask for another. If there's no folder for it, say which ones exist and let them choose. The outline says the language. If the material is in another language, `conventions.md` gives each term in the video's language. The writer, the language editor and the teacher get `narration.md`, the language's `guide.md` and the user's own `<code>.md`. The animators and the picture reviewer get `guide.md`.
  - `animator.md` and `picture-reviewer.md`: text on screen is in the video's language and follows the guide.
  - `AGENTS.md`: the paragraph on adding a language.
- [ ] **Step 6: Compare the two sets of instructions.** The writer does the script of `examples/calefaccion` from its outline twice with the old instructions (from `c4ff837`) and twice with the new ones. A fresh Spanish editor reviews the four with neutral names. If the new ones are worse, show Tomás both and stop this task there.
- [ ] **Step 7: Run every test.** Expected: all pass, and `grep -rn "spanish\|banned-es" src tests README.md AGENTS.md` finds nothing that names an old file.
- [ ] **Step 8: Commit** `feat: a folder per language, with English`.

### Task 4: The series' videos don't change

**Files:** none in the repo. A script in the chat's scratch folder.

- [ ] **Step 1:** Copy `laplace`, `modelado` and `respuesta-temporal` from the main folder's `sc1/` to a temporary folder. The originals are only read.
- [ ] **Step 2:** On each copy, run `tiza check`, and `voice` and `render` with `--voice edge`. On `laplace`, also with Gemini's voice and `--final`. `GEMINI_API_KEY` is set to nothing, so a request would fail instead of spending the quota.
- [ ] **Step 3:** Compare the lists of files in `voice/` and `build/clips/` before and after. Expected: no new files, so 0 voice requests and 0 scenes drawn. If there are any, find out why before going on.
- [ ] **Step 4:** Do the same on a copy of `examples/calefaccion`. Then add `Language: es` to that demo's script, in the repo, and see that nothing gets drawn or voiced either. Delete the copies and commit `docs: the Spanish demo says its language`.

### Task 5: The English Gemini voice

**Needs Tomás:** a yes to using 3 Gemini requests, and then a choice. It can happen at any time before Task 6's last voice. The series comes first: read `sc1/voz.md` before asking for any, and use only what's left of the day's 10. The samples can be made on different days.

- [ ] **Step 1:** Make one paragraph of about 80 words, in the guide's style, with `algieba`, `en-us-tutor-1` and `en-us-sola`. Save them in the chat's scratch folder, and note the 3 requests in the series' `sc1/voz.md`.
- [ ] **Step 2:** Tomás picks one. Put it in `en/language.toml`, with `words_per_minute` measured on that sample and rounded to the nearest 10.
- [ ] **Step 3: Commit** `feat: the English voice`.

### Task 6: The English demo

**Files:** Create `examples/heating/handout.md` and everything under `examples/heating/tiza/`.

- [ ] **Step 1:** Write `handout.md` in English with the content of the Spanish one, including the wrong sign. Follow `SKILL.md` from step 1, with a worker for each role, and the writer through the command in the user's `roles.md`. The calculations and drawings start from the Spanish demo's.
- [ ] **Step 2:** Outline, script, and review rounds until nothing serious is left. The new instructions are being tried here for the first time: if a role misunderstands one, fix the instruction and not only the script.
- [ ] **Step 3: Stop.** Show Tomás the outline and the narration together. Go on once they approve it.
- [ ] **Step 4:** Draw it with Edge's voice, and repeat the picture review until nothing serious is left.
- [ ] **Step 5:** Once the voice is chosen, and with Tomás's yes to 2 more requests, run `tiza voice` and `tiza render`. Do one more picture review, then `--final`.
- [ ] **Step 6: Stop.** Tomás watches it. Commit `docs: the English demo`, with the voice but not the video.

### Task 7: README, review and merge

**Files:** Modify `README.md`, `docs/demo.png`, `src/tiza/skill/languages/en/guide.md`.

- [ ] **Step 1:** Put two approved passages from the demo in the English guide, and one that the reviews rejected, with the reason.
- [ ] **Step 2:** `README.md`: videos can be in English or Spanish. The English demo is the main one, with its own `docs/demo.png`, and the Spanish one is linked. The preferences table has `en.md` and `es.md`. The longest videos are now about nine minutes, not 74 seconds.
- [ ] **Step 3:** Run every test. Then a fresh reviewer reads the whole branch against the design, with this plan's Review Focus. Fix what's serious, each with a test that failed first. Commit and push.
- [ ] **Step 4: Stop.** Ask Tomás to confirm that no video of the series is in progress and that the branch can be merged.
- [ ] **Step 5:** Merge into `main` and push. In the main folder, in the same sitting, change `sc1/subtitular.py` (`-silent` and `-draft`, lines 63 and 87) and `sc1/escena.py` (`get_source` now takes the language). `GUIA.md` names none of the files that change. Run `sc1/escena.py` on a finished scene to see that it draws nothing new.
