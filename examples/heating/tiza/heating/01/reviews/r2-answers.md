r2-fact-checker 1: fixed, Scene 02 now says "When they nearly match, almost nothing is left for the room, and the temperature practically stops rising", matching cause and effect and the outline.
r2-fact-checker 2: fixed, rewrote the equation part from the updated outline with no letters or resistance claim in the narration.
r2-fact-checker 3: fixed, in `term_warm` the left side `C dT/dt =` appears together as one group with the equals sign, never showing `dT/dt =` without `C`.
r2-fact-checker 4: no change needed, the script keeps the minus sign on the loss as decided in the outline and the handout's sign error stays for the final list in chat.
r2-teacher 1: fixed, Scene 01 paragraph 1 now flags the puzzle ("That's odd, since the heater never changes") before paragraph 2 begins explaining the wall losses.
r2-teacher 2: fixed, replaced "more escapes" with "more heat is lost" in both places.
r2-teacher 3: fixed, the coffee sentence now names "the difference between hot coffee and cold outdoor air" instead of "that difference", showing both the coffee-to-air pair and the colder winter air, and the next paragraph explicitly returns to the room when the heater turns on.
r2-teacher 4: fixed, replaced the 600 W / 600 W midpoint with the updated outline's 1 h point (`one_hour`: 17.6 °C, with the 1200 W heater arrow kept in view split into 759 W lost and 441 W left).
r2-teacher 5: fixed, Scene 02 paragraph 1 now says "practically stops rising" with almost 1200 W lost near 22 °C, while `eq_zero` and `final_state` show the exact 22 °C steady state where both arrows are 1200 W and nothing remains to warm the room.
r2-teacher 6: fixed, rewrote the equation section from the updated outline with no letters in the narration, and `q` appears on screen with the label "heat coming in".
r2-teacher 7: fixed, rewrote the equation section from the updated outline with no letters or division-by-R explanation in the narration; on screen `(T - T_o)/R` appears with the label "heat lost" and `T - T_o` beside the temperature difference arrow.
r2-teacher 8: fixed, rewrote the equation section from the updated outline so the voice states the balance plainly ("From the heat coming in, we subtract the heat lost, and what remains warms the room. The more heat remains, the faster the temperature rises."), each group on screen carries its idea label, `C dT/dt =` appears together, `dT/dt` is tied to the slope, and the final sentence links nothing remaining to the temperature not rising anymore.
r2-teacher 9: fixed, removed the spoken reference to `C`; on screen `C` only gets a small "thermal capacity" label next to the room and appears together with `dT/dt =` so no false intermediate equation appears.
r2-language-editor 1: fixed, replaced "more escapes" with "more heat is lost" in both places.
r2-language-editor 2: fixed, changed "the same heat" to "a steady amount of heat".
r2-language-editor 3: fixed, changed "The temperature... flattens out" to "The temperature rises quickly at first, then more slowly until it practically stays put."
r2-language-editor 4: fixed, rewrote the coffee example as one sentence with the reason before the conclusion, naming "hot coffee and cold outdoor air" instead of "hot coffee outdoors" and "that difference".
r2-language-editor 5: fixed, opened the paragraph with "When the heater turns on, the room starts at the outside temperature. With no difference, nothing is lost yet", bringing the listener back from the coffee, saying what starts, avoiding comparing a room to a temperature, and reconciling the start with wall losses.
r2-language-editor 6: fixed, rewrote the step as "so more heat is lost while the heater stays steady. Less heat is left for the room, and it warms more slowly", placing both causes before the result.
r2-language-editor 7: fixed, replaced the fragment with the complete sentence "The room has to lose as much heat as comes in." and started the next sentence with "While it warms, the loss gets closer to that amount." so they don't run together and the tie to the answer is explicit.
r2-language-editor 8: fixed, removed "the heater's power" and referred back to "that amount".
r2-language-editor 9: fixed, changed "so the temperature stops rising" to "and the temperature practically stops rising" to match "almost nothing is left".
r2-language-editor 10: fixed, rewrote the equation section from the updated outline with no letters, stating the subtraction and its result in one plain sentence ("From the heat coming in, we subtract the heat lost, and what remains warms the room.").
r2-language-editor 11: fixed, removed "so that loss is..." when rewriting the equation section without letters.
r2-language-editor 12: fixed, removed "Higher wall resistance R lets less out" when rewriting the equation section from the updated outline without letters.
r2-language-editor 13: fixed, replaced bare "is left" with "heat remains" and "nothing remains to warm the room" in Scene 02 (and kept "for the room" wherever "left" is used), removing ambiguity with heat leaving or running out.
r2-language-editor 14: fixed, removed "How fast also depends on the room, and that's C." when rewriting the equation section from the updated outline.
r2-language-editor 15: fixed, removed "the right side is zero, so the temperature stops rising" and ended with "When nothing remains to warm the room, the temperature doesn't rise anymore", following directly from "The more heat remains, the faster the temperature rises."
r2-language-editor 16: fixed, varied the connectors across both scenes so ", so" appears only twice instead of five times, and never twice in a row.
r2-language-editor 17: fixed, reduced "every second" from five occurrences to two, keeping it only on the first mention of heat coming in and the first mention of heat lost as the outline specifies.
