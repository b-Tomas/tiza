# Handout 1: Temperature of a room (p. 1)

A room has thermal capacity $C$ (in J/°C) and loses heat to the outside through a thermal resistance $R$ (in °C/W). A heater delivers a power $q$ (in W).

- $T$: inside temperature. $T_o$: outside temperature, constant.
- Heat lost through the walls: $q_l = \dfrac{T - T_o}{R}$. It increases with the temperature difference.

**Energy balance.** What builds up in the room is what changes its temperature:

$$C \frac{dT}{dt} = q + \frac{T - T_o}{R}$$

**Steady state.** With $q$ constant, the temperature stops changing when the heat coming in equals the heat lost. Then $T_\infty = T_o + R\,q$.

**Response.** If the room starts at the outside temperature, $T(t) = T_o + R\,q\,(1 - e^{-t/\tau})$, where $\tau = R\,C$ is the time constant. At $t = \tau$ the room has covered 63% of the change.

**Example.** $R = 0.01$ °C/W, $C = 360{,}000$ J/°C, $q = 1200$ W, $T_o = 10$ °C. This gives $T_\infty = 22$ °C and $\tau = 3600$ s, that is, one hour.
