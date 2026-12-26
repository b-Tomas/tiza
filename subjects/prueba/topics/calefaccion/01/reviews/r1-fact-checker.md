## 1. minor
Where: scene 02, "Lo que cuesta calentar la habitación es su capacidad térmica, que llamamos C."
Problem: falta "cada grado". La capacidad térmica es el calor que hace falta para subir la temperatura un grado (J/°C, handout p.1), no lo que cuesta calentar la habitación en total. Así como está, se puede confundir con la energía total: en el ejemplo, llevarla de 10 a 22 °C requiere 360 000 × 12 = 4,32 MJ solo de calor acumulado, más lo que se pierde en el camino. Además, sin el "por grado" no se entiende por qué C multiplica a la derivada: calor por grado × grados por segundo = potencia. Versión correcta: "El calor que hace falta para subir la habitación un grado es su capacidad térmica, que llamamos C."
Answer:

## 2. minor
Where: scene 01, "Al arrancar, adentro y afuera están a la misma temperatura, así que no se pierde nada."
Problem: está dicho como si pasara siempre que se prende un calefactor, y es una condición del ejemplo. El handout p.1 lo pone como hipótesis: "Si la habitación arranca a la temperatura exterior". Si arranca más caliente que afuera, ya pierde calor desde el principio: a 15 °C, con 10 °C afuera, son (15 − 10)/0,01 = 500 W. El resto de la explicación sigue valiendo. Alcanza con marcarlo como supuesto, por ejemplo "Supongamos que al arrancar adentro y afuera están a la misma temperatura. Entonces no se pierde nada."
Answer:

## 3. minor
Where: scene 01, "- «se usa para calentar» → `todo_calienta`: toda la flecha de 1200 W queda adentro y se resalta el tramo empinado inicial de la curva"
Problem: que los 1200 W queden adentro vale solo en el instante inicial, no en un tramo. A los 5 minutos ya se pierden 96 W (8 %), a los 15 minutos 265 W (22 %) y a la media hora 472 W (39 %). Si se resalta un tramo visible de la curva junto a "no se pierde nada", la pantalla afirma algo que ahí ya no es cierto. Versión correcta: resaltar el punto de arranque con su recta tangente (12 °C por hora), o un tramo de pocos minutos.
Answer:

## 4. minor
Where: scene 02, "- «menos lo que se pierde» → `pierde`: se completa la ecuación con - (T - T_e)/R", y "Fuentes: handout p.1"
Problem: el error está en el material, no en el guion. El handout p.1 imprime C dT/dt = q + (T − T_e)/R, con más. El guion usa menos, que es lo correcto y coincide con `conventions.md`. Pero la fuente citada no dice lo que se ve en pantalla, y quien compare el video con el apunte va a encontrar signos distintos sin aviso. El esquema ya decidió no mencionarlo en el video y dejarlo para la lista final del chat. Falta que "Fuentes" lo diga, por ejemplo "handout p.1, con el signo de la pérdida corregido", y que el aviso no se pierda.
Comprobación independiente del signo:
- Con más, dT/dt = 0 da T = T_e − Rq = −2 °C, y la misma página da T∞ = T_e + Rq = 22 °C.
- Al derivar la T(t) del apunte queda C dT/dt = q·e^(−t/τ), que es igual a q − (T − T_e)/R.
- Al integrar el balance numéricamente (Runge-Kutta 4, sin usar la fórmula de T(t)), con menos da 22,0 °C a las 8 h. Con más da 30,6 °C a la hora y más de 35 000 °C a las 8 h.
Answer:

## Qué se revisó sin encontrar errores

- **Fuente:** se abrió el handout p.1 y se comparó con cada afirmación. q constante, pérdida que crece con T − T_e, balance de energía y régimen permanente están respaldados, salvo el signo del punto 4. Las notas copian bien la página.
- **Números:** se rehicieron integrando el balance con Runge-Kutta 4, sin la fórmula exponencial, y controlando que energía entregada = acumulada + perdida. Coinciden con `calculations.py` y con la pantalla: 759 W y 441 W (a 1 h), 1038 W a 20,4 °C (a 2 h), 1192 W y 8 W a 21,9 °C (a 5 h), final 22 °C.
- **Causa y efecto:** la cadena es correcta. Sube T, crece T − T_e, crece la pérdida, queda menos para calentar y baja la pendiente. No dice que el calefactor entregue menos.
- **Final:** "casi quieta", "casi no sobra nada" y "prácticamente deja de cambiar" son correctos, porque T se acerca a 22 °C sin llegar en tiempo finito. En `equilibrio` las flechas iguales son una aproximación válida: a las 5 h la diferencia es de 0,7 %.
- **Símbolos, unidades y signos:** C, q, T, T_e y R coinciden con `conventions.md`. Los dos lados de la ecuación están en W.
