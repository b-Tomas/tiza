## 1. serious
Where: s02-9-final_state.png (also s02-9-final_state-mid.png and s02-3-steady_state-mid.png)
Problem: The moment is about two equal 1200 W arrows side by side, but they don't look equal. They have the same thickness, but the visible part of the blue one is about twice as long (about 157 px against 81 px), so it looks like more heat leaves than comes in. The coffee scene makes this worse, because there the bigger loss is also drawn longer. The boxes don't match either: the white one goes around the number and the arrow, and its right side cuts across the blue arrow, while the blue one goes only around "1200 W lost". It should show two arrows of the same length and thickness, highlighted the same way, with no box crossing an arrow.
Answer: Fixed. In drawings.py the heat lost at 1200 W is now the same arrow as the heat coming in, with the same length and thickness. There's a gap between the two, and the blue one crosses the wall. In steady_state and final_state each arrow has a box around it and its number. The two boxes are the same size, and neither crosses an arrow.

## 2. minor
Where: s02-8-eq_zero.png
Problem: There's a stray light dot to the right of "1200 W" in the room, just above the arrows. It looks like what's left of the warming arrow when it shrinks to zero. Next to the unit it reads like a multiplication dot, "1200 W ·". It should be gone once the warming arrow reaches 0 W.
Answer: Fixed. The dot was the first frame of the white box that starts in the next moment, not what was left of the warming arrow. The boxes now fade in instead of being drawn from a corner. The warming arrow also shrinks with the clock, and nothing is left of it when it reads 0 W.

## 3. minor
Where: s02-6-term_warm.png (the same from s02-2-almost_equal-mid.png to s02-7-term_slope.png)
Problem: At 8 W the warming arrow is a dim hairline with no visible arrowhead, so it reads as a scratch on the room, and "8 W warming" seems to label nothing. It matters most here, when the voice says "what's left warms the room" and the picture has nothing to point at. It needs a minimum thickness and arrowhead that can be seen, still much thinner than the others.
Answer: Fixed. Under about 150 W the arrows keep a minimum thickness, about an eighth of the 1200 W one, with a head that can be seen. They aren't to scale there, and the comment at the top of drawings.py says so. In the last few watts the arrow shrinks to nothing.

## 4. minor
Where: s02-7-term_slope.png and s02-7-term_slope-mid.png
Problem: Both dT/dt labels sit side by side above the flat line, so the left one, which belongs to the steep line at 1 h, looks like a second label for the flat one. It's also squeezed right under the axis title "temperature (°C)". This moment compares steep with flat, so each dT/dt should clearly belong to its own line, for example next to "more heat left" and "less heat left".
Answer: Fixed. Each dT/dt is now next to its own words: "more heat left" under the curve, by the steep line, and "less heat left" over the flat line. Both are clear of the axis title.

## 5. minor
Where: s01-4-wall_loss.png
Problem: The clock runs to 4 h, where the loss reads 1178 W next to the heater's 1200 W and the curve is almost flat. That nearly gives away the answer to the question at the end of the scene. It would be better to stop earlier, around 2 h, or to let the arrow grow without its number.
Answer: Fixed. In `wall_loss` the clock now goes from 0.3 h to 2 h, where the loss reads 1038 W and the curve is still rising. The arrow and the difference grow together for about 4.5 s, from 311 W to 1038 W and from 3.1 °C to 10.4 °C.

## 6. minor
Where: s01-10-question_prompt.png (also s01-11-think-mid.png and s01-11-think.png)
Problem: The question mark is on an arrow that keeps the thickness it had at 759 W, with the room still at 17.6 °C and 1 h. It can look like the question is how much heat is lost right now, which was on screen a moment before. An arrow with a dashed outline, or one that visibly has no set size, would show that the value is for another moment.
Answer: Fixed. In `question_prompt` the filled arrow leaves and a dashed blue outline with nothing inside takes its place, under the question mark. The outline has the size of the arrow at 1 h, because one as thick as the 1200 W arrow would give the answer away. The old "759 W" is gone before the question mark appears.

## 7. minor
Where: s02-2-almost_equal.png and s02-2-almost_equal-mid.png (starting to show in s02-1-equal_answer.png)
Problem: The dashed outline that marks the 1200 W target is the same blue as the loss arrow. Once the arrow almost fills it, the dashes stick out and the edge and the tip look jagged, like a drawing error. The outline should fade out as the arrow reaches it, or be a different color. In s02-1-equal_answer-mid.png it also has no label, so nothing says that it stands for 1200 W.
Answer: Fixed. The outline fades out while the arrow grows, and it's gone at about 1000 W, before the two edges meet. Its "1200 W" takes the place of the question mark as the outline grows, then moves under it when the live value comes back, and fades out with it.

## 8. minor
Where: s01-5-coffee.png and s01-5-coffee-mid.png
Problem: The arrows leaving the mugs have no label, and the only blue word on screen is "difference", in the same blue. The point is that a bigger difference means more heat lost, and the second half isn't named. A "heat lost" label on the arrows would fix it.
Answer: Fixed. "heat lost", in blue, is above the right arrow of each mug and appears with the arrows.

## 9. minor
Where: s01-6-start_equal.png and s01-6-start_equal-mid.png (also s01-3-steady_puzzle.png)
Problem: The boxes around the two 10.0 °C, and around the heater's 1200 W in s01-3, are yellow. From the next moment on, yellow means the heat that warms the room, and in scene 2 the boxes take the color of what they go around. The boxes in scene 1 should follow the same rule, white here.
Answer: Fixed. The boxes in `steady_puzzle` and `start_equal` are white, like what they go around. The one around "441 W warming" in `one_hour` stays yellow, like its text.

## Images opened

- s01-1-heater_in-mid.png
- s01-1-heater_in.png
- s01-2-temp_curve-mid.png
- s01-2-temp_curve.png
- s01-3-steady_puzzle-mid.png
- s01-3-steady_puzzle.png
- s01-4-wall_loss-mid.png
- s01-4-wall_loss.png
- s01-5-coffee-mid.png
- s01-5-coffee.png
- s01-6-start_equal-mid.png
- s01-6-start_equal.png
- s01-7-start_steep.png
- s01-8-diff_grows-mid.png
- s01-8-diff_grows.png
- s01-9-one_hour-mid.png
- s01-9-one_hour.png
- s01-10-question_prompt.png
- s01-11-think-mid.png
- s01-11-think.png
- s02-1-equal_answer-mid.png
- s02-1-equal_answer.png
- s02-2-almost_equal-mid.png
- s02-2-almost_equal.png
- s02-3-steady_state-mid.png
- s02-3-steady_state.png
- s02-4-term_q.png
- s02-5-term_loss.png
- s02-6-term_warm.png
- s02-7-term_slope-mid.png
- s02-7-term_slope.png
- s02-8-eq_zero.png
- s02-9-final_state-mid.png
- s02-9-final_state.png
