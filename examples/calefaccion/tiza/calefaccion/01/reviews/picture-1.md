## 1. serious
Where: s02-3-equilibrio.png
Problem: the image shows the wrong instant. The script says this moment stays at 5 h and highlights the heater at 1200 W next to the outgoing arrows at 1192 W, with the room at 21,9 °C. The image is already back at 1 h: 17,6 °C, 759 W lost, 441 W left, steep tangent, nothing highlighted. No other image shows the highlight either: s02-2 only has a box around "8 W para calentar". So the draft gives no evidence that the main idea of the scene (what enters ≈ what leaves) is ever pointed out. It should hold at 5 h with the heater and the arrows highlighted, and go back to 1 h only when `entra` starts, as the script says.
Answer: Fixed. The highlight was there, but it lasted about 1 s fully drawn and the return to 1 h began early. The heater (1200 W) and the arrows (1192 W) now stay boxed at 5 h for about 2.4 s, see s02-3-equilibrio-mid. The return moved to "En cualquier momento de la subida" and still ends before `entra`, so the equation starts at 1 h. That is why s02-3-equilibrio, taken just before `entra`, shows 1 h.

## 2. serious
Where: s02-6-ecuacion.png
Problem: two labels the script asks for are missing: C as "capacidad térmica" next to the room, and dT/dt as "qué tan rápido sube T" next to the tangent. They aren't in s02-7 either, so C is never explained on screen, and the narration doesn't name it. Nothing connects dT/dt with the tangent. Both labels should be there and still visible at the end of this moment. The link between C dT/dt and the 441 W (matching boxes) is fine.
Answer: Fixed. Both labels now stay until the end of `ecuacion`, about 2.7 s, and leave when `limite` starts. They are in s02-6-ecuacion-mid and s02-6-ecuacion.

## 3. serious
Where: s01-6-todo_calienta.png, and the same in s01-7-paredes.png
Problem: at "tiempo: 0 h" the bar reads "1 W perdidos" and "1199 W para calentar", while the narration says nothing is lost and everything that enters heats the room. It should read 0 W and 1200 W. In s01-7, at "tiempo: 0,5 h", it reads 473 W and 727 W; the script and the calculations give 472 W and 728 W. The clock probably starts moving toward the next moment slightly too early (s01-5 also shows the next moment's bar fading in). The numbers should stay at the exact instant until the next moment starts.
Answer: Fixed. In `paredes`, `reparto` and `acerca` the clock now waits for the word itself instead of starting 0.3 s before it. The bar reads 0 W and 1200 W at 0 h, and 472 W and 728 W at 0,5 h, until the next moment starts.

## 4. minor
Where: s02-6-ecuacion.png
Problem: the time axis goes from 0–6 h to 0–10 h while everything is still at 1 h. The tangent looks clearly steeper than in s02-5, although dT/dt is the same (441 W in both), and this happens in the moment that explains how fast the temperature rises. The axis should stay at 0–6 h here and stretch in `limite`, or be 0–10 h from the start of the scene.
Answer: Fixed. The time axis goes from 0 to 10 h in both scenes from the start, so nothing is rescaled.

## 5. minor
Where: s02-5-pierde.png
Problem: "potencia del calefactor →" stays to the left of the whole expression, so it can be read as "potencia del calefactor → q − (T − T_e)/R", as if the heater's power were the result of the subtraction. It's also where "C dT/dt =" goes next. Put the label above or below q, or remove it when the second term appears.
Answer: Fixed. "q potencia del calefactor" is now inside the room, over the heater, and nothing is written to the left of the expression.

## 6. minor
Where: s02-5-pierde.png
Problem: the area between the room and the graph is crowded. "R resistencia térmica" floats at the corner of the room, with nothing tying it to the wall, and ends almost against "temperatura (°C)" and the 22 of the axis. The R of the fraction is also just above "temperatura (°C)", and that repeats in s02-6 and s02-7. Point the label at the wall with a short line, and leave more space between the equation and the graph.
Answer: Fixed. A short line ties "R resistencia térmica" to the wall. The room moved left and the graph is a little smaller and lower, so there is space around the label and between the equation and the graph.

## 7. minor
Where: s02-5-pierde.png, s02-6-ecuacion.png, s02-7-limite.png
Problem: T and T_e are never tied to the two temperatures in the drawing. Only the difference is marked (7,6 °C = T − T_e), and that mark is gone in s02-6. Adding T next to 17,6 °C and T_e next to "afuera 10 °C" would let the viewer read the equation on the drawing.
Answer: Fixed. From `pierde` to the end, T is next to the inside temperature and T_e next to "afuera 10,0 °C". "7,6 °C = T − T_e" also stays through `ecuacion`.

## 8. minor
Where: s02-1-acerca.png, s02-2-casi_plana.png
Problem: the two images are the same except for the box around "8 W para calentar". The run to 5 h is already finished before `casi_plana`, so nothing moves when the narration says the temperature practically stops changing, and the box points to the watts instead of the temperature. Reach 5 h in `casi_plana`, or highlight 21,9 °C and the flat part of the curve there.
Answer: Fixed, both ways. The clock reaches 4 h in `acerca` and goes from 4 to 5 h in `casi_plana`, while the temperature only goes from 21,8 to 21,9 °C. The box is now around the temperature, and the point on the flat part of the curve flashes when it arrives.

## 9. minor
Where: s02-7-limite.png
Problem: the line at 22 °C was thin, gray and dashed in every earlier image, and here it turns red and dotted, a color used for nothing else. The "22 °C" label repeats the 22 of the axis. The orange tangent lies on top of the red dots from 6 h on, and the colors mix, so the horizontal tangent, which is the point of this moment, is hard to see. Keep the line gray and let the tangent stand out.
Answer: Fixed. The red line and its label are gone. The 22 °C line stays thin, gray and dashed, and the tangent lies on it in yellow.

## 10. minor
Where: s01-5-arranque.png, s01-6-todo_calienta.png, s02-2-casi_plana.png, s02-3-equilibrio.png
Problem: the room and the graph change height twice: they move up when the bar appears (s01-5 to s01-6) and partway down again when the equation is about to appear (s02-2 to s02-3). Reserving the space for the bar and the equation from s01-2 would keep them in place.
Answer: Fixed. From `curva` on, the room and the graph keep one place in both scenes, with space kept for the bar and the equation. The close-up of the room at the start of scene 01 still opens to the full frame when the graph appears.

## 11. minor
Where: s01-5-arranque.png, s01-6-todo_calienta.png, s02-1-acerca.png, s02-2-casi_plana.png
Problem: the same value changes format between images: "10 °C" and "10,0 °C", "0 °C" and "0,0 °C", "5,0 h" and "5 h". The text jumps with no change in the value. Use one format for each quantity.
Answer: Fixed. Temperatures and hours always have one decimal and watts have none, in both scenes. The axis marks stay as whole numbers.

## Images opened
- s01-1-calefactor.png
- s01-2-curva.png
- s01-3-escape.png
- s01-4-cafe.png
- s01-5-arranque.png
- s01-6-todo_calienta.png
- s01-7-paredes.png
- s01-8-reparto.png
- s02-1-acerca.png
- s02-2-casi_plana.png
- s02-3-equilibrio.png
- s02-4-entra.png
- s02-5-pierde.png
- s02-6-ecuacion.png
- s02-7-limite.png
