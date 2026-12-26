from manim import *
from tiza.scene import *


class Perdidas(VideoScene):
    def animate(self):
        room = Rectangle(width=4, height=3, color=INK).shift(LEFT * 2.5 + DOWN * 0.5)
        inside = Text("adentro", font_size=LABEL).move_to(room)
        outside = Text("afuera", font_size=LABEL, color=MUTED).move_to(RIGHT * 3.5 + DOWN * 0.5)
        self.add(room, inside, outside)

        gap = DoubleArrow(inside.get_right(), outside.get_left(), color=ACCENT, buff=0.2)
        self.show("diferencia", GrowFromCenter(gap))

        formula = MathTex("q", "=", "k", r"\,(T_{in}-T_{out})", color=INK).to_edge(UP)
        formula[3].set_color(ACCENT)
        self.show("calor", Write(formula), gap.animate.set_stroke(width=12))

        self.show("pensar", FadeOut(formula), FadeOut(gap))

        heater = Rectangle(width=1.2, height=0.5, color=ALERT, fill_opacity=0.8)
        heater.next_to(room.get_bottom(), UP, buff=0.2)
        self.show("apagarse", FadeIn(heater))
