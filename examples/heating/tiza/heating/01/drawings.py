"""The room and the temperature chart, both driven by one clock.

    clock = ValueTracker(0)  # hours
    room, chart = Room(clock), Chart(clock)

Moving the clock moves everything that is on screen. Each class is a VGroup that starts in
its place in the frame, and its parts are attributes, so they can be shown one at a time.
Things that are off screen don't follow the clock: call `.update()` on them before showing them.

White (INK) is the heat coming in. Blue (SECOND) is the heat that is lost and the temperature
difference that causes it. Yellow (ACCENT) is the heat left to warm the room and the slope of the
curve. The three heat arrows share one scale: their thickness is the heat they carry. The exception
is under about 150 W, where they would be too thin to see: they get thinner more slowly, which isn't
to scale, and at 0 W nothing is left of them. The loss arrow at 1200 W is a copy of the arrow coming in.

With the camera at the origin everything fits and nothing has to move: below y = -2.5 there is a
free band for an equation.
"""

from manim import *
from tiza.scene import *

import calculations as calc

HOURS = 10  # where the chart's time axis ends
THICK = 0.5  # how thick an arrow of 1200 W is
THIN = 0.06  # arrows thinner than this aren't to scale, so they can still be seen


def number(value, unit):
    """Always one decimal, and none for watts, so a text never changes shape when its value does."""
    return f"{value:.{0 if unit == 'W' else 1}f} {unit}"


def thickness(watts):
    """To scale down to THIN. Below that it keeps getting thinner, but more slowly, so 8 W is still a fine line."""
    if watts < 0.5:  # it reads 0 W
        return 0
    scaled = THICK * watts / calc.HEATER
    return scaled if scaled > THIN else THIN * (scaled / THIN) ** 0.3


def head(width):
    """How far an arrow's head sticks out on each side, and how long it is. Both go to 0 with the arrow."""
    side = 0.18 * min(1, width / 0.1)
    return side, width / 2 + side


def heat_arrow(tail, tip, width, color=SECOND):
    """Heat going from one place to another: thicker the more there is, and nothing when width is 0."""
    tail, tip = np.array(tail, dtype=float), np.array(tip, dtype=float)
    side, long = head(width)
    length, half = np.linalg.norm(tip - tail), width / 2
    neck = length - long
    arrow = Polygon(
        *([x, y, 0] for x, y in [(0, half), (neck, half), (neck, half + side), (length, 0), (neck, -half - side), (neck, -half), (0, -half)]),
        color=color, fill_opacity=1, stroke_width=0,
    )
    return arrow.rotate(angle_of_vector(tip - tail), about_point=ORIGIN).shift(tail)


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
    """walls, heater (body, waves), outside (10.0 °C), inside (live), warmth (live), and the heat:
    coming (arrow, fixed) with power (1200 W), which splits into
    warming (live arrow, up into the room) with warming_text (live: value, "warming"), and
    loss (live arrow, out through the wall) with loss_text (live: value, "lost").
    """

    def __init__(self, clock):
        super().__init__()
        outer = Rectangle(width=4.4, height=4.2).move_to([-4.4, 0, 0])
        inner = Rectangle(width=4.1, height=3.9).move_to(outer)
        ground = Line(LEFT * 2.45, RIGHT * 2.45, color=MUTED, stroke_width=3).move_to(outer.get_bottom())
        walls = Difference(outer, inner, color=INK, fill_opacity=1, stroke_width=0)
        self.walls = VGroup(ground, walls)
        self.outside = Text(f"outside {number(calc.OUTSIDE, '°C')}", font_size=LABEL).next_to(outer, UP, buff=0.2)

        case = RoundedRectangle(width=0.95, height=1.1, corner_radius=0.1, color=INK, stroke_width=3)
        fins = VGroup(*(Line(UP * 0.35, DOWN * 0.35, color=INK, stroke_width=3) for _ in range(4))).arrange(RIGHT, buff=0.18)
        body = VGroup(case, fins).move_to(inner.get_corner(DL) + [0.62, 0.65, 0])
        self.heater = VGroup(body, waves(3, gap=0.2).set_color(INK).next_to(body, UP, buff=0.12))

        # The heat coming in and the heat lost at 1200 W are the same arrow, one after the other. The gap
        # between them is for the warming arrow, when it's thin, and for a box around each one.
        wall, gap = outer.get_right()[0], 0.4
        tail, end = body.get_right() + RIGHT * 0.22, wall + 1.35
        split = tail + RIGHT * (end - gap - tail[0]) / 2  # the tip of the heat coming in, where it divides
        self.coming = heat_arrow(tail, split, THICK, INK).set_z_index(1)
        self.power = Text(number(calc.HEATER, "W"), font_size=LABEL).next_to(self.coming, UP, buff=0.1)
        bottom, high = split[1] - THICK / 2, 0.8  # high is where the warming arrow ends

        def temperature():
            return float(calc.temperature(clock.get_value()))

        def lost():
            return float(calc.loss(clock.get_value()))

        def loss():
            width = thickness(lost())
            y = bottom + width / 2
            return heat_arrow([split[0] + gap, y, 0], [end - 0.75 * (1 - lost() / calc.HEATER), y, 0], width)

        def warming():
            width = thickness(calc.HEATER - lost())
            side, long = head(width)
            top = bottom + thickness(lost()) + width  # it goes over the heat lost
            # From under the head of the heat coming in. When it's thin, from the gap instead, clear of both arrows.
            start = split[0] + interpolate(0.15, -head(THICK)[1], max(0, (width - THIN) / (THICK - THIN)))
            left = split[0] + 0.2 - width / 4  # further left the wider it is, so its head stays off the wall
            right, corner = left + width, max(split[0], start)
            turn = left - corner  # the inner radius of the bend
            center = np.array([corner, top + turn, 0])
            bend = [np.array([np.cos(a), np.sin(a), 0]) for a in np.linspace(-PI / 2, 0, 16)]
            return Polygon(
                [start, top, 0], [start, top - width, 0], *(center + (turn + width) * way for way in bend),
                [right, high - long, 0], [right + side, high - long, 0], [(left + right) / 2, high, 0], [left - side, high - long, 0], [left, high - long, 0],
                *(center + turn * way for way in reversed(bend)), color=ACCENT, fill_opacity=1, stroke_width=0,
            )

        def label(watts, words, color, corner, side):
            lines = VGroup(Text(number(watts, "W"), font_size=LABEL, color=color), Text(words, font_size=LABEL, color=color))
            return lines.arrange(DOWN, buff=0.1, aligned_edge=side).move_to(corner, aligned_edge=side)

        self.warmth = always_redraw(lambda: inner.copy().set_stroke(width=0).set_fill(
            ACCENT, 0.25 * (temperature() - calc.OUTSIDE) / (calc.FINAL - calc.OUTSIDE))).set_z_index(-1)
        self.inside = always_redraw(lambda: Text(number(temperature(), "°C"), font_size=TITLE).move_to(inner).set_y(1.35))
        self.loss = always_redraw(loss)
        self.loss_text = always_redraw(lambda: label(lost(), "lost", SECOND, [wall + 0.1, -0.55, 0], LEFT))
        self.warming = always_redraw(warming)
        self.warming_text = always_redraw(lambda: label(
            calc.HEATER - lost(), "warming", ACCENT, [split[0] - 0.25, 0.36, 0], RIGHT))
        self.add(self.warmth, self.walls, self.heater, self.outside, self.inside, self.loss, self.warming,
                 self.coming, self.power, self.loss_text, self.warming_text)


class Chart(VGroup):
    """frame (axes, marks, "outside" by the 10, title, time), limit (22 °C line), path (whole curve, faint), trace (curve so far, live),
    dot (live), tangent (live), gap (live arrow from the outside temperature to the dot, with its label).
    """

    def __init__(self, clock):
        super().__init__()
        axes = Axes(
            x_range=[0, HOURS, 1], y_range=[calc.OUTSIDE, calc.FINAL + 4, 4], x_length=5.2, y_length=3.4, tips=False,
            axis_config={"color": INK, "stroke_width": 3, "tick_size": 0.06},
        )
        # It starts here so the loss arrow, with a box around it, doesn't reach "outside".
        axes.shift([1.35, -1.4, 0] - axes.c2p(0, calc.OUTSIDE))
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
                Text("difference", font_size=LABEL, color=SECOND),
                Text(number(float(calc.temperature(now())) - calc.OUTSIDE, "°C"), font_size=LABEL, color=SECOND),
            ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).add_background_rectangle(BACKGROUND, opacity=1, buff=0.05)
            # On the right of the arrow, then on the left when the right runs out of room.
            side = interpolate(1, -1, smooth(np.clip((now() - 5.5) / 1.5, 0, 1)))
            text.move_to([bottom[0] + side * (text.width / 2 + 0.5), max(bottom[1] + 0.55, (bottom[1] + top[1]) / 2), 0])
            return VGroup(difference_arrow(bottom, top), text)

        marks = VGroup(
            *(Text(f"{h}", font_size=LABEL, color=MUTED).next_to(axes.c2p(h, calc.OUTSIDE), DOWN, buff=0.17) for h in range(HOURS + 1)),
            *(Text(f"{t:.0f}", font_size=LABEL, color=MUTED).next_to(axes.c2p(0, t), LEFT, buff=0.17)
              for t in np.arange(calc.OUTSIDE, calc.FINAL + 5, 4)),
        )
        title = Text("temperature (°C)", font_size=LABEL).next_to(marks, UP, buff=0.15).align_to(marks, LEFT)
        outside = Text("outside", font_size=LABEL, color=MUTED).next_to(marks[HOURS + 1], LEFT, buff=0.12)
        time = always_redraw(lambda: Text(f"time: {number(now(), 'h')}", font_size=LABEL).move_to(
            [axes.c2p(HOURS / 2, 0)[0], -2.23, 0]))
        self.frame = VGroup(axes, marks, outside, title, time)
        self.limit = DashedLine(axes.c2p(0, calc.FINAL), axes.c2p(HOURS, calc.FINAL), color=MUTED, stroke_width=2).set_z_index(-1)
        self.path = axes.plot(lambda h: float(calc.temperature(h)), x_range=[0, HOURS], color=MUTED, stroke_width=3).set_z_index(-1)
        self.trace = always_redraw(lambda: axes.plot(
            lambda h: float(calc.temperature(h)), x_range=[0, max(now(), 1e-3), max(now(), 1e-3) / 60], color=INK, stroke_width=6))
        self.gap = always_redraw(gap)
        self.tangent = always_redraw(tangent)
        self.dot = always_redraw(lambda: Dot(at(now()), radius=0.11, color=INK)).set_z_index(1)
        self.add(self.limit, self.frame, self.path, self.trace, self.gap, self.tangent, self.dot)
