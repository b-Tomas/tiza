from manim import *
from tiza.scene import *


class LazoAbierto(VideoScene):
    def animate(self):
        axes = Axes(x_range=[0, 10, 2], y_range=[0, 2, 1], x_length=8, y_length=4, axis_config={"color": MUTED})
        x = Text("tiempo", font_size=LABEL, color=MUTED).next_to(axes, DOWN)
        y = Text("calor", font_size=LABEL, color=MUTED).next_to(axes, UP, aligned_edge=LEFT)
        self.add(axes, x, y)
        line = axes.plot(lambda t: 1, color=ACCENT)
        self.show("constante", Create(line), t=self.remaining())
