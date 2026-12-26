# Fact check, round 2

No serious findings. Two minor ones, both in scene 02.

## 1. minor
Where: scene 02, the screen lines `tope`, `casi_plana` and `equilibrio` ("cuando la pérdida llena la barra…", "la pérdida casi llena la barra…", "las flechas que salen por las paredes igualan ese tamaño")
Problem: the narration is right: the loss gets close to 1200 W, and "si lo igualara" is a hypothetical. The screen shows the hypothetical as if it happened. Followed in order, the bar fills completely, then goes back to almost full, then the arrows are equal to the heater. A loss that drops from full to almost full would mean the room cooled down, which never happens here. By the handout's own formula (p. 1), the loss is q(1 − e^(−t/τ)), always below q: 1192 W at 5 h, 1199.6 W at 8 h. Correct version: make `tope` look hypothetical (a ghost or dashed outline, separate from the real bar and curve), and keep the real bar only growing from `acerca` to `casi_plana`. In `equilibrio`, make the outgoing arrows almost equal, or label them "≈ 1200 W". `producto` also needs a visible heating part to connect to, so it should use an earlier moment, for example 1 h: 759 W lost, 441 W heating.
Answer:

## 2. minor
Where: scene 02, "La pérdida se acerca así al calor que entra, pero nunca lo supera"
Problem: "nunca" holds only if the outside temperature stays constant. The handout states that condition (p. 1, "temperatura exterior, constante") and so do the conventions, but the script never does. The other two conditions, constant heater power and starting at the outside temperature, are both said. Check: if the outside dropped from 10 to 5 °C after 5 h, the loss would be about 1692 W, more than the 1200 W coming in, and the room would cool. The drawing already keeps the outside at 10 °C, so a label such as "10 °C (constante)" in `calefactor` or `arranque` is enough. The narration doesn't need to change.
Answer:

## Error in the material

Handout p. 1 prints the balance as C dT/dt = q + (T − T_e)/R. The plus sign is wrong. The script uses the minus sign, which is correct and matches `conventions.md`.

- On the same page, (T − T_e)/R is defined as heat that is lost, so it can't add to q.
- With the plus sign, dT/dt = 0 gives T = T_e − Rq = −2 °C. The handout itself says 22 °C.
- Integrating with the plus sign from 10 °C gives 30.6 °C at 1 h and about 35,800 °C at 8 h. With the minus sign it gives 17.6 °C and 22.0 °C, which match the handout's T(t).

The video doesn't mention the correction, as the outline decided. The student will see a different sign in the handout, so it has to reach them through the final list for the chat.

## What I checked

- **Numbers:** 1200 W, 10 °C and 22 °C match handout p. 1. I integrated the balance with a different method (RK4, not the closed formula or the script's Euler loop) at 0.5, 1, 2, 3, 5 and 8 h. Every value printed by `calculations.py` for the minus sign matches. Heat in equals heat stored plus heat lost, to within 0.1 J.
- **Plus-sign value in `calculations.py`:** it prints 35730 °C at 8 h and the exact value is 35769 °C. That is the error of its 1 s Euler step. It isn't used in the video and doesn't change the conclusion.
- **Cause and effect:** warmer room, larger difference, more loss, less heat left, slower rise. Each step follows from the balance, since the slope is (q − loss)/C. The argument in scene 02 for why the loss can't pass q is also correct.
- **Start:** with T = T_e the loss is 0 and all 1200 W heat the room. The initial slope, 12 °C per hour, is the steepest of the curve.
- **Equation:** C (J/°C) times dT/dt (°C/s) is in W, like q and (T − T_e)/R. "Calor que calienta en cada segundo", "calor por grado" and "grados por segundo" are correct.
- **Terms and symbols:** T, T_e, q, C and R are used as in the handout and `conventions.md`. Saying "calor que entra" for a power is also how the handout says it.
- **Sources:** everything cited to p. 1 is there, except the general fact that heat goes from hot to cold. The page only implies it ("pierde calor hacia el exterior"). It is true.
