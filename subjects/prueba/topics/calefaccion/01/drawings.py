"""The room, the temperature chart and the power bar, all driven by one clock.

    clock = ValueTracker(0)  # hours
    room, chart, bar = Room(clock), Chart(clock), PowerBar(clock)

Moving the clock moves everything that is on screen. Each class is a VGroup that starts in
its place in the frame, and its parts are attributes, so they can be shown one at a time.
Things that are off screen don't follow the clock: call `.update()` on them before showing them.

Blue (SECOND) is the heat that is lost and the temperature difference that causes it.
Yellow (ACCENT) is the heat left to warm the room and the slope of the curve.

With the camera at the origin everything fits and nothing has to move: the bar goes at the
bottom, and above y = 2.3 there is a free band for an equation.
"""

from manim import *
from tiza.scene import *

import calculations as calc

HOURS = 10  # where the chart's time axis ends


def number(value, unit):
    """Always one decimal, and none for watts, so a text never changes shape when its value does."""
    return f"{value:.{0 if unit == 'W' else 1}f} {unit}".replace(".", ",")


def heat_arrow(tail, direction, share):
    """Heat leaving something: longer and thicker the more there is, and nothing when share is 0."""
    length, shaft, head = 0.45 + 1.0 * share, 0.13 * share, 0.32 * share
    neck = length - 0.42 * share
    arrow = Polygon(
        *([x, y, 0] for x, y in [(0, shaft), (neck, shaft), (neck, head), (length, 0), (neck, -head), (neck, -shaft), (0, -shaft)]),
        color=SECOND, fill_opacity=1, stroke_width=0,
    )
    return arrow.rotate(angle_of_vector(direction), about_point=ORIGIN).shift(tail)


def difference_arrow(bottom, top):
    """From the colder temperature up to the warmer one."""
    bottom, top = np.array(bottom), np.array(top)
    tip = min(0.24, (top[1] - bottom[1]) / 2)
    return VGroup(
        Line(bottom, top - [0, tip, 0], color=SECOND, stroke_width=5),
        Polygon(top, top + [-tip / 2, -tip, 0], top + [tip / 2, -tip, 0], color=SECOND, fill_opacity=1, stroke_width=0),
    )


def waves(count, height=0.4, gap=0.3):
    wave = FunctionGraph(lambda x: 0.06 * np.sin(x * TAU / height), x_range=[0, height, 0.02], stroke_width=3)
    return VGroup(*(wave.copy() for _ in range(count))).rotate(PI / 2).arrange(RIGHT, buff=gap)


class Room(VGroup):
    """walls, heater, power (1200 W), outside (10,0 °C), inside (live), warmth (live), losses (4 live arrows)."""

    def __init__(self, clock):
        super().__init__()
        outer = Rectangle(width=3.7, height=3.4).move_to([-3.9, -0.3, 0])
        inner = Rectangle(width=3.4, height=3.1).move_to(outer)
        ground = Line(LEFT * 2.95, RIGHT * 2.95, color=MUTED, stroke_width=3).move_to(outer.get_bottom())
        walls = Difference(outer, inner, color=INK, fill_opacity=1, stroke_width=0)
        self.walls = VGroup(ground, walls)

        case = RoundedRectangle(width=1.2, height=0.55, corner_radius=0.1, color=INK, stroke_width=3)
        fins = VGroup(*(Line(UP * 0.17, DOWN * 0.17, color=INK, stroke_width=3) for _ in range(5))).arrange(RIGHT, buff=0.18)
        body = VGroup(case, fins).move_to(inner.get_corner(DL) + [0.8, 0.4, 0])
        self.heater = VGroup(body, waves(3).set_color(INK).next_to(body, UP, buff=0.12))
        self.power = Text(number(calc.HEATER, "W"), font_size=LABEL).next_to(body, RIGHT, buff=0.5)  # with room for a "q"
        self.outside = Text(f"afuera {number(calc.OUTSIDE, '°C')}", font_size=LABEL).next_to(outer, UP, buff=0.25)

        def temperature():
            return float(calc.temperature(clock.get_value()))

        def losses():
            share = float(calc.loss(clock.get_value())) / calc.HEATER
            left, right = inner.get_left()[0] + 0.2, inner.get_right()[0] - 0.2
            return VGroup(*(heat_arrow([x, y, 0], way, share) for y in (0.2, -0.9) for x, way in ((left, LEFT), (right, RIGHT))))

        self.warmth = always_redraw(lambda: inner.copy().set_stroke(width=0).set_fill(
            ACCENT, 0.3 * (temperature() - calc.OUTSIDE) / (calc.FINAL - calc.OUTSIDE)))
        self.inside = always_redraw(lambda: Text(number(temperature(), "°C"), font_size=TITLE).move_to(inner).set_y(0.75))
        self.losses = always_redraw(losses)
        self.add(self.warmth, self.walls, self.heater, self.power, self.outside, self.inside, self.losses)


class Chart(VGroup):
    """frame (axes, titles, 22 °C line, "afuera" by the 10), path (whole curve, faint), trace (curve so far, live), dot (live),
    tangent (live), gap (live arrow from the outside temperature to the dot, with its label).
    """

    def __init__(self, clock):
        super().__init__()
        axes = Axes(
            x_range=[0, HOURS, 1], y_range=[calc.OUTSIDE, calc.FINAL + 2, 4], x_length=5.35, y_length=3, tips=False,
            axis_config={"color": INK, "stroke_width": 3, "tick_size": 0.06},
        )
        axes.shift([1.2, -1.4, 0] - axes.c2p(0, calc.OUTSIDE))
        self.axes = axes

        def at(h):
            return axes.c2p(h, float(calc.temperature(h)))

        def now():
            return clock.get_value()

        def tangent():
            h, dh = now(), 1e-4
            way = normalize(at(h + dh) - at(h))
            # It doesn't go past either end of the time axis.
            back = min(1.1, (at(h)[0] - axes.c2p(0, 0)[0]) / way[0])
            ahead = min(1.3, (axes.c2p(HOURS, 0)[0] - at(h)[0]) / way[0])
            return Line(at(h) - back * way, at(h) + ahead * way, color=ACCENT, stroke_width=6)

        def gap():
            bottom, top = axes.c2p(now(), calc.OUTSIDE), at(now())
            top[1] = max(top[1] - 0.12, bottom[1] + 1e-3)  # it stops under the dot
            text = VGroup(
                Text("diferencia", font_size=LABEL, color=SECOND),
                Text(number(float(calc.temperature(now())) - calc.OUTSIDE, "°C"), font_size=LABEL, color=SECOND),
            ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).add_background_rectangle(BACKGROUND, opacity=1, buff=0.05)
            # On the right of the arrow, then on the left when the right runs out of room.
            side = interpolate(1, -1, smooth(np.clip((now() - 5.5) / 1.5, 0, 1)))
            text.move_to([bottom[0] + side * (text.width / 2 + 0.5), max(bottom[1] + 0.55, (bottom[1] + top[1]) / 2), 0])
            return VGroup(difference_arrow(bottom, top), text)

        marks = VGroup(
            *(Text(f"{h}", font_size=LABEL, color=MUTED).next_to(axes.c2p(h, calc.OUTSIDE), DOWN, buff=0.17) for h in range(HOURS + 1)),
            *(Text(f"{t:.0f}", font_size=LABEL, color=MUTED).next_to(axes.c2p(0, t), LEFT, buff=0.17)
              for t in np.arange(calc.OUTSIDE, calc.FINAL + 1, 4)),
        )
        limit = DashedLine(axes.c2p(0, calc.FINAL), axes.c2p(HOURS, calc.FINAL), color=MUTED, stroke_width=2)
        title = Text("temperatura (°C)", font_size=LABEL).next_to(axes, UP, buff=0.12).align_to(marks, LEFT)
        outside = Text("afuera", font_size=LABEL, color=MUTED).next_to(marks[HOURS + 1], LEFT, buff=0.12)
        time = always_redraw(lambda: Text(f"tiempo: {number(now(), 'h')}", font_size=LABEL).move_to(
            [axes.c2p(HOURS / 2, 0)[0], -2.23, 0]))
        self.frame = VGroup(limit, axes, marks, outside, title, time)
        self.path = axes.plot(lambda h: float(calc.temperature(h)), x_range=[0, HOURS], color=MUTED, stroke_width=3)
        self.trace = always_redraw(lambda: axes.plot(
            lambda h: float(calc.temperature(h)), x_range=[0, max(now(), 1e-3), max(now(), 1e-3) / 60], color=INK, stroke_width=6))
        self.gap = always_redraw(gap)
        self.tangent = always_redraw(tangent)
        self.dot = always_redraw(lambda: Dot(at(now()), radius=0.11, color=INK))
        self.add(self.frame, self.path, self.trace, self.gap, self.tangent, self.dot)


class PowerBar(VGroup):
    """total (1200 W, fixed), parts (live): what is lost grows from the left and what is left to heat shrinks."""

    def __init__(self, clock):
        super().__init__()
        outline = Rectangle(width=8.6, height=0.45, color=INK, stroke_width=3)
        name = Text(f"entran {number(calc.HEATER, 'W')}", font_size=LABEL).next_to(outline, LEFT, buff=0.3)
        self.total = VGroup(name, outline)
        self.total.set_x(0).shift(UP * (-3 - outline.get_y()))

        def parts():
            lost = float(calc.loss(clock.get_value()))
            split = interpolate(outline.get_left(), outline.get_right(), lost / calc.HEATER)
            rects = VGroup()
            for a, b, color in ((outline.get_left(), split, SECOND), (split, outline.get_right(), ACCENT)):
                rects.add(Rectangle(width=max(b[0] - a[0], 1e-3), height=0.45, color=color, fill_opacity=1, stroke_width=0).move_to((a + b) / 2))
            return VGroup(
                rects,
                Text(f"{number(lost, 'W')} perdidos", font_size=LABEL, color=SECOND).next_to(outline, DOWN, buff=0.17).align_to(outline, LEFT),
                Text(f"{number(calc.HEATER - lost, 'W')} para calentar", font_size=LABEL, color=ACCENT).next_to(outline, DOWN, buff=0.17).align_to(outline, RIGHT),
            )

        self.parts = always_redraw(parts)
        self.add(self.parts, self.total)
