# Fact checker, round 4

Nothing serious. Two minor findings, both in sentences that changed since the last version checked.

## 1. minor
Where: scene 02, "what's left for the room drops to zero, so the temperature stops rising"
Problem: this now states as a fact something that never quite happens in this model. The heat left over keeps shrinking but doesn't reach zero at any moment: 8.1 W at 5 h, 0.40 W at 8 h, 0.05 W at 10 h (my own integration, see below). The outline and the previous version only said it as a condition ("When nothing remains..."), which is exactly true. It also goes further than the same scene's first paragraph, which says "almost nothing is left over". It's harmless because at 8 h the values on screen do round to 0 W and 22.0 °C. The condition fixes it: "The heater keeps giving the same heat, but when nothing is left for the room, the temperature stops rising." "Drops practically to zero" also works. The quote in `eq_zero`, «drops to zero», has to change with the sentence. Its values can stay, since they're rounded readings.
Answer:

## 2. minor
Where: scene 01, "How much heat must escape every second for the temperature to stop rising?"
Problem: the answer given in scene 02, "As much as comes in every second", is the exact answer to a slightly different question. For the temperature to stop rising, the heat escaping has to be at least as much as comes in: if more escaped, the temperature would fall, so it wouldn't be rising either. A viewer who predicts "more than comes in" has a valid answer to the question as worded, and that's a common wrong idea about the steady state. The outline and the previous version asked for the temperature "to stay put", which has only one answer. Correct version: "How much heat must escape every second for the temperature to stay the same?" The quote in `question_prompt` changes with it.
Answer:

## What I checked

**Changed sentences and moments.** I compared the whole script with the version already checked. The other changes are right:
- "The warming slows down because the room also loses heat": true. With no loss the temperature would rise in a straight line, 12 °C every hour, which is what the dashed line in `steady_puzzle` shows. A loss that never changed wouldn't slow the warming, but the script does say that it grows, in the next sentence and again in "the difference grows and more heat escapes".
- "When the temperature difference between inside and outside is bigger, the room loses more heat": matches q_l = (T - T_o)/R, handout p. 1.
- "For the same reason, hot coffee left outside cools faster in winter than in summer": true for two identical mugs that start equally hot, which is what `coffee` shows. I opened the OpenStax page: it gives Newton's law of cooling, with the rate proportional to the difference with the surroundings.
- "Because there's no difference yet, no heat escapes. The room gets all the heat": right at 0 h, where the loss is 0 W and 1200 W are left. `start_steep` now keeps the point at 0 h, the only moment when that's exact.
- "When almost nothing is left over, the temperature levels off" and "The heater stays on and only replaces what's lost": right, and consistent with 8 W left at 5 h.
- "The more that's left, the faster the temperature rises": right, since dT/dt is what's left divided by C, and C is constant.

**Numbers.** I integrated the balance step by step (Runge-Kutta, 10 s steps), without the formulas in `calculations.py`, and also ran that file. They agree with each other and with the script:

| Time | Temperature | Lost | Left | In the script |
|---|---|---|---|---|
| 0 h | 10.00 °C | 0 W | 1200 W | 10 °C, 0 W, 1200 W |
| 1 h | 17.59 °C | 758.5 W | 441.5 W | 17.6 °C, 759 W, 441 W |
| 5 h | 21.92 °C | 1191.9 W | 8.1 W | 21.9 °C, 1192 W, 8 W |
| 8 h | 21.996 °C | 1199.6 W | 0.4 W | 22.0 °C, 1200 W, 0 W |

"Past 8 h" is a safe choice: the readings of 1200 W and 0 W are correctly rounded from about 7.8 h on. `calculations.py` prints the temperature at 8 h but not the watts, and it doesn't have the dashed line of `steady_puzzle`. Both follow from what it already defines.

**Symbols, names and signs.** T, T_o, q, R, C, their names on screen and their units match the handout and `conventions.md`. The equation has the minus sign on the loss that the conventions ask for. No step shows a false equation on the way, because C dT/dt = appears in one piece.

**The material.** The energy balance in the handout (p. 1) has a sign error: it adds (T - T_o)/R where it should subtract it. With the plus, the balance would be at rest at T_o - Rq = -2 °C, and starting from 10 °C the temperature would grow without limit (35730 °C after 8 h). That contradicts the handout's own T_∞ = 22 °C, its formula for T(t) and its sentence about steady state. The script uses the right sign. The outline already sends this to the final list, so the script needs no change.
