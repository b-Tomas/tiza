# Notas: handout.md (Apunte 1: Temperatura de una habitación)

Material leído: `material/handout.md`, completo (una página).

## Notación

- $C$: capacidad térmica de la habitación, en J/°C. (handout p.1)
- $R$: resistencia térmica a través de la cual la habitación pierde calor hacia el exterior, en °C/W. (handout p.1)
- $q$: potencia que entrega el calefactor, en W. (handout p.1)
- $T$: temperatura interior. (handout p.1)
- $T_e$: temperatura exterior, constante. (handout p.1)
- $q_p$: calor que se pierde por las paredes. (handout p.1)
- $T_\infty$: temperatura en régimen permanente. (handout p.1)
- $\tau$: constante de tiempo. (handout p.1)
- Signos: $q$ es calor que entra a la habitación; $q_p$ es calor que sale, definido con $T - T_e$. (handout p.1)

## Definiciones y fórmulas

- Calor que se pierde por las paredes: $q_p = \dfrac{T - T_e}{R}$. "Aumenta con la diferencia de temperatura." (handout p.1)
- Balance de energía: "Lo que se acumula en la habitación es lo que cambia su temperatura". Copiado tal como está impreso (**ver Duda 1 antes de usarlo**): (handout p.1)

  $$C \frac{dT}{dt} = q + \frac{T - T_e}{R}$$

- Régimen permanente: "Con $q$ constante, la temperatura deja de cambiar cuando el calor que entra iguala al que se pierde. Entonces $T_\infty = T_e + R\,q$." (handout p.1)
- Respuesta, si la habitación arranca a la temperatura exterior: $T(t) = T_e + R\,q\,(1 - e^{-t/\tau})$, con $\tau = R\,C$. (handout p.1)
- "En $t = \tau$ la habitación recorrió el 63 % del cambio." (handout p.1)

## Figuras

El material no tiene figuras ni diagramas. (handout p.1)

## Ejemplo resuelto

- Datos: $R = 0{,}01$ °C/W, $C = 360\,000$ J/°C, $q = 1200$ W, $T_e = 10$ °C. (handout p.1)
- Resultados: $T_\infty = 22$ °C y $\tau = 3600$ s, "es decir, una hora". (handout p.1)
- El material da solo los resultados, sin pasos. Coinciden con sus fórmulas: $10 + 0{,}01 \cdot 1200 = 22$ y $0{,}01 \cdot 360\,000 = 3600$. (handout p.1)

## Gaps

1. **Por qué se calienta cada vez más despacio.** Es la pregunta del pedido y lo que al alumno le cuesta. El material da las piezas ($q$ constante, $q_p$ que aumenta con $T - T_e$, el balance), pero nunca las une en una explicación. (handout p.1)
2. **De dónde sale la respuesta exponencial.** $T(t)$ aparece sin deducción ni justificación, y el alumno no vio ecuaciones diferenciales aplicadas. (handout p.1)
3. **De dónde sale el 63 %.** Se afirma sin mostrar la cuenta. (handout p.1)
4. **Cuánto tarda en llegar a $T_\infty$.** Solo hay un dato temporal, el de $t = \tau$. No dice si la temperatura llega a $T_\infty$ o solo se acerca, ni da valores para otros tiempos. (handout p.1)
5. **Qué significan $C$ y $R$ en palabras.** Solo están el nombre y las unidades. (handout p.1)
6. **Temperatura inicial del ejemplo.** No está entre los datos. La fórmula de $T(t)$ supone que arranca a $T_e$, pero el ejemplo no lo aclara. (handout p.1)

## Doubts

1. **El signo del balance de energía parece equivocado.** Está impreso $C \frac{dT}{dt} = q + \frac{T - T_e}{R}$, con **más** delante del término de pérdidas. Contradice al resto de la misma página: (handout p.1)
   - $\frac{T - T_e}{R}$ es $q_p$, definido como calor que se *pierde*, pero acá suma igual que el calor del calefactor.
   - El régimen permanente dice que el calor que entra iguala al que se pierde y da $T_\infty = T_e + R\,q$. Con el balance impreso, $\frac{dT}{dt} = 0$ daría $T = T_e - R\,q$; en el ejemplo, $-2$ °C en vez de 22 °C.
   - La respuesta $T(t)$ se frena y tiende a $T_e + R\,q$. Con el balance impreso, cuanto más sube $T$, más rápido subiría.

   Afecta al centro del tema: con ese signo la habitación no dejaría de calentarse. No está corregido acá; hay que resolverlo antes de mostrar la ecuación.
