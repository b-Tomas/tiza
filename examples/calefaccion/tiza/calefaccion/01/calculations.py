"""Every number and curve in the video. Handout p.1, with the loss subtracted."""

import numpy as np

OUTSIDE = 10.0  # °C
HEATER = 1200.0  # W
R = 0.01  # °C/W
C = 360_000.0  # J/°C

FINAL = OUTSIDE + R * HEATER
TAU_H = R * C / 3600


def temperature(hours):
    """Room temperature, starting at the outside temperature."""
    return OUTSIDE + R * HEATER * (1 - np.exp(-np.asarray(hours) / TAU_H))


def loss(hours):
    """Heat lost through the walls, in W."""
    return (temperature(hours) - OUTSIDE) / R


def simulate(sign, hours=8.0, dt=1.0):
    """Integrate the balance directly, to check the sign of the loss without using the formulas above."""
    t = OUTSIDE
    for _ in range(int(hours * 3600 / dt)):
        t += dt * (HEATER + sign * (t - OUTSIDE) / R) / C
    return t


if __name__ == "__main__":
    print(f"final temperature: {FINAL:.0f} °C, time constant: {TAU_H:.0f} h")
    for h in (0, 0.5, 1, 2, 3, 5):
        print(f"{h:>4} h: {float(temperature(h)):5.1f} °C, lost {float(loss(h)):6.0f} W, left to heat {HEATER - float(loss(h)):6.0f} W")
    print(f"after 8 h, integrating with minus: {simulate(-1):.1f} °C; with plus: {simulate(+1):.0f} °C")
