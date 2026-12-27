from manim import *
from tiza.scene import *
from tiza.scene import LEAD_S

import calculations as calc
from drawings import *


def mug(season, air, share):
    """A hot mug, always the same, and the heat it loses to the air around it. Sizes are only illustrative."""
    body = VMobject(color=INK, fill_color=BACKGROUND, fill_opacity=1, stroke_width=5)
    body.set_points_as_corners([[-0.8, 0.6, 0], [-0.6, -0.6, 0], [0.6, -0.6, 0], [0.8, 0.6, 0]])
    rim = Ellipse(width=1.6, height=0.36, color=INK, fill_color="#8A5A3C", fill_opacity=1, stroke_width=5).move_to(UP * 0.6)
    handle = Arc(radius=0.3, start_angle=-PI / 2, angle=PI, color=INK, stroke_width=5).move_to([0.9, 0.05, 0])
    steam = waves(3, height=0.5).set_color(INK).next_to(rim, UP, buff=0.12)
    cup = VGroup(handle, body, rim, steam)
    long = 0.45 + share
    heat = VGroup(*(heat_arrow([x, 0, 0], [x + way * long, 0, 0], 0.3 * share) for x, way in ((-0.95, -1), (1.3, 1))))
    heat.add(Text("heat lost", font_size=LABEL, color=SECOND).move_to([1.3, 0.6, 0], aligned_edge=LEFT))
    # Aligned by the baseline and by the top, so both mugs' texts are level.
    text = VGroup(
        Text(season, font_size=BODY).align_to([0, -1.3, 0], DOWN).set_x(0),
        Text(air, font_size=LABEL, color=MUTED).align_to([0, -1.5, 0], UP).set_x(0),
    )
    return VGroup(cup, text, heat)


def temperatures(cup, share, hot):
    """The air's temperature under the coffee's, which is at height `hot`, and the difference between them."""
    x, cold = cup[1].get_x(), hot - 1.9 * share  # the heat lost is proportional to the difference
    air = Line([x - 1.3, cold, 0], [x + 1.3, cold, 0], color=MUTED, stroke_width=4)
    arrow = difference_arrow([x - 0.9, cold, 0], [x - 0.9, hot, 0])
    return air, VGroup(arrow, Text("difference", font_size=LABEL, color=SECOND).next_to(arrow, RIGHT, buff=0.2))


def box(*things, color=INK):
    """In the color of what it goes around."""
    return SurroundingRectangle(VGroup(*things), color=color, buff=0.12, corner_radius=0.1)


class WhereTheHeatGoes(VideoScene):
    def animate(self):
        clock = ValueTracker(0)
        room, chart = Room(clock), Chart(clock)
        view = self.camera.frame
        full_width = view.width
        view.set(width=10).move_to(VGroup(room.walls, room.outside))

        self.add(room.warmth, room.walls, room.heater[0], room.outside, room.inside)
        self.show("heater_in", GrowFromEdge(room.coming, LEFT), FadeIn(room.heater[1], shift=UP * 0.2), t=1)
        self.play(FadeIn(room.power, scale=1.3), run_time=0.5)

        self.show("temp_curve", view.animate.set(width=full_width).move_to(ORIGIN), FadeIn(chart.limit, chart.frame, chart.dot))
        self.add(chart.trace)
        # The bend has to be seen while the voice says "more slowly", so it stops at 6 h.
        self.play(clock.animate(rate_func=linear).set_value(6), run_time=0.95 * self.remaining())

        # What one would expect: the starting slope, kept to the top of the chart.
        pace, top = calc.HEATER / calc.C * 3600, calc.FINAL + 4
        steady = DashedLine(chart.axes.c2p(0, calc.OUTSIDE), chart.axes.c2p((top - calc.OUTSIDE) / pace, top), dash_length=0.15, color=ACCENT, stroke_width=5)
        expected = Text("steady rise?", font_size=LABEL, color=ACCENT).next_to(steady.get_end(), RIGHT, buff=0.25).shift(DOWN * 0.35)
        same_heat = box(room.coming, room.power)
        self.show("steady_puzzle", Create(steady), FadeIn(expected, rate_func=squish_rate_func(smooth, 0.5, 1)), t=1)
        self.play(Create(same_heat), run_time=0.7)

        self.show("wall_loss", FadeOut(steady, expected, same_heat), clock.animate.set_value(0.3), t=0.6)
        self.play(GrowFromEdge(room.loss.update(), LEFT), FadeIn(room.loss_text.update()), run_time=0.8)
        self.wait(0.7)
        self.play(FadeIn(chart.gap.update()), run_time=0.6)
        # It stops while the loss is clearly less than what comes in: how close they get is the question at the end.
        self.play(clock.animate.set_value(2), run_time=self.remaining() - 1)

        winter, summer = mug("winter", "cold air", 0.95), mug("summer", "warm air", 0.3)
        mugs = VGroup(winter, summer)
        winter.shift([-3.3, 1.1, 0])
        summer.shift([3.3, 1.1, 0])
        brace = Brace(VGroup(winter[0][-1], summer[0][-1]), UP, buff=0.2, color=MUTED)
        same = VGroup(brace, Text("equally hot", font_size=LABEL).next_to(brace, UP, buff=0.15))
        hot = DashedLine([-5.2, -1.3, 0], [5.2, -1.3, 0], color=MUTED, stroke_width=2)
        hot_name = Text("coffee", font_size=LABEL, color=MUTED).next_to(hot, LEFT, buff=0.2)
        (cold, big), (mild, small) = temperatures(winter, 0.95, hot.get_y()), temperatures(summer, 0.3, hot.get_y())
        levels = VGroup(hot, hot_name, cold, mild, big, small)
        shown = (room.warmth, room.walls, room.heater, room.outside, room.inside, room.coming, room.power, room.loss, room.loss_text,
                 chart.limit, chart.frame, chart.trace, chart.gap, chart.dot)
        self.show("coffee", FadeOut(*shown), t=0.3)
        self.play(FadeIn(winter[:2], summer[:2], same), run_time=0.5)
        self.play(FadeIn(winter[2], summer[2]), run_time=0.6)
        # The air's lines wait until its names have gone past them.
        self.play(FadeIn(hot, hot_name), FadeIn(cold, mild, rate_func=squish_rate_func(smooth, 0.7, 1)), winter[1][1].animate.next_to(cold, DOWN, buff=0.12),
                  summer[1][1].animate.next_to(mild, DOWN, buff=0.12), run_time=0.7)
        self.play(*(GrowFromEdge(d[0], DOWN) for d in (big, small)), FadeIn(big[1], small[1]), run_time=0.8)

        # Before the heater turns on, so nothing comes out of it yet.
        clock.set_value(0)
        room.update()
        chart.update()
        equal = VGroup(box(room.inside), box(room.outside))
        self.show("start_equal", FadeOut(mugs, same, levels), t=0.4)
        self.play(FadeIn(room.warmth, room.walls, room.heater[0], room.outside, room.inside,
                         chart.limit, chart.frame, chart.path, chart.trace, chart.dot), run_time=0.6)
        self.play(Create(equal), run_time=0.7)
        self.wait(0.4)
        self.play(FadeIn(chart.gap), run_time=0.5)
        self.wait(0.9)
        self.play(FadeIn(room.loss_text, scale=1.2), run_time=0.5)

        self.show("start_steep", FadeOut(equal), GrowFromEdge(room.coming, LEFT), FadeIn(room.heater[1], shift=UP * 0.2), FadeIn(room.power), t=0.6)
        self.play(GrowFromPoint(room.warming, room.warming.get_corner(DL)), FadeIn(room.warming_text), run_time=0.8)
        slope = Text("how fast it warms", font_size=LABEL, color=ACCENT).next_to(chart.tangent.get_end(), RIGHT, buff=0.45)
        self.play(Create(chart.tangent), FadeIn(slope), Flash(chart.dot, color=ACCENT, flash_radius=0.25), run_time=1)
        self.add(room.loss)

        # The clock waits for the word itself, so the numbers of one moment hold until the next.
        self.at("diff_grows")
        self.wait(LEAD_S)
        self.play(clock.animate.set_value(1), slope.animate.move_to(chart.axes.c2p(3, 19.9), aligned_edge=LEFT), run_time=self.remaining() - 0.3)

        less = box(room.warming_text, color=ACCENT)
        self.show("one_hour", Create(less))
        self.wait(0.9)
        self.play(Indicate(slope, color=ACCENT), Flash(chart.dot, color=ACCENT, flash_radius=0.25), run_time=1)

        # Everything that gives the answer away leaves: the rest of the curve and where it flattens.
        value, lost = room.loss_text
        room.loss_text.clear_updaters()
        question = Text("?", font_size=1.5 * TITLE, color=SECOND, weight=BOLD).next_to(lost, UP, buff=0.12).align_to(value, LEFT)
        # Scene 02 starts with this same outline: the arrow is there, but how thick it is isn't known.
        unknown = DashedVMobject(room.loss.copy().clear_updaters().set_fill(opacity=0).set_stroke(SECOND, 3), num_dashes=45)
        self.show("question_prompt", FadeOut(less, slope, value, room.loss, room.warming, room.warming_text,
                                             chart.tangent, chart.gap, chart.path, chart.limit), t=0.3)
        self.play(FadeIn(unknown), FadeIn(question, scale=1.5), run_time=0.4)
        self.show("think", Indicate(question, color=SECOND, scale_factor=1.3), t=1)
