# Apunte 1: Temperatura de una habitación (p. 1)

Una habitación tiene capacidad térmica $C$ (en J/°C) y pierde calor hacia el exterior a través de una resistencia térmica $R$ (en °C/W). Un calefactor entrega una potencia $q$ (en W).

- $T$: temperatura interior. $T_e$: temperatura exterior, constante.
- Calor que se pierde por las paredes: $q_p = \dfrac{T - T_e}{R}$. Aumenta con la diferencia de temperatura.

**Balance de energía.** Lo que se acumula en la habitación es lo que cambia su temperatura:

$$C \frac{dT}{dt} = q + \frac{T - T_e}{R}$$

**Régimen permanente.** Con $q$ constante, la temperatura deja de cambiar cuando el calor que entra iguala al que se pierde. Entonces $T_\infty = T_e + R\,q$.

**Respuesta.** Si la habitación arranca a la temperatura exterior, $T(t) = T_e + R\,q\,(1 - e^{-t/\tau})$, con $\tau = R\,C$, la constante de tiempo. En $t = \tau$ la habitación recorrió el 63 % del cambio.

**Ejemplo.** $R = 0{,}01$ °C/W, $C = 360\,000$ J/°C, $q = 1200$ W, $T_e = 10$ °C. Resulta $T_\infty = 22$ °C y $\tau = 3600$ s, es decir, una hora.
