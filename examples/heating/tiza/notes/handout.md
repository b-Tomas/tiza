# Notes: Handout 1, Temperature of a room

Covers all of `handout.md`, which is one page. It has no figures or diagrams.

## Notation

| Symbol | Meaning | Unit | Source |
|---|---|---|---|
| $C$ | thermal capacity of the room | J/°C | (handout p.1) |
| $R$ | thermal resistance through which the room loses heat to the outside | °C/W | (handout p.1) |
| $q$ | power the heater delivers | W | (handout p.1) |
| $T$ | inside temperature | °C in the example | (handout p.1) |
| $T_o$ | outside temperature, constant | °C in the example | (handout p.1) |
| $q_l$ | heat lost through the walls | not stated | (handout p.1) |
| $T_\infty$ | temperature in steady state | °C in the example | (handout p.1) |
| $\tau$ | time constant | s in the example | (handout p.1) |
| $t$ | time; not defined in words | not stated | (handout p.1) |

- Sign convention: $q_l$ is heat *lost*, and its formula is positive when $T$ is above $T_o$. The page states no other sign convention. See the first doubt. (handout p.1)

## Content

- The setup: a room with thermal capacity $C$ loses heat to the outside through a thermal resistance $R$. A heater delivers a power $q$. (handout p.1)
- Heat lost through the walls: $q_l = \dfrac{T - T_o}{R}$. "It increases with the temperature difference." (handout p.1)
- Energy balance, in words: "What builds up in the room is what changes its temperature." (handout p.1)
- Energy balance, exactly as printed: $C \dfrac{dT}{dt} = q + \dfrac{T - T_o}{R}$. **Don't use it without reading the first doubt.** (handout p.1)
- Steady state: with $q$ constant, "the temperature stops changing when the heat coming in equals the heat lost". Then $T_\infty = T_o + R\,q$. (handout p.1)
- Response, if the room starts at the outside temperature: $T(t) = T_o + R\,q\,(1 - e^{-t/\tau})$. (handout p.1)
- Time constant: $\tau = R\,C$. (handout p.1)
- "At $t = \tau$ the room has covered 63% of the change." (handout p.1)

## Worked example

- Data: $R = 0.01$ °C/W, $C = 360{,}000$ J/°C, $q = 1200$ W, $T_o = 10$ °C. (handout p.1)
- Results: $T_\infty = 22$ °C and $\tau = 3600$ s, that is, one hour. (handout p.1)
- The page gives only the results, with no steps. Both agree with its formulas: $10 + 0.01 \cdot 1200 = 22$ and $0.01 \cdot 360{,}000 = 3600$. (handout p.1)

## Gaps

- **Why it warms more and more slowly.** This is what the viewer is stuck on, and the page never says it in words. It says that the heat lost increases with the temperature difference, and it gives the response formula, but it doesn't connect the two. (handout p.1)
- **Where the response comes from.** The formula for $T(t)$ is given without a derivation or a reason for its exponential shape. The viewer hasn't seen differential equations applied to anything. (handout p.1)
- **What the balance means term by term.** The page doesn't say in words how the heater's power and the heat lost combine to give what builds up. (handout p.1)
- **What $C$ and $R$ mean.** They have a name and a unit, but no explanation of what a large or small value does to the room. (handout p.1)
- **How long it takes to settle.** The only point given is 63% at $t = \tau$. Nothing says when the room is practically at $T_\infty$. (handout p.1)
- **The example has no intermediate temperatures**, no rates of warming and no values of the heat lost, and it doesn't state its starting temperature. The page has no graph of $T(t)$ either. (handout p.1)

## Doubts

- **The sign of the loss in the energy balance.** The page prints $C \dfrac{dT}{dt} = q + \dfrac{T - T_o}{R}$, which *adds* the term it has just defined as heat lost, $q_l$. This contradicts the rest of the page (handout p.1):
  - With $T$ above $T_o$, the printed equation makes the temperature rise faster the warmer the room is, so it would never stop warming up.
  - Setting $\dfrac{dT}{dt} = 0$ in the printed equation gives $T = T_o - R\,q$, but the page says $T_\infty = T_o + R\,q$. In the example that is −2 °C against the printed 22 °C.
  - The printed response $T(t)$ doesn't satisfy the printed equation.
  - The definition of $q_l$, the steady state, the response and the example all agree with one another. Only the energy balance doesn't fit.
- **"Stops changing" against the response formula** (minor). The page says the temperature stops changing in steady state, but in its formula for $T(t)$ the term $e^{-t/\tau}$ never becomes exactly zero, so $T$ gets closer to $T_\infty$ without reaching it. The page doesn't comment on this. (handout p.1)
