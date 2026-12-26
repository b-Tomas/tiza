## 1. minor
Where: escena 02, `entra`: "se forma C dT/dt = q conectando C dT/dt con esos 441 W"
Problem: hasta que llega `pierde` queda en pantalla una igualdad completa y falsa, C dT/dt = q, mientras la barra muestra que C dT/dt vale 441 W y q vale 1200 W. Son unas 23 palabras de narración, entre 7 y 8 segundos al ritmo del esquema, suficiente para pausar y copiarla. La versión correcta es C dT/dt = q − (T − T_e)/R (conventions.md). Alcanza con que en «menos la pérdida» ya aparezca el signo menos con un lugar para la pérdida (por ejemplo, el bloque de 759 W) y que `pierde` lo reemplace por (T − T_e)/R.
Answer:

## 2. minor
Where: escena 02, de `equilibrio` a `pierde`: "junto a la pendiente de la curva a 1 h" y "la barra fija de 1200 W vuelve a 1 h, con 759 W perdidos y 441 W que sobran"
Problem: la pantalla mezcla dos instantes. `equilibrio` deja la habitación cerca de 22 °C con flechas de ≈ 1200 W, y solo la barra vuelve a 1 h, recién en `entra`. En `derivada` la pendiente es la de 1 h pero la barra sigue en casi equilibrio. En `pierde` se marca T − T_e en una habitación a ~22 °C (diferencia de 12 °C, que da 1200 W) al lado de una barra con 759 W perdidos. A 1 h la habitación está a 17,6 °C, la diferencia es 7,6 °C y la pérdida es 7,6/0,01 ≈ 759 W (integración numérica propia: 17,585 °C, 758,5 W, 441,5 W). Curva, habitación, flechas y barra tienen que volver juntas a 1 h, a más tardar en `derivada`.
Answer:

## 3. minor
Where: escena 01, "Como entra siempre el mismo calor, queda menos adentro."
Problem: dicho así puede entenderse que la habitación tiene cada vez menos calor, y es al revés: el calor acumulado crece todo el tiempo, porque C (T − T_e) sube con T (a 1 h ya se guardaron 2,73 MJ de los 4,32 MJ que entraron). Lo que se achica es la parte de cada segundo que queda para calentar. La barra lo muestra bien; la frase necesita el "por segundo" o decir que queda menos para calentar.
Answer:

## 4. minor
Where: escena 02, "Cuanto más frenan el calor las paredes, menos escapa, así que esa pérdida es la diferencia de temperatura dividida por la resistencia térmica R."
Problem: falta la condición "a igual diferencia de temperatura", y acá importa porque la escena acaba de mostrar que la pérdida termina casi igual al calor que entra. Eso vale para cualquier R: con R = 0,02 °C/W la pérdida también tiende a 1200 W, solo que la habitación termina en 34 °C en vez de 22 °C y tarda más. Sin la condición, el alumno puede concluir que con mejores paredes la pérdida final es menor. Además, "menos escapa" justifica que R vaya dividiendo, pero no la fórmula entera, que en el apunte es una definición (p. 1); el "así que" promete más de lo que demuestra.
Answer:

## Qué se verificó

**Material.** El balance impreso en handout p. 1, C dT/dt = q + (T − T_e)/R, está mal. Contradice la misma página: con ese signo el régimen permanente daría T_e − R q = −2 °C en vez de 22 °C. Integrándolo aparte, la habitación llega a 30,6 °C en 1 h y a más de 35 000 °C en 8 h, acelerando. El guion usa el signo menos, como conventions.md, y lo declara en las fuentes. Falta que siga en la lista final para el chat, como pide el esquema.

**Números.** `calculations.py` corrido y comparado con una integración RK4 propia del balance, sin la solución exponencial y sin importar nada del archivo. Coinciden todos los del guion: 10 °C al arrancar con pérdida 0; a 1 h, 759 W perdidos y 441 W que sobran (suman 1200); a 5 h, 1192 W y 8 W, con 21,9 °C; final 22 °C.

**Causa y efecto.** Correcto: sin diferencia de temperatura no hay pérdida; al subir T crece la diferencia y con ella la pérdida (p. 1); con q fijo sobra menos y dT/dt baja. También es correcto que se detiene "prácticamente" y "casi", porque la temperatura se acerca a 22 °C sin llegar.

**Símbolos, unidades y signos.** C, R, q, T y T_e coinciden con el apunte y con conventions.md. "Calor por grado" (J/°C) por "grados por segundo" (°C/s) da W, la unidad de "lo que sobra". Decir "calor" por potencia es el mismo uso del apunte ("el calor que entra iguala al que se pierde"), y el guion abre con "calor por segundo". La ecuación final de `pierde` es la correcta.

**Fuente.** "El calor va de lo más caliente a lo más frío" no está dicho en p. 1, que solo da q_p = (T − T_e)/R; es física general y es correcto.
