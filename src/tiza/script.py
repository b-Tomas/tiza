"""Parse and check script.md, the source of truth for what a video says and shows."""

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from tiza import project
from tiza.project import UserError

LANGUAGE = re.compile(r"Language: (\S+)")
# The Spanish words are the ones used before scripts said their language.
SCENE = re.compile(r"# (?:Scene|Escena) (\d+) [—–-] (\S.*)")
MOMENT = re.compile(r"- «(.+?)» → `([\w-]+)`: \S")
PAUSE = re.compile(r"- (?:pause|pausa) (\d+(?:[.,]\d+)?) → `([\w-]+)`: \S")
SOURCES = re.compile(r"(?:Sources|Fuentes):\s*\S")
FORBIDDEN = re.compile(r"[;—–]|(?<!\d):|:(?!\d)")


@dataclass(frozen=True)
class Moment:
    phrase: str
    name: str
    word: int  # index in Block.words


@dataclass(frozen=True)
class Block:
    """Narration up to a pause or the end of the scene. One block is one voice request."""

    text: str
    moments: tuple[Moment, ...]
    pause: tuple[float, str] | None  # seconds and name

    @property
    def words(self) -> list[str]:
        return self.text.split()


@dataclass(frozen=True)
class Scene:
    number: str
    name: str
    blocks: tuple[Block, ...]
    source_text: str
    language: str  # the script's, the same in every scene


def parse_script(path: Path) -> list[Scene]:
    """Return the scenes, or raise one UserError that lists every problem."""
    if not path.exists():
        raise UserError(f"{path} doesn't exist")
    lines = path.read_text().splitlines()
    problems: list[str] = []
    starts = [i for i, line in enumerate(lines) if line.startswith("# ")]
    language, after = _language(lines, problems)
    for i, line in enumerate(lines[after : starts[0] if starts else len(lines)], after + 1):
        if line.strip():
            problems.append(f"line {i}: text before the first scene")
            break
    banned = _banned_phrases(language)
    scenes = [
        _parse_scene(lines[a:b], a + 1, language, banned, problems)
        for a, b in zip(starts, [*starts[1:], len(lines)])
    ]
    if not scenes:
        problems.append("line 1: no scenes; a scene starts with '# Scene 01 — Name'")
    numbers = [s.number for s in scenes]
    for start, number in zip(starts, numbers):
        if numbers.count(number) > 1:
            problems.append(f"line {start + 1}: scene number {number} is used more than once")
    if problems:
        raise UserError(f"{path} has problems:\n" + "\n".join(f"  {p}" for p in problems))
    return scenes


def _language(lines: list[str], problems: list[str]) -> tuple[str, int]:
    """The script's language, or "" if it doesn't say a valid one, and how many lines that took."""
    first = next((i for i, line in enumerate(lines) if line.strip()), 0)
    line = lines[first].strip() if lines else ""
    if line.startswith("# Escena"):
        return "es", first  # made before scripts said their language
    known = project.languages()
    if not (m := LANGUAGE.fullmatch(line)):
        problems.append(f"line 1: the script starts with the video's language, like 'Language: en'; there are {', '.join(known)}")
        return "", first
    language = m[1].lower()
    if language not in known:
        problems.append(f"line {first + 1}: there's no language '{language}'; there are {', '.join(known)}")
        language = ""
    return language, first + 1


def _parse_scene(lines: list[str], first: int, language: str, banned: list[str], problems: list[str]) -> Scene:
    header = SCENE.fullmatch(lines[0].strip())
    if not header:
        problems.append(f"line {first}: expected '# Scene 01 — Name'")
    blocks: list[Block] = []
    paragraphs: list[str] = []
    moments: list[Moment] = []
    names: set[str] = set()
    paragraph_start = 0  # index of the current paragraph's first word in the block
    new_paragraph = True
    sources = False

    def use_name(name: str, n: int) -> None:
        if name in names:
            problems.append(f"line {n}: the name `{name}` is already used in this scene")
        names.add(name)

    def close(pause: tuple[float, str] | None) -> None:
        blocks.append(Block("\n\n".join(paragraphs), tuple(moments), pause))
        paragraphs.clear()
        moments.clear()

    for n, line in enumerate((x.strip() for x in lines[1:]), first + 1):
        if not line or line.startswith("<!--"):
            new_paragraph = True
        elif sources:
            problems.append(f"line {n}: nothing goes after a scene's sources, and here is: {line[:60]}")
        elif SOURCES.match(line):
            sources = True
        elif m := MOMENT.match(line):
            new_paragraph = True
            use_name(m[2], n)
            words = " ".join(paragraphs).split()
            after = moments[-1].word + 1 if moments else 0
            word = _find(m[1], words, max(after, paragraph_start))
            if word is None:
                early = _find(m[1], words, 0) is not None
                problems.append(
                    f"line {n}: «{m[1]}» "
                    + ("comes before the moment above it" if early else "isn't in the text above it")
                )
            else:
                moments.append(Moment(m[1], m[2], word))
        elif m := PAUSE.match(line):
            new_paragraph = True
            use_name(m[2], n)
            if paragraphs:
                close((float(m[1].replace(",", ".")), m[2]))
            else:
                problems.append(f"line {n}: a pause needs narration before it")
        elif line.startswith(("- ", "#")):
            problems.append(f"line {n}: not a moment or a pause: {line}")
        else:
            _check_wording(line, n, banned, problems)
            if new_paragraph or not paragraphs:
                paragraph_start = len(" ".join(paragraphs).split())
                paragraphs.append(line)
            else:
                paragraphs[-1] += " " + line
            new_paragraph = False
    if paragraphs:
        close(None)
    if not blocks:
        problems.append(f"line {first}: the scene has no narration")
    if not sources:
        problems.append(f"line {first}: the scene has no 'Sources:' line")
    number, name = (header[1].zfill(2), header[2]) if header else ("", "")
    return Scene(number, name, tuple(blocks), "\n".join(lines).strip(), language)


def _find(phrase: str, words: list[str], start: int) -> int | None:
    target = [_bare(w) for w in phrase.split()]
    bare = [_bare(w) for w in words]
    for i in range(start, len(bare) - len(target) + 1):
        if bare[i : i + len(target)] == target:
            return i
    return None


def _bare(word: str) -> str:
    return "".join(c for c in word.casefold() if c.isalnum())


def _check_wording(line: str, n: int, banned: list[str], problems: list[str]) -> None:
    if m := FORBIDDEN.search(line):
        problems.append(f"line {n}: '{m[0]}' in narration: …{line[max(0, m.start() - 25) : m.end()]}")
    plain = _plain(line)
    for phrase in banned:
        if re.search(rf"\b{re.escape(_plain(phrase))}\b", plain):
            problems.append(f"line {n}: banned phrase «{phrase}»")


def _banned_phrases(language: str) -> list[str]:
    if not language:
        return []
    return [x.strip() for x in (project.LANGUAGES / language / "banned.txt").read_text().splitlines() if x.strip()]


def _plain(text: str) -> str:
    """Lowercase, with no accents and straight apostrophes."""
    split = unicodedata.normalize("NFD", text.casefold().replace("’", "'"))
    return "".join(c for c in split if not unicodedata.combining(c))
