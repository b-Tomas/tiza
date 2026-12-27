# Fact check, round 2

No serious findings. Four minor ones; the last is about the handout, not the script.

## 1. minor
Where: scene 02, "When they nearly match, almost nothing is left for the room, so the temperature stops rising."
Problem: the cause and the effect don't match. If almost nothing is left, the temperature almost stops rising; it only stops when nothing is left, as the end of the scene says ("When no heat is left..."). With the handout's values, after 5 hours 1192 W are lost, 8 W are left, and the room still warms by 0.08 °C per hour. The handout's formula for T(t) (p. 1) never reaches 22 °C exactly either. The outline says "practically" for both. Correct version: "so the temperature practically stops rising".
Answer:

## 2. minor
Where: scene 02, "Higher wall resistance R lets less out, so that loss is the temperature difference divided by R."
Problem: a higher R lets less out only for the same temperature difference, and the sentence doesn't say so. In the final state, which the video has just shown, the loss equals the heater's power whatever R is. With twice the resistance (0.02 °C/W), the room ends at 34 °C instead of 22 °C and still loses 1200 W. The formula itself is right (handout p. 1). Correct version: "For the same difference, higher wall resistance R lets less out, so that loss is the temperature difference divided by R." That adds four words, and the narration has 237 of the outline's 240. A shorter correct version is "The walls' resistance is R, and that loss is the temperature difference divided by R."
Answer:

## 3. minor
Where: scene 02, visuals `term_dt` and `term_c`
Problem: dT/dt goes on the left side of the equation before C arrives. If the equals sign is already there, the screen shows dT/dt = q - (T - T_o)/R for a few seconds, and that's false. The left side is in °C per second and the right side in W: at the start they are 0.0033 °C/s and 1200 W. The script doesn't say when the equals sign appears. Correct version: say in `term_c` that the equals sign appears together with C, or leave a visible gap for C in `term_dt`.
Answer:

## 4. minor
Where: handout p. 1, energy balance, C dT/dt = q + (T - T_o)/R
Problem: the material is wrong and the script is right, so the script needs no change. The handout adds a term it has just defined as heat lost. Independent check: with its plus sign, dT/dt = 0 gives T = 10 - 12 = -2 °C, not the 22 °C it prints. Integrating it second by second from 10 °C gives about 35,700 °C after 8 hours. With a minus, the same integration gives 22.0 °C, which agrees with the handout's own steady state, response and example. The video subtracts the loss without mentioning the difference, as the outline decided, so the error has to be in the final list in the chat.
Answer:

## What was checked

- **Handout p. 1**, read directly: definitions of C, R, q, T and T_o, the loss formula, steady state, response and example. The script's symbols, units and signs match `conventions.md`, and the label "heat to warm the room by 1 °C" is right for C in J/°C.
- **Numbers**, with a second-by-second energy count that doesn't use the exponential formula: 0 W lost at 10 °C, 600 W lost and 600 W left at 16 °C (after 0.69 h), 1192 W lost after 5 h, final temperature 22 °C. The heat stored in the room equals the heat delivered minus the heat lost. The loss never goes above 1200 W. All of it agrees with `calculations.py`, which was also run.
- **Cause and effect**: a bigger difference means more loss, so less is left from a constant heater and the slope is smaller. The slope falls from 12 °C per hour at the start to 6 at 16 °C and to almost zero near 22 °C, as the visuals describe.
- **Coffee**: the OpenStax page says the rate of cooling is proportional to the difference with the surroundings, and has an exercise with coffee outside at 0 °C. It doesn't compare winter with summer, but that follows from the law when both coffees start at the same temperature, and the visual says they do.
