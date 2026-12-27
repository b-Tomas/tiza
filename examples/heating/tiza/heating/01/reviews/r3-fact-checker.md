# Fact check, round 3

No serious findings. Three minor ones, then an error in the handout that the script already avoids, and what was checked.

## 1. minor
Where: scene 01, "How much heat has to be lost for the temperature to stay put?", and scene 02, "The room has to lose as much heat as comes in. While it warms, the loss gets closer to that amount."
Problem: this is only true of heat per second, and here the voice doesn't say so. The outline's step 5 does: "how much heat has to be lost every second". Taken as total amounts, both sentences are false. The room keeps C · (22 − 10) = 360,000 · 12 = 4.32 MJ, which is one full hour of the heater, so the total lost never catches up with the total that came in, and the gap between them grows while the room warms. "Every second" was said earlier and the arrows are in W, so most viewers will read it correctly, but this is the question they have to answer in the pause. Correct version: "How much heat must be lost every second for the temperature to stay put?" That's one word more, 240 in total by my count, which is the outline's limit.
Answer:

## 2. minor
Where: scene 01, moment `start_steep`, "the full 1200 W heater arrow goes into warming the room and the curve climbs steeply from 10 °C"
Problem: all 1200 W warm the room only at 0 h. As soon as the temperature climbs, some is lost: 114 W after 6 minutes and 265 W after 15 (from 1200 · (1 − e^(−t/1 h))). If the point climbs the curve here with the loss still at 0 W, the picture is false, and it contradicts `diff_grows` right after. The narration is correct. Correct version: the point stays at 0 h and only the steep start of the curve is highlighted. The point starts moving in `diff_grows`.
Answer:

## 3. minor
Where: scene 02, from `steady_state`, "almost 1200 W leave through the walls", to `eq_zero` and `final_state`, "q and (T - T_o)/R are both 1200 W"
Problem: the loss goes from "almost 1200 W" to exactly 1200 W, and nothing on screen says why. In the handout's response formula the room gets closer to 22 °C without ever reaching it: 21.92 °C and 1192 W at 5 h, 21.996 °C and 1199.6 W at 8 h. The voice is careful ("practically", "when nothing remains"), but the picture suggests that the room arrives at exactly 22 °C at some moment. Correct version: either let the curve run on to about 8 h before `eq_zero`, where 22 °C and 1200 W are right to the nearest degree and watt, or mark 22 °C as the value the curve approaches and show the equation for that value.
Answer:

## Error in the material (the script is right)

Handout p. 1, "Energy balance", prints C dT/dt = q + (T − T_o)/R. The sign of the loss is wrong. It should be C dT/dt = q − (T − T_o)/R, as in the script and in `conventions.md`.

- The page defines (T − T_o)/R as heat *lost*, so it has to be subtracted.
- With dT/dt = 0, the printed equation gives T = T_o − R q = −2 °C. The same page says T_o + R q = 22 °C.
- Integrated from 10 °C, the printed equation gives about 35,770 °C after 8 h. With the minus sign it gives 22.0 °C.

The video doesn't mention it, as the outline decided. It still has to reach the user in the final list.

## What was checked

- **Numbers.** I integrated the balance with a 4th-order Runge-Kutta method, without the closed formula, and compared it with `calculations.py`, which I also ran. They agree: 17.6 °C, 759 W lost and 441 W left at 1 h (17.585, 758.5 and 441.5), 0 W lost at 0 h, and 22 °C at the end. 759 + 441 = 1200. The one difference is the test with the plus sign, 35,730 °C in `calculations.py` against 35,770, because it uses a simpler method. The video doesn't use that number.
- **Dashed line in `steady_puzzle`.** It isn't in `calculations.py`. Its slope has to be q/C = 12 °C per hour, so it passes through 22 °C at exactly 1 h.
- **Handout p. 1, opened.** The loss through the walls, its growth with the difference, the steady state, and the names "thermal capacity" and "thermal resistance" all match. Starting at the outside temperature is the page's own condition for its response formula.
- **Cause and effect.** Warmer room, bigger difference, more lost, less left, slower rise: each step follows from the balance, with the heater and the outside temperature constant. Both stay constant on screen.
- **Coffee.** I checked the OpenStax page. It states that an object's temperature changes at a rate proportional to its difference with the surroundings, which supports the claim. Its worked example is a pizza, coffee is only in the exercises, and it doesn't mention winter or summer, so that comparison is the script's own. It's correct for the same coffee at the same starting temperature, which is how `coffee` draws it.
- **Symbols and signs.** T, T_o, q, R, C and the minus sign match `conventions.md`. The label on each group of the equation matches its meaning, and dT/dt is the slope of the curve.
