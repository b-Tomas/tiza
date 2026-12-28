from manim import *
from tiza.scene import *

import calculations as calc
from drawings import *


def box(thing, color=ACCENT):
    return SurroundingRectangle(thing, color=color, buff=0.12, corner_radius=0.1)


def pair(room):
    """Two equal boxes, one around each arrow with its number."""
    top = VectorizedPoint([room.coming.get_x(), room.loss_text.get_top()[1], 0])
    return VGroup(*(SurroundingRectangle(VGroup(*things), color=color, buff=0.1, corner_radius=0.1)
                    for things, color in (((room.coming, room.power, top), INK), ((room.loss, room.loss_text), SECOND))))


def outline(arrow):
    """An arrow for heat that isn't being lost yet."""
    return DashedVMobject(arrow.copy().clear_updaters().set_fill(opacity=0).set_stroke(SECOND, 3), num_dashes=45)


def rise(part, source):
    """A term of the equation comes out of what it measures."""
    return FadeIn(part, target_position=source)


def callout(symbol, words, color, y, target):
    """A symbol of the equation and its name, on the right of the room, with a line to what it belongs to."""
    lines = VGroup(*(Text(word, font_size=LABEL, color=color) for word in words.split())).arrange(DOWN, buff=0.07, aligned_edge=LEFT)
    text = VGroup(MathTex(symbol, font_size=TITLE, color=color), lines).arrange(RIGHT, buff=0.2)
    text.move_to([-1.85, y, 0], aligned_edge=LEFT)
    line = Line([target, y, 0], text.get_left() + LEFT * 0.1, color=color, stroke_width=3)
    return VGroup(text, line, Dot(line.get_start(), radius=0.06, color=color))


class WhereItStops(VideoScene):
    def animate(self):
        clock = ValueTracker(1)
        room, chart = Room(clock), Chart(clock)
        view = self.camera.frame

        # How the first scene ends.
        lost = room.loss_text[1].copy()
        question = Text("?", font_size=1.5 * TITLE, color=SECOND, weight=BOLD).next_to(lost, UP, buff=0.12).align_to(lost, LEFT)
        dashes = outline(room.loss)
        self.add(room.warmth, room.walls, room.heater, room.outside, room.inside, dashes, room.coming, room.power, lost, question,
                 chart.frame, chart.trace, chart.dot)

        # The answer is an outline as thick as the heat coming in, with its number. Then the real arrow fills it.
        # The number turns white, like the heat coming in, so it isn't read as the heat lost at that moment.
        goal = outline(Room(ValueTracker(100)).loss)
        same = Text(number(calc.HEATER, "W"), font_size=LABEL, color=SECOND).next_to(lost, UP, buff=0.1).align_to(lost, LEFT)
        self.show("equal_answer", FadeOut(question, scale=0.5, run_time=0.4), TransformFromCopy(room.power, same), Transform(dashes, goal), t=1)
        self.wait(0.9)
        self.play(same.animate.next_to(goal, DOWN, buff=0.06).align_to(goal, RIGHT).shift(RIGHT * 0.2).set_color(INK), FadeOut(lost), FadeIn(room.loss.update(), room.loss_text, room.warming.update(),
                  room.warming_text.update(), chart.gap.update()), run_time=0.5)
        self.play(clock.animate.set_value(3), FadeOut(dashes, same, rate_func=squish_rate_func(smooth, 0.7, 0.95)), run_time=self.remaining())

        # Both temperatures get their name and their letter. The inside one moves down a little to make room.
        down = ValueTracker(0)
        room.inside.add_updater(lambda text: text.shift(DOWN * down.get_value()))
        inside = VGroup(Text("inside temperature", font_size=LABEL), MathTex("T", "=", font_size=1.2 * TITLE, color=SECOND))
        inside[0].move_to([room.inside.get_x(), 1.66, 0])
        inside[1].next_to(room.inside, LEFT, buff=0.15).align_to(room.inside[0], DOWN).shift(DOWN * 0.22)
        outside = Text("outside temperature", font_size=LABEL)
        letter = MathTex("T_o", "=", font_size=TITLE, color=SECOND).next_to(outside, RIGHT, buff=0.2)
        value = room.outside[7:].copy().next_to(letter, RIGHT, buff=0.15)
        VGroup(outside, letter, value).align_to(room.walls, LEFT)
        for part, whole in ((outside, outside[0]), (value, value[0]), (letter, letter[0][0])):
            part.shift(UP * (room.outside[0].get_bottom()[1] - whole.get_bottom()[1]))
        # What was there moves first, and then the new words appear in the gap.
        first, then = squish_rate_func(smooth, 0, 0.5), squish_rate_func(smooth, 0.5, 0.9)
        self.show("almost_equal", clock.animate.set_value(5), down.animate(rate_func=first).set_value(0.22),
                  room.outside[:7].animate(rate_func=first).move_to(outside[:7]), room.outside[7:].animate(rate_func=first).move_to(value),
                  FadeIn(inside, outside[7:], letter, chart.limit, rate_func=then), t=1.8)
        self.play(Flash(chart.dot, color=ACCENT, flash_radius=0.25), run_time=0.8)

        boxes = pair(room)
        self.show("steady_state", FadeIn(boxes[0]), Indicate(room.heater[1], color=INK, scale_factor=1.3), t=0.9)
        self.wait(0.4)
        self.play(FadeIn(boxes[1]), run_time=0.6)
        self.wait(0.8)
        wall = room.walls[1].get_right()[0]
        resistance = callout("R", "thermal resistance", SECOND, 1.6, wall - 0.075)
        self.play(FadeOut(boxes), FadeIn(resistance), view.animate.shift(DOWN * 0.9), run_time=0.7)

        # Each term is over its meaning, in the color of its arrow.
        equation = MathTex("C", r"\frac{dT}{dt}", "=", "q", "-", r"\frac{T - T_o}{R}", font_size=48).set_y(-3.3)
        warming, equals, q, minus, loss = equation[:2], equation[2], equation[3], equation[4], equation[5]
        warming.set_color(ACCENT)
        loss.set_color(SECOND)
        words = VGroup(*(Text(t, font_size=LABEL, color=c) for t, c in (("heat warming the room", ACCENT), ("heat coming in", INK), ("heat lost", SECOND))))
        words.arrange(RIGHT, buff=1, aligned_edge=UP).move_to([0, -4.25, 0])
        for term, meaning in zip((warming, q, loss), words):
            term.set_x(meaning.get_x())
        for sign, before, after in ((equals, warming, q), (minus, q, loss)):
            sign.set_x((before.get_right()[0] + after.get_left()[0]) / 2)
        warming[0].shift(LEFT * 0.1)  # room for the box around dT/dt

        on_arrow = MathTex("q", font_size=TITLE, color=BACKGROUND).move_to(room.coming).shift(LEFT * 0.15).set_z_index(2)
        self.show("term_q", FadeIn(on_arrow), rise(q, room.coming), FadeIn(words[1]))

        difference = MathTex("T - T_o", font_size=TITLE, color=SECOND).next_to(chart.gap[0], LEFT, buff=0.2)
        self.show("term_loss", FadeIn(minus), rise(loss, room.loss), FadeIn(words[2]))
        self.play(FadeIn(difference), run_time=0.4)

        capacity = callout("C", "thermal capacity", ACCENT, 0.65, wall - 0.3)
        self.show("term_warm", rise(VGroup(warming, equals), room.warming_text), FadeIn(words[0]), t=0.7)
        self.play(FadeIn(capacity), run_time=0.6)

        # The slope at 1 h, and then the same line slides along the curve to 5 h.
        hour = ValueTracker(1)
        probe = Chart(hour)
        steep = VGroup(probe.tangent, probe.dot).copy().clear_updaters()
        # Each dT/dt is with its words, on its own side of the curve.
        more = VGroup(MathTex(r"\frac{dT}{dt}", font_size=BODY, color=ACCENT), Text("more heat left", font_size=LABEL, color=ACCENT))
        more.arrange(RIGHT, buff=0.2).next_to(steep[1], RIGHT, buff=0.25).shift(DOWN * 0.55)
        flat = MathTex(r"\frac{dT}{dt}", "= 0", font_size=BODY, color=ACCENT).next_to(chart.dot, UP, buff=0.12).align_to(chart.dot, LEFT).shift(RIGHT * 0.15)
        less = Text("less heat left", font_size=LABEL, color=ACCENT).next_to(flat[0], RIGHT, buff=0.2)
        around = box(warming[1])
        self.show("term_slope", FadeOut(chart.gap, difference), Create(around), Create(steep[0]), FadeIn(steep[1], more), t=0.9)
        self.wait(0.2)
        self.add(probe.tangent)
        self.play(hour.animate.set_value(5), TransformFromCopy(more[0][0], flat[0]), run_time=1.2)
        self.remove(probe.tangent)
        self.add(chart.tangent.update())
        self.play(FadeIn(less), run_time=0.4)
        self.play(*(Indicate(thing, color=INK, scale_factor=1.3) for thing in (room.heater[1], room.power)), run_time=0.9)

        # The same equation in watts, under its terms.
        def watts(value, term, color):
            return always_redraw(lambda: Text(number(value(), "W"), font_size=LABEL, color=color).move_to([term.get_x(), -4.25, 0]))

        def out():
            return float(calc.loss(clock.get_value()))

        values = VGroup(watts(lambda: calc.HEATER - out(), warming, ACCENT), watts(lambda: calc.HEATER, q, INK), watts(out, loss, SECOND))
        signs = VGroup(*(MathTex(sign, font_size=TITLE).move_to([over.get_x(), -4.25, 0]) for sign, over in (("=", equals), ("-", minus))))
        self.show("eq_zero", FadeOut(steep, more, less, around, words), FadeIn(values, signs), t=0.5)
        ahead = chart.axes.c2p(HOURS, 0)[0] - flat.get_right()[0]
        flat[1].shift(RIGHT * ahead)
        self.play(clock.animate.set_value(9), flat[0].animate.shift(RIGHT * ahead), run_time=1.2)
        self.play(FadeIn(flat[1]), run_time=0.4)

        self.remove(room.warming)
        self.show("final_state", FadeOut(flat, chart.tangent, room.warming_text), FadeIn(pair(room)), t=0.8)
