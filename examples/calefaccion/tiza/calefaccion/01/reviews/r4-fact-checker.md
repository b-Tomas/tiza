# Fact check, round 4 (after the final edit)

No serious findings. One minor finding, on screen only. The narration needs no changes.

## 1. minor
Where: scene 02, on screen, `limite`: "todo el conjunto (habitación, flechas, barra y curva) avanza junto hasta el equilibrio en 22 °C, donde (T − T_e)/R iguala a q (1200 W), la resta se hace cero y la tangente con dT/dt queda horizontal"
Problem: the room approaches 22 °C but never reaches it at a finite time (handout p.1: T(t) = T_e + R q (1 − e^(−t/τ))). The beat gives no time for the point on the curve, and `casi_plana` has just shown 1192 W lost and 8 W left at 5 h. If the point stops at or near 5 h, the same place on the curve would show two different sets of values. If it stops later, the screen says the balance is exactly zero at a given hour.
How I know: integrating the balance, the temperature rounds to 22,0 °C from about 5,5 h, but the loss only rounds to 1200 W from about 7,8 h (at 8 h: 21,996 °C, 1199,6 W lost, 0,4 W left).
Correct version: either move the point to 8 h or later, where the rounded values really are 22,0 °C, 1200 W and 0 W, or show this state as the limit (a dashed line at 22 °C that the curve approaches), without an hour. The narration "Cuando no queda nada, deja de subir" is conditional and is correct as it is.
Answer:

## What I checked

**New or changed narration**
- Coffee comparison (scene 01): true. For the same cup at the same starting temperature, the loss grows with the difference from the air. It is not in the handout, it is the script's own example, but the rule it illustrates is on p.1 ("Aumenta con la diferencia de temperatura"). In `cafe`, big arrows toward cold air and small ones toward mild air are the right way round. The comparison assumes both cups are equally hot, so they should be drawn the same.
- Scene 01, start: at 0 h the difference is 0 °C, the loss is 0 W and the full 1200 W heats the room. The steepest slope is there (12 °C/h).
- Scene 01, slowing down: the order of causes is right (temperature up, difference up, loss up, less left to heat, slower rise). The slope falls from 12 to 7,3 °C/h at 0,5 h and 4,4 °C/h at 1 h.
- Scene 02, first paragraph: true, and "casi iguala" and "prácticamente" state the limit correctly. At 5 h the loss is 99,3 % of what enters and the slope is 0,08 °C/h.
- Scene 02, second paragraph: true at every moment of the rise, and it matches C dT/dt = q − (T − T_e)/R term by term. "De eso depende" is right: dT/dt is what is left divided by C, which is constant.

**Numbers on screen**, redone by integrating the balance step by step (Runge-Kutta, without the exponential formula) and compared with `calculations.py`:

| Time | T | Lost | Left to heat |
|---|---|---|---|
| 0 h | 10,0 °C | 0 W | 1200 W |
| 0,5 h | 14,7 °C | 472 W | 728 W |
| 1 h | 17,6 °C | 759 W | 441 W |
| 5 h | 21,9 °C | 1192 W | 8 W |

All match the script and `calculations.py`. The energy also adds up: what entered minus what was lost equals C·(T − T_e) at every time. The 7,6 °C difference at 1 h is right (7,585), and so is linking C dT/dt to the 441 W.

**Terms, symbols and signs**: q, T, T_e, R and C are named as in the handout and `conventions.md`, and the loss is subtracted as `conventions.md` says.

**Error in the material (already corrected in the script)**: handout p.1 prints the balance as C dT/dt = q + (T − T_e)/R. The plus is wrong. With it, the balance would be zero at −2 °C, not at the 22 °C the same page gives, and the temperature would rise faster and faster. With the minus, it gives 22 °C. The outline leaves this out of the video on purpose and passes it to the chat, so it is not counted as a finding.
