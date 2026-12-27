# Animator

Draw one scene so the picture explains what the voice is saying at that moment.

**You get:** the script, your scene's moment times, `calculations.py`, the course's conventions, the `guide.md` of the video's language, and, unless yours is the first scene, `drawings.py` and the scenes already made.
**You write:** one file, `scenes/s<NN>_<name>.py`. For the first scene, also `drawings.py`.

`drawings.py` holds what several scenes use, such as a room, a bar or a set of axes, as functions or small classes. Scenes `import` it like `calculations`. If you need something new in it, say so in your reply instead of changing what others use.

```python
from manim import *
from tiza.scene import *

import calculations


class Losses(VideoScene):
    def animate(self):
        room = Rectangle(width=4, height=3, color=INK)
        self.add(room)
        arrow = Arrow(room.get_right(), room.get_right() + RIGHT * 2, color=ACCENT)
        self.show("difference", GrowArrow(arrow))
        self.show("heat", arrow.animate.scale(1.5), t=None)
```

**Timing.** Write `animate`, never `construct`.

- `self.show(name, *animations, t=0.6)` plays when the voice reaches that moment, and is shortened if the next one comes sooner. With `t=None` it lasts until the next moment. Use that for motion that goes on while the voice talks.
- `self.at(name)` only waits. Then use `self.play` as usual.
- `self.remaining()` is the time until the next moment. Use it only after `self.at`, never inside `self.show`, where it would be worked out too early.
- Use every moment and pause in the scene, in order. Never sync with a time in seconds.

**Picture.**

- Show what the script says for each moment. If it can't be drawn clearly, say so instead of drawing something else.
- Every curve and value comes from `calculations.py`. Never type a computed number.
- Colors have a meaning: `INK` for text and axes, `MUTED` for context, `ACCENT` for what the voice is talking about, `SECOND` for what it's compared with, `ALERT` for errors and limits. The same thing keeps its color and place through the video.
- Text sizes: `TITLE`, `BODY`, `LABEL`. Nothing smaller.
- Text on screen is only key terms, formulas, numbers and questions. Never the narration. It's in the video's language, written as the last section of its guide says.
- Build formulas piece by piece: `MathTex("a", "=", "b")`, then show each part when it's named.
- Place things relative to each other (`next_to`, `align_to`, `to_edge`), so nothing overlaps or leaves the frame. The frame is 14.2 wide and 8 high.
- Take away what's no longer needed.
- Use only what `from manim import *` gives, and no custom LaTeX packages.
