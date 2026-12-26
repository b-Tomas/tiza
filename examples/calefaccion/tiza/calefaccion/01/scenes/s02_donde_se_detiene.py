from manim import *
from tiza.scene import *
from tiza.scene import LEAD_S

from drawings import *


def box(thing, color):
    return SurroundingRectangle(thing, color=color, buff=(0.12, 0.08), corner_radius=0.1)


def rise(part, source):
    """A term of the equation comes out of what it measures."""
    return FadeIn(part, target_position=source)


def meaning(symbol, *lines, color, way=RIGHT):
    """A symbol of the equation and what it stands for, in lines of text or already drawn."""
    text = VGroup(*(Text(line, font_size=LABEL, color=color) if isinstance(line, str) else line for line in lines)).arrange(DOWN, buff=0.07, aligned_edge=LEFT)
    return VGroup(MathTex(symbol, font_size=TITLE, color=color), text).arrange(way, buff=0.2)


class DondeSeDetiene(VideoScene):
    def animate(self):
        clock = ValueTracker(1)
        room, chart, bar = Room(clock), Chart(clock), PowerBar(clock)
        self.add(room, chart, bar)

        self.at("acerca")
        self.wait(LEAD_S)
        self.play(clock.animate(rate_func=linear).set_value(4), run_time=self.remaining())

        # The last hour goes at the same pace, and the temperature hardly moves.
        inside_box = box(room.inside, ACCENT)
        self.at("casi_plana")
        self.play(clock.animate(rate_func=linear).set_value(5), Create(inside_box), run_time=2)
        self.play(Flash(chart.dot, color=ACCENT, flash_radius=0.25), run_time=0.8)

        # What comes in and what goes out, boxed alike because they are almost the same.
        # It goes under the room, away from any one arrow, because it's what all four carry.
        out = Text(f"salen {number(float(calc.loss(clock.get_value())), 'W')}", font_size=LABEL, color=SECOND)
        out.next_to(room.walls, DOWN, buff=0.22)
        boxes = VGroup(box(VGroup(room.heater[0], room.power), INK), box(out, SECOND))
        self.show("equilibrio", FadeOut(inside_box), FadeIn(out), Create(boxes),
                  Indicate(room.losses, color=SECOND, scale_factor=1.12), t=1)

        # Back to 1 h, finished before the equation starts.
        self.wait(self.remaining() - 2.2)
        time_box = RoundedRectangle(width=2.6, height=0.5, corner_radius=0.1, color=ACCENT).move_to(chart.frame[-1])
        back = VGroup(*(Triangle(color=ACCENT, fill_opacity=1, stroke_width=0).rotate(PI / 2).set(height=0.3) for _ in range(2)))
        back.arrange(RIGHT, buff=0.04).next_to(time_box, LEFT, buff=0.2)
        self.play(FadeOut(out, boxes), FadeIn(time_box, back), run_time=0.3)
        self.play(clock.animate.set_value(1), run_time=1.4)
        self.play(FadeOut(time_box, back), run_time=0.3)

        # The equation, one term at a time.
        equation = MathTex(r"C\,\frac{dT}{dt}", r"\;\;=\;\;", "q", r"\;\;-\;\;", r"\frac{T - T_e}{R}", font_size=44).set_y(3.2)
        warming, equals, q, minus, lost = equation
        warming.set_color(ACCENT)
        lost.set_color(SECOND)
        slot = [room.walls[1].get_x(), -0.12, 0]  # inside the room, over the heater
        heater = meaning("q", "potencia del", "calefactor", color=INK).move_to(slot)
        self.show("entra", rise(q, room.power), FadeIn(heater), t=0.5)

        inside = MathTex("T", font_size=TITLE, color=SECOND).next_to(room.inside, LEFT, buff=0.2)
        outside = MathTex("T_e", font_size=TITLE, color=SECOND).next_to(room.outside, LEFT, buff=0.2)
        difference = MathTex("= T - T_e", font_size=TITLE, color=SECOND).next_to(chart.gap[1][2], RIGHT, buff=0.15)
        walls = meaning("R", "resistencia", "térmica", color=SECOND, way=DOWN)
        walls[0].align_to(walls[1], LEFT)
        walls.next_to(room.walls[1], RIGHT, buff=0.4).set_y(1.2)
        wall = room.walls[1].get_right() + LEFT * 0.07
        pointer = Line([wall[0], walls.get_y(), 0], walls.get_left() + LEFT * 0.08, color=SECOND, stroke_width=3)
        self.show("pierde", FadeIn(minus), rise(lost, bar.parts[1]), t=0.7)
        self.play(FadeIn(inside, outside, difference, walls), Create(pointer), run_time=0.6)

        left_box = always_redraw(lambda: box(bar.parts[2], ACCENT))
        self.show("queda", FadeIn(left_box, scale=1.3))

        capacity = meaning("C", "capacidad", "térmica", color=ACCENT).move_to(slot)
        rises = VGroup(Text("sube", font_size=LABEL, color=ACCENT), MathTex("T", font_size=TITLE, color=ACCENT)).arrange(RIGHT, buff=0.15, aligned_edge=DOWN)
        speed = meaning(r"\frac{dT}{dt}", "qué tan rápido", rises, color=ACCENT).next_to(chart.dot, RIGHT, buff=0.6).shift(UP * 0.12)
        warming_box = box(warming, ACCENT)
        self.show("ecuacion", heater[0].animate.next_to(room.power, LEFT, buff=0.15), FadeOut(heater[1]), FadeIn(speed), t=0.3)
        self.play(rise(warming, bar.parts[2]), FadeIn(capacity), run_time=0.6)
        self.play(FadeIn(equals), Create(warming_box), run_time=0.4)

        # Each symbol stays by its place in the drawing, without the words.
        zero = MathTex(r"\to 0", font_size=44, color=ACCENT).next_to(equation, RIGHT, buff=0.25)
        slope = speed[0].copy().move_to(chart.axes.c2p(8, calc.FINAL) + [0.65, -0.65, 0])
        self.show("limite", FadeOut(capacity, speed, difference, walls[1]), walls[0].animate.next_to(pointer, RIGHT, buff=0.08), t=LEAD_S)
        self.play(clock.animate.set_value(8), FadeIn(zero), FadeIn(slope, rate_func=squish_rate_func(smooth, 0.7, 1)), run_time=1.3)

        values = VGroup(
            Text(number(calc.HEATER, "W"), font_size=LABEL).set_x(q.get_x()),
            Text(number(float(calc.loss(clock.get_value())), "W"), font_size=LABEL, color=SECOND).set_x(lost.get_x()),
        ).next_to(lost, DOWN, buff=0.15, coor_mask=UP)
        self.show("final", FadeIn(values, shift=UP * 0.2), t=0.5)
