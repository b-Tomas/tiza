from manim import *
from tiza.scene import *
from tiza.scene import LEAD_S

from drawings import *


def coffee(season, air, share):
    """A hot cup, always the same, and the heat it loses to the air around it. Sizes are only illustrative."""
    body = VMobject(color=INK, fill_color=BACKGROUND, fill_opacity=1, stroke_width=5)
    body.set_points_as_corners([[-0.8, 0.6, 0], [-0.6, -0.6, 0], [0.6, -0.6, 0], [0.8, 0.6, 0]])
    rim = Ellipse(width=1.6, height=0.36, color=INK, fill_color="#8A5A3C", fill_opacity=1, stroke_width=5).move_to(UP * 0.6)
    handle = Arc(radius=0.3, start_angle=-PI / 2, angle=PI, color=INK, stroke_width=5).move_to([0.9, 0.05, 0])
    steam = waves(3, height=0.5).set_color(INK).next_to(rim, UP, buff=0.12)
    cup = VGroup(handle, body, rim, steam)
    heat = VGroup(heat_arrow([-0.95, 0, 0], LEFT, share), heat_arrow([1.3, 0, 0], RIGHT, share))
    # Aligned by the baseline and by the top, so both cups' texts are level.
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
    return air, VGroup(arrow, Text("diferencia", font_size=LABEL, color=SECOND).next_to(arrow, RIGHT, buff=0.2))


class AdondeVaElCalor(VideoScene):
    def animate(self):
        clock = ValueTracker(0)
        room, chart, bar = Room(clock), Chart(clock), PowerBar(clock)
        view = self.camera.frame
        full_width = view.width
        view.set(width=10).move_to(VGroup(room.walls, room.outside))

        self.play(FadeIn(room.walls), FadeIn(room.heater, shift=UP * 0.2), run_time=1.2)
        self.show("calefactor", FadeIn(room.power, scale=1.3), FadeIn(room.outside), FadeIn(room.inside))
        self.add(room.warmth)
        self.bring_to_back(room.warmth)

        self.at("curva")
        self.play(view.animate.set(width=full_width).move_to(ORIGIN), FadeIn(chart.frame, chart.dot), run_time=0.8)
        self.wait(0.5)  # the steep part goes with "sube rápido" and the flat part with "cada vez más despacio"
        self.add(chart.trace, chart.dot)
        self.play(clock.animate(rate_func=linear).set_value(HOURS), run_time=0.85 * self.remaining())

        room.losses.update()
        heat = Text("calor", font_size=LABEL, color=SECOND).next_to(room.losses[1], UP, buff=0.1).align_to(room.losses[1], RIGHT)
        self.show("escape", *(GrowFromPoint(a, a.get_center() - a.width / 2 * way)
                              for a, way in zip(room.losses, (LEFT, RIGHT) * 2)), FadeIn(heat), t=1.2)
        self.add(room.losses)

        winter, summer = coffee("invierno", "aire frío", 0.95), coffee("verano", "aire templado", 0.3)
        cups = VGroup(winter, summer)
        winter.shift([-3.3, 1.1, 0])
        summer.shift([3.3, 1.1, 0])
        brace = Brace(VGroup(winter[0][-1], summer[0][-1]), UP, buff=0.2, color=MUTED)
        same = VGroup(brace, Text("igual de calientes", font_size=LABEL).next_to(brace, UP, buff=0.15))
        self.show("cafe", FadeOut(room, heat, chart.frame, chart.trace, chart.dot), t=0.3)
        self.play(FadeIn(winter[:2], summer[:2], same), run_time=0.5)
        self.play(FadeIn(winter[2], summer[2]), run_time=0.7)

        hot = DashedLine([-5.2, -1.3, 0], [5.2, -1.3, 0], color=MUTED, stroke_width=2)
        hot_name = Text("café", font_size=LABEL, color=MUTED).next_to(hot, LEFT, buff=0.2)
        (cold, big), (mild, small) = temperatures(winter, 0.95, hot.get_y()), temperatures(summer, 0.3, hot.get_y())
        levels = VGroup(hot, hot_name, cold, mild, big, small)
        self.show("diferencia", FadeIn(levels[:4]), winter[1][1].animate.next_to(cold, DOWN, buff=0.12),
                  summer[1][1].animate.next_to(mild, DOWN, buff=0.12), t=0.7)
        self.play(*(GrowFromEdge(d[0], DOWN) for d in (big, small)), FadeIn(big[1], small[1]), run_time=0.8)

        clock.set_value(0)
        room.update()
        chart.update()
        curve = VGroup(chart.frame, chart.path, chart.trace, chart.gap, chart.dot)
        equal = VGroup(*(SurroundingRectangle(t, color=ACCENT, buff=0.12, corner_radius=0.1) for t in (room.inside, room.outside)))
        self.show("arranque", FadeOut(cups, same, levels), t=0.4)
        self.play(FadeIn(room, curve), run_time=0.7)
        self.play(Create(equal), run_time=0.8)

        self.show("todo_calienta", FadeOut(equal), FadeIn(bar), t=0.9)
        self.wait(0.8)
        slope = Text("qué tan rápido sube", font_size=LABEL, color=ACCENT).next_to(chart.tangent.update().get_end(), RIGHT, buff=0.45)
        self.play(Create(chart.tangent), FadeIn(slope), Flash(chart.dot, color=ACCENT, flash_radius=0.25), run_time=1.2)
        self.add(chart.dot)

        # The clock waits for the word itself, so the numbers of one moment hold until the next.
        self.show("paredes", FadeOut(slope), t=LEAD_S)
        self.play(clock.animate.set_value(0.5), run_time=3.8)
        self.at("reparto")
        self.wait(LEAD_S)
        self.play(clock.animate.set_value(1), run_time=2.2)
