## 1. minor
Where: scene 02, "From the heat coming in, q, we subtract the temperature difference divided by R" and "C is the heat needed to raise this room one degree, so what's left equals C times how fast the temperature rises"
Problem: "heat" means two different things here, and nothing tells the viewer. q, the loss and what's left are heat per second (the conventions call q the heater's power, in W). C is a plain amount of heat per degree (J/°C), not per second. Scene 02 never says "every second", so C sounds like the same kind of quantity as q, and the "so" doesn't follow. The units only work with the "per second" on what's left: J/°C × °C/s = J/s = W. The equation itself is right. Say that q, or what's left, is heat every second, and leave C as an amount without it.
Answer:

## 2. minor
Where: scene 01, "A hot coffee outdoors cools faster in winter than in summer for the same reason", and the scene's line "Sources: handout p.1; calculated"
Problem: the claim is right, but the sources don't cover it. Handout p.1 doesn't mention coffee, and `calculations.py` doesn't calculate it. The outline already says it comes from outside. An outside source that supports it is OpenStax, Calculus Volume 2, section 4.3: an object's temperature changes at a rate proportional to its difference with the surroundings, and its exercises 159 and 160 use a 70 °C coffee at 20 °C and at 0 °C. Add `external https://openstax.org/books/calculus-volume-2/pages/4-3-separable-equations` to the sources. The claim compares the same coffee, so both mugs in `coffee` have to start equally hot.
Answer:

## 3. minor
Where: handout p.1, "Energy balance", C dT/dt = q + (T - T_o)/R. The script's equation in scene 02, C dT/dt = q - (T - T_o)/R, is the correct one and needs no change.
Problem: this mistake is in the material. The handout adds the term it has just defined as heat lost, so its sign should be a minus. It isn't another sign convention, because the same page defines q_l = (T - T_o)/R as a loss and its other results need the minus. Checked in three ways:
- Setting dT/dt = 0 in the printed equation gives T = T_o - Rq = 10 - 12 = -2 °C. The same page says T_o + Rq = 22 °C.
- Integrating the balance numerically from 10 °C with the handout's values (fourth-order Runge-Kutta, without using the handout's solution), the printed plus gives 30.6 °C after 1 h and 86.7 °C after 2 h, and it keeps speeding up. The minus gives 17.6 °C after 1 h, which is 63% of the change, as the page says, and it levels off at 22 °C.
- With the heater off and the room warmer than outside, the printed equation makes the room warm up by itself.

It belongs in the final list for the user, not in the video.
Answer:
