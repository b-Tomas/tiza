# Picture review, round 2

Times are counted from the start of the whole draft (scene 02 starts at 41.67 s). The numbers, curves, formulas and signs match the script, `calculations.py` and the conventions in every image.

## 1. serious
Where: s02-7-limite.png
Problem: the conclusion of the video can't be read. The voice says "Cuando no queda nada" from 68.4 to 69.3 s while the picture still shows 1 h and "441 W para calentar". Then everything goes from 1 h to 8 h between 69.6 and 70.5 s, together with "→ 0", and the video ends at 70.9 s. The final state (22,0 °C, 1200 W perdidos, 0 W para calentar, flat tangent, → 0) is on screen for less than half a second. It should start moving at "Cuando no queda nada", reach 0 W by "deja de subir", and then hold still for 2 or 3 seconds before the end.
Answer: Fixed. The clock starts moving at "no queda nada" and the bar reaches 0 W at about 69.6 s, just before "deja de subir". The new pause at the end keeps the final state on screen, completely still for the last 3 s or so.

## 2. minor
Where: s01-1-calefactor.png, s01-2-curva-mid.png
Problem: the picture runs behind the voice. "Al principio la temperatura sube rápido" is said from 4.0 to 6.0 s over a still room at 10,0 °C, with nothing moving from 2.7 to 6.4 s. The fast rise is drawn from 7.2 to 8.3 s, during and after "cada vez más despacio". The chart should come in at "Al principio", with the steep part drawn on "sube rápido" and the flat part on "cada vez más despacio".
Answer: Fixed. The chart comes in at "Al principio". The curve is at 2,1 h (20,5 °C) when "sube rápido" ends, and it draws the flat part during "cada vez más despacio".

## 3. minor
Where: s02-5-pierde.png, s02-6-ecuacion.png
Problem: "es lo que queda para calentar" is said from 62.9 to 64.5 s, but nothing points at the 441 W then. What appears at that time is the label of R. C dT/dt arrives from the 441 W at 66.5 s and both are boxed at 67 s, when the voice is already on "sube la temperatura". The 441 W (label or yellow part of the bar) should be highlighted when it's named.
Answer: Fixed. A yellow box appears around "441 W para calentar" at "lo que queda para calentar" and stays until the end. C dT/dt comes out of it afterwards.

## 4. minor
Where: s02-6-ecuacion.png, s02-7-limite.png
Problem: when the equation is finally complete, q and R no longer have a label: both leave at 65.5 s, one second before C dT/dt arrives. "R resistencia térmica" is readable for only about 2 s, and the voice never names it. There is free space for R where it was, and q could stay as a short "q" beside the heater's 1200 W, the way T and T_e stay beside their temperatures.
Answer: Fixed. When the equation is completed, q moves next to the heater's 1200 W and stays there. "R resistencia térmica" stays by the wall while the equation is explained, and in `limite` it's reduced to "R", so it doesn't crowd the arrows as they grow.

## 5. minor
Where: s02-7-limite.png
Problem: the script asks to show that (T − T_e)/R equals q (1200 W). The picture only shows "→ 0" for the whole subtraction. Nothing links the fraction to "1200 W perdidos" or q to "entran 1200 W" except the color, and "= T − T_e" has left the chart. Boxing those two values, or writing 1200 W under each term, would show why the result is zero.
Answer: Fixed. In `final`, "1200 W" appears under q and under (T − T_e)/R, in the color of each term. "→ 0" stays to the right. The terms of the equation are a little further apart to make room.

## 6. minor
Where: s02-3-equilibrio-mid.png
Problem: the boxed "1192 W" sits under one of the four arrows, so it can be read as what that single arrow carries. It should be tied to all four, for example with "salen 1192 W" or placed away from any one arrow.
Answer: Fixed. It now says "salen 1192 W", boxed and centered under the room, away from any one arrow.

## 7. minor
Where: s01-3-escape.png, s01-4-cafe.png
Problem: nothing says that the blue arrows are heat. Blue usually means cold, and in the coffee picture they are next to "aire frío", so they can be read as cold air. A small "calor" beside the first arrows, in the same blue, would fix the meaning for the rest of the video.
Answer: Fixed. "calor", in the same blue, is above one of the first arrows in `escape`. It's written only that once, so the coffee picture doesn't have it.

## 8. minor
Where: s01-6-todo_calienta.png, s01-7-paredes.png, s01-8-reparto.png, s02-1-acerca.png
Problem: the yellow tangent has no label from 28 s until 66 s, when "qué tan rápido sube T" appears. During that time the viewer has to guess what the line is, and its tilt is what shows the slowing down. A short label such as "qué tan rápido sube" when it first appears would be enough.
Answer: Fixed. "qué tan rápido sube" appears with the tangent in `todo_calienta` and leaves when the room starts to warm up. It isn't repeated until dT/dt is explained in scene 02.

## 9. minor
Where: s01-7-paredes.png, s01-8-reparto.png
Problem: the arrow "diferencia" starts at the bottom axis, which only works because the axis is at 10 °C, the outside temperature. The chart doesn't say so. Writing "afuera" by the 10, or on a faint line there, would show what the difference is measured from.
Answer: Fixed. "afuera" is written next to the 10 of the axis, in gray, in both scenes.

## 10. minor
Where: s01-4-cafe-mid.png, s01-4-cafe.png
Problem: the picture is still from 17.4 to 21.5 s, while the voice says the rule "cuanto mayor es la diferencia, más calor se pierde". The cups show different arrows and different air, but the word "diferencia" isn't connected to anything. Marking a big and a small difference at that moment would connect them.
Answer: Fixed. In the new moment `diferencia`, a line marks the coffee's temperature, the same for both cups, and another marks the air's, much lower in winter. A blue arrow labeled "diferencia" joins them, long in winter and short in summer.

## 11. minor
Where: s02-6-ecuacion.png
Problem: in "qué tan rápido sube T", the T is upright and in the text font. Everywhere else, including the dT/dt right beside it, the temperature is an italic T.
Answer: Fixed. The T is now the same italic T as in the formulas.

## 12. minor
Where: s02-7-limite.png
Problem: the tangent runs past the end of the time axis, to about 10,4 h, and ends close to the edge of the frame. It should stop at 10.
Answer: Fixed. The tangent stops at the end of the time axis.

## Images opened

- s01-1-calefactor-mid.png, s01-1-calefactor.png
- s01-2-curva-mid.png, s01-2-curva.png
- s01-3-escape-mid.png, s01-3-escape.png
- s01-4-cafe-mid.png, s01-4-cafe.png
- s01-5-arranque-mid.png, s01-5-arranque.png
- s01-6-todo_calienta-mid.png, s01-6-todo_calienta.png
- s01-7-paredes-mid.png, s01-7-paredes.png
- s01-8-reparto-mid.png, s01-8-reparto.png
- s02-1-acerca-mid.png, s02-1-acerca.png
- s02-2-casi_plana-mid.png, s02-2-casi_plana.png
- s02-3-equilibrio-mid.png, s02-3-equilibrio.png
- s02-4-entra.png
- s02-5-pierde-mid.png, s02-5-pierde.png
- s02-6-ecuacion-mid.png, s02-6-ecuacion.png
- s02-7-limite.png

Extra images taken from the draft: two per second for the whole video, and closer ones from 58.5 to 62.5 s, 65.1 to 66.8 s and 69.4 to 70.9 s.
Single frames at 2.6, 6.4, 7.27, 8.3, 17.4, 21.5, 32.8, 38.1, 44.8, 56.1, 58.3 and 65.4 s.

## Earlier findings

Read after writing everything above. All 11 findings of picture-1.md show as solved.

1. Solved. The heater (1200 W) and the arrows (1192 W) are boxed at 5 h, fully drawn at 56.1 s and still there at 58.3 s. The return to 1 h comes after that, with a rewind mark. s02-3-equilibrio.png shows 1 h only because it's taken at the end of the moment.
2. Solved. "C capacidad térmica" and "dT/dt qué tan rápido sube T" are in s02-6-ecuacion-mid.png and s02-6-ecuacion.png, for about 2.7 s. Finding 4 above is about q and R, which now leave when these two arrive.
3. Solved. The bar reads 0 W and 1200 W in s01-6, and 472 W and 728 W in s01-7. The frames at 32.8, 38.1 and 44.8 s, just before each change, hold the exact values.
4. Solved. The time axis is 0 to 10 h in every image, and the tangent at 1 h is the same in s01-8, s02-4, s02-5 and s02-6.
5. Solved. "q potencia del calefactor" is inside the room and nothing is written to the left of the expression in s02-5.
6. Solved. A line ties R to the wall, and there is clear space around the label and between the equation and the chart.
7. Solved. T and T_e are beside their temperatures from s02-5 to s02-7, and "7,6 °C = T − T_e" stays in s02-6. It leaves in s02-7, see finding 5 above.
8. Solved. s02-1 ends at 4,0 h and s02-2 at 5,0 h, with the box around 21,9 °C.
9. Solved. The 22 °C line is gray and dashed in every image, and the yellow tangent stands out in s02-7.
10. Solved. The room and the chart keep the same place from s01-2 to s02-7, apart from the coffee picture.
11. Solved. Temperatures and hours have one decimal and watts have none in every image.
