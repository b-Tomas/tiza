"""Base for every scene: visuals wait for words by name, never for a time in seconds.

A scene file looks like this:

    from manim import *
    from tiza.scene import *

    class Perdidas(VideoScene):
        def animate(self):
            arrow = Arrow(LEFT, RIGHT, color=ACCENT)
            self.show("diferencia", GrowArrow(arrow))

Use only what `from manim import *` gives, with no custom LaTeX packages, so scenes can
move to another engine with the same API.
"""

from manim import MovingCameraScene, Text

from tiza.project import UserError

__all__ = ["VideoScene", "BACKGROUND", "INK", "MUTED", "ACCENT", "SECOND", "ALERT", "TITLE", "BODY", "LABEL"]

BACKGROUND = "#10151C"
INK = "#EDEFF2"  # text and axes
MUTED = "#8A94A3"  # what's there for context
ACCENT = "#FFC857"  # what the voice is talking about
SECOND = "#5BC0EB"  # what it's compared with
ALERT = "#F4796B"  # errors and limits
TITLE, BODY, LABEL = 40, 32, 26  # text sizes

Text.set_default(font="Noto Sans", color=INK)

LEAD_S = 0.3  # visuals start slightly before the word
LATE_S = 0.2


class VideoScene(MovingCameraScene):
    """Write `animate`, not `construct`. The timeline is set by tiza.draw."""

    timeline: dict

    def animate(self) -> None:
        raise NotImplementedError

    def construct(self) -> None:
        self.problems: list[str] = []
        self._current = -1.0  # when the current moment is said
        self.animate()
        extra = self.time - self.timeline["duration"]
        if extra > LATE_S:
            self.problems.append(f"the picture runs {extra:.1f} s past the end of the audio")
        self._wait_until(self.timeline["duration"])

    def at(self, name: str) -> None:
        """Wait for a moment or a pause."""
        moments = self.timeline["moments"]
        if name not in moments:
            raise UserError(f"the script has no `{name}` in this scene; it has: {', '.join(moments)}")
        self._current = moments[name]
        late = self.time - self._current
        if late > LATE_S:
            self.problems.append(f"`{name}` is {late:.1f} s late")
        self._wait_until(self._current - LEAD_S)

    def show(self, name: str, *animations, t: float | None = 0.6) -> None:
        """Play the animations when `name` is said, shortened to end before the next moment.

        With t=None they last until the next moment. Don't pass t=self.remaining():
        Python works it out before the wait, so it would be the time until *this* moment.
        """
        self.at(name)
        room = self.remaining()
        self.play(*animations, run_time=room if t is None else min(t, room))

    def remaining(self) -> float:
        """Seconds until the next moment's visuals start, or until the scene ends."""
        later = [s - LEAD_S for s in self.timeline["moments"].values() if s > self._current]
        until = min(later, default=self.timeline["duration"])
        return max(until - self.time, 0.1)

    def _wait_until(self, seconds: float) -> None:
        gap = seconds - self.time
        if gap >= 1 / self.camera.frame_rate:
            self.wait(gap)
