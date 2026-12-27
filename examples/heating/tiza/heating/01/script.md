Language: en

# Scene 01 — Where the heat goes
A heater puts a steady amount of heat into a room every second. The temperature rises quickly at first, then more slowly until it levels off. That's odd, since the heat coming in never changes.
- «A heater puts a steady amount of heat» → `heater_in`: a room at 10 °C, matching the 10 °C outside, with a steady 1200 W arrow coming from the heater
- «temperature rises quickly» → `temp_curve`: a temperature curve rises steeply from 10 °C and flattens out near 22 °C while the 1200 W heater arrow stays the same size
- «That's odd, since the heat coming in» → `steady_puzzle`: a dashed straight line continues upward at the initial steep slope above the flattening curve while the 1200 W heater arrow stays highlighted

The warming slows down because the room also loses heat through the walls every second. When the temperature difference between inside and outside is bigger, the room loses more heat. For the same reason, hot coffee left outside cools faster in winter than in summer.
- «through the walls every second» → `wall_loss`: arrows leave through the room's walls toward the 10 °C outside, growing as the vertical temperature difference arrow between inside and outside grows
- «hot coffee left outside» → `coffee`: two identical mugs of hot coffee outdoors starting at the same hot temperature, one in cold winter air with a large temperature difference arrow and a large heat loss arrow, and one in warm summer air with a small temperature difference arrow and a small heat loss arrow

Our room, though, is at the outside temperature before the heater turns on. Because there's no difference yet, no heat escapes. The room gets all the heat, so it warms up fast.
- «before the heater turns on» → `start_equal`: back on the room and chart at 0 h, inside and outside both read 10 °C and the wall loss arrow is 0 W
- «The room gets all the heat» → `start_steep`: the point stays at 0 h while the full 1200 W heater arrow goes into warming the room and only the steep start of the curve is highlighted

Then the difference grows and more heat escapes, but what comes in doesn't change. Less is left for the room, so it warms more slowly.
- «the difference grows and more heat escapes» → `diff_grows`: as the room warms, the point starts moving up the curve from 0 h, the vertical temperature difference arrow from 10 °C lengthens, the wall loss arrow grows, the warming arrow shrinks, and the slope tilts flatter
- «Less is left for the room» → `one_hour`: the point pauses at 1 h and 17.6 °C, keeping the 1200 W heater arrow in view split into 759 W lost through the walls and 441 W left to warm the room

How much heat must escape every second for the temperature to stay the same?
- «for the temperature to stay the same» → `question_prompt`: a question mark replaces the wall loss value while the 1200 W heater arrow stays visible and the curve stops before flattening out
- pause 3 → `think`: the room with the 1200 W heater arrow, the question mark on the wall loss arrow, and the unfinished curve stay on screen
Sources: handout p.1; calculated; external https://openstax.org/books/calculus-volume-2/pages/4-3-separable-equations

# Scene 02 — Where it stops
As much as comes in every second. As the room warms, the heat escaping gets closer to what comes in. When almost nothing is left over, the temperature levels off. The heater stays on and only replaces what's lost.
- «As much as comes in every second» → `equal_answer`: the question mark disappears and the outward wall loss arrow grows toward matching the 1200 W heater arrow
- «When almost nothing is left over» → `almost_equal`: the clock runs on past 1 h toward 5 h as the warming arrow narrows toward zero and the curve bends nearly flat near 22 °C, while T with label "inside temperature" and T_o with label "outside temperature" appear next to the inside and outside temperatures
- «The heater stays on» → `steady_state`: at 5 h, the room is at 21.9 °C, 1200 W come in from the still running heater, 1192 W leave through the walls, 8 W are left to warm the room, and R appears next to the walls with a small label "thermal resistance"

In an equation, we take the heat coming in, subtract the heat lost, and what's left warms the room. The more that's left, the faster the temperature rises.
- «the heat coming in» → `term_q`: q appears beside the heater arrow and starts the right side of the equation with the label "heat coming in"
- «subtract the heat lost» → `term_loss`: T - T_o appears beside the temperature difference arrow and - (T - T_o)/R joins q on the right side with the label "heat lost"
- «what's left warms the room» → `term_warm`: C appears next to the room with a small label "thermal capacity", and C dT/dt = appears together as one group on the left with the label "heat warming the room" to complete C dT/dt = q - (T - T_o)/R
- «the faster the temperature rises» → `term_slope`: dT/dt is highlighted alongside the slope of the temperature curve, steep where more heat is left and flatter where less is left

The heater keeps giving the same heat, but when nothing is left for the room, the temperature stops rising.
- «nothing is left for the room» → `eq_zero`: the clock keeps going past 8 h, where the room reads 22.0 °C, q and (T - T_o)/R both read 1200 W, their difference q - (T - T_o)/R goes to 0 W, C dT/dt becomes zero, and the curve's slope dT/dt is flat
- pause 3 → `final_state`: past 8 h, the room at 22.0 °C stays on screen with the two equal 1200 W arrows for heat coming in and heat lost side by side, and the equation C dT/dt = q - (T - T_o)/R below
Sources: handout p.1; calculated
