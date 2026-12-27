Language: es

# Escena 01 — Adónde va el calor
Un calefactor entrega siempre el mismo calor por segundo. Al principio la temperatura sube rápido, pero después cada vez más despacio hasta casi detenerse.
- «mismo calor por segundo» → `calefactor`: dibujo de la habitación con el calefactor fijo en 1200 W y el exterior rotulado 10 °C (constante)
- «Al principio» → `curva`: gráfico de temperatura en el tiempo que arranca en 10 °C, sube rápido mientras la voz dice «sube rápido» y se aplana cerca de 22 °C con «cada vez más despacio»
El calor se escapa por las paredes hacia lo más frío. Igual que un café se enfría más rápido en invierno que en verano, cuanto mayor es la diferencia, más calor se pierde.
- «escapa por las paredes» → `escape`: en el dibujo de la habitación, flechas salen a través de las paredes hacia el exterior más frío
- «invierno que en verano» → `cafe`: pequeño diagrama con dos tazas calientes, con flechas de calor grandes hacia aire frío y chicas hacia aire templado
- «mayor es la diferencia» → `diferencia`: en las dos tazas se marca la diferencia de temperatura con el aire, grande en invierno y chica en verano
Al arrancar, adentro y afuera están a la misma temperatura, así que no se pierde nada. Todo lo que entra calienta la habitación y por eso la temperatura sube rápido.
- «adentro y afuera están a la misma temperatura» → `arranque`: se vuelve a la habitación en 0 h con adentro y afuera en 10 °C, diferencia de 0 °C y sin flechas saliendo por las paredes
- «Todo lo que entra calienta la habitación» → `todo_calienta`: en 0 h toda la barra fija de 1200 W queda para calentar (0 W perdidos) y se resalta el inicio de la curva en 10 °C con su tangente empinada
Cuando la habitación se calienta, crece la diferencia y se pierde más calor por segundo. Como entra siempre lo mismo, queda menos para calentar y la temperatura sube más despacio.
- «crece la diferencia» → `paredes`: la habitación sube de temperatura (pasando por 14,7 °C a 0,5 h), una flecha marca la diferencia creciente con los 10 °C de afuera y crecen las flechas de calor que salen por las paredes (472 W)
- «queda menos para calentar» → `reparto`: llegando a 1 h (17,6 °C), las flechas saliendo alcanzan 759 W, la barra fija de 1200 W se reparte entre 759 W perdidos y 441 W para calentar, y la tangente de la curva se acuesta
Fuentes: handout p.1; calculado

# Escena 02 — Dónde se detiene
Mientras entra más calor del que sale, la habitación sigue calentándose y la diferencia crece hasta que la pérdida casi iguala a lo que entra. Ahí la temperatura prácticamente deja de cambiar. El calefactor sigue prendido y solo repone lo que se va.
- «sigue calentándose» → `acerca`: habitación, flechas, barra fija de 1200 W y curva avanzan juntas desde 1 h mientras la pérdida crece hacia el total y la curva sigue subiendo cada vez más despacio
- «prácticamente deja de cambiar» → `casi_plana`: todo llega junto a las 5 h, con la habitación en 21,9 °C, flechas saliendo de 1192 W, la barra en 1192 W perdidos y 8 W para calentar, y la curva casi plana cerca de 22 °C
- «repone lo que se va» → `equilibrio`: todavía en 5 h, se resaltan el calefactor fijo en 1200 W y las flechas saliendo casi iguales (1192 W) con la habitación en 21,9 °C
Esto se resume en una ecuación. En cualquier momento de la subida, lo que entra menos lo que se pierde es lo que queda para calentar, y de eso depende qué tan rápido sube la temperatura. Cuando no queda nada, deja de subir.
- «lo que entra» → `entra`: todo el conjunto (habitación en 17,6 °C, exterior en 10 °C, flechas de 759 W, barra con 759 W perdidos y 441 W para calentar, punto y tangente en la curva a 1 h) vuelve junto a 1 h, y aparece q (rotulado potencia del calefactor) del lado derecho sin signo igual
- «menos lo que se pierde» → `pierde`: todo sigue en 1 h y se agrega − (T − T_e)/R a la derecha de q formando q − (T − T_e)/R todavía sin signo igual, con T − T_e marcado como diferencia de 7,6 °C y R rotulado resistencia térmica junto a las paredes
- «lo que queda para calentar» → `queda`: todo sigue en 1 h y se resaltan los 441 W para calentar de la barra
- «qué tan rápido sube la temperatura» → `ecuacion`: todavía en 1 h, aparece C dT/dt = a la izquierda completando C dT/dt = q − (T − T_e)/R, con C dT/dt conectado a los 441 W para calentar, C rotulado capacidad térmica junto a la habitación y dT/dt rotulado qué tan rápido sube T junto a la tangente a 1 h
- «no queda nada» → `limite`: todo el conjunto (habitación, flechas, barra y curva) avanza junto hacia el equilibrio en 22 °C, con la curva extendida más allá de 8 h, donde (T − T_e)/R iguala a q (1200 W), la resta se hace cero y la tangente con dT/dt queda horizontal
- pausa 3 → `final`: queda quieto el estado final, con 1200 W debajo de q y 1200 W debajo de (T − T_e)/R
Fuentes: handout p.1 (con el signo de la pérdida corregido); calculado

