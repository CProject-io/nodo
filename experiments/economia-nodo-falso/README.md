# ¿Cuánto gana un nodo falso?

*[English version](README.en.md)*

> **English summary:** simple cost model comparing honest and fake nodes. A fake node is always cheaper than a new honest one, so paying per reported kWh cannot fund honest nodes and deter fakes at the same time. With tamper-resistant meters, the safe cap is about USD 14–15 per node per year. With software-only identity, it is zero. These are estimates, not a promise of payment.

**Estado:** cálculo con precios y estimaciones de diciembre de 2026. No hay red, token ni recompensas. **Nada de esto es una promesa de pago.**

## 1. Resultado

1. **Un nodo falso siempre cuesta menos que uno honesto nuevo.** El falso no compra panel, batería ni computadora. Pasó en el 100 % de 20.000 combinaciones de precios.
2. **Por eso, pagar por kWh declarado no puede cumplir dos cosas a la vez:** cubrir un nodo honesto nuevo y que falsear no convenga.
3. **El tope prudente es de unos 14 a 15 USD por nodo y por año**, y solo vale si existe un medidor difícil de copiar.
4. **Si el nodo se identifica solo con una clave en un programa, el tope es cero.** Una computadora puede firmar datos inventados por miles de nodos, sin panel, sin fuente y sin cables.

## 2. Cuánto cuesta cada nodo

Dólares por año, repartiendo la compra en la vida útil de los equipos. Es el valor del medio y, entre paréntesis, el rango del 90 % central.

| Nodo | Costo anual |
|---|---|
| Honesto nuevo, con panel de 100 W y batería | 89 (72–115) |
| Honesto que ya tiene energía solar y compra la computadora | 25 (19–33) |
| Honesto que ya tiene energía solar y computadora | 9 (6–13) |
| **Falso con equipo:** medidor real y fuente que copia la luz | **20 (15–27)** |
| **Falso por programa:** no tiene nada físico | **casi 0** |

Con el tope de 15 USD:
- Se cubre el 16 % del costo de un nodo honesto nuevo.
- Se cubre todo el costo de quien ya tiene energía solar y computadora.

## 3. La energía de un nodo vale poco

| Energía | Valor por año, al precio de UTE |
|---|---|
| Lo que consume el nodo (unos 5 W) | 12 USD |
| Todo lo que genera un panel de 100 W | 35 USD |

Aunque se pagara el valor completo de esa energía, no alcanzaría para un nodo nuevo, que cuesta 89. **La generación sola no puede sostener la economía de la red.** El dinero tiene que venir de alguien que pague por un servicio.

**El reparto no cambia esto.** Se propusieron dos versiones:

| Parte para el nodo | Recibe por año | Cubre del nodo nuevo |
|---|---|---|
| 60 % | 21 USD | 23 % |
| 30 % | 10 USD | 12 % |

El 60 % supera el tope prudente y el 30 % no. Ninguno paga un nodo nuevo.

## 4. Qué pasa si se paga más

**Con una bolsa fija.** Supongamos 5.000 USD por año, repartidos por igual. Alcanza para 56 nodos honestos nuevos. Pero a los falsos les conviene entrar hasta que cada nodo cobre 20 USD. En ese punto hay unos 250 nodos, y el honesto nuevo pierde 69 USD por año. Los honestos se van y quedan los falsos.

**Con depósito e inspecciones.** Cada nodo deja un depósito y lo pierde si una visita física comprueba que es falso. Para pagar el costo completo de un nodo nuevo, el depósito tendría que ser de:

| Nodos inspeccionados por año | Contra falsos con equipo | Contra falsos por programa |
|---|---|---|
| 5 % | 1.048 USD | 1.739 USD |
| 10 % | 486 USD | 845 USD |
| 25 % | 145 USD | 307 USD |
| 50 % | 24 USD | 125 USD |

Son valores del medio, con un atacante que planea quedarse tres años. Con precios menos favorables hace falta más. Tres advertencias:
- Un depósito alto contradice la idea de PoG de no exigir capital.
- Las inspecciones cuestan dinero, y el modelo no incluye ese costo.
- Nunca se debería quitar un depósito solo por lo que dice un sensor: el experimento de la curva marcó como sospechoso al 5 % de los paneles honestos.

## 5. El riesgo mayor: controlar la red

Si la generación decide quién valida bloques, el atacante no busca la recompensa: busca votos. En una red con 100 nodos honestos, le alcanza con 50 falsos para llegar a un tercio. Muchos sistemas de consenso dejan de ser seguros en ese punto.

- Con equipo, le cuesta unos 4.000 USD (3.000 a 5.200).
- Por programa, casi nada.

**La generación no debería dar votos ni derecho a validar bloques.**

## 6. El error en la primera fórmula del token

La primera versión del [documento de tokenomics](https://github.com/CProject-io/LandingDocs/blob/main/%F0%9F%93%81%20docs/tokenomic.md) proponía `C_avg / E_total` como piso de valor: el costo de un kWh dividido por toda la energía de la red.

| Nodos | Valor de un token | Valor de todo lo emitido en el año |
|---|---|---|
| 1 | 0,0018 USD | 0,25 USD |
| 100 | 0,000018 USD | 0,25 USD |
| 10.000 | 0,00000018 USD | 0,25 USD |

El ejemplo emite un token por kWh. Cuanto más crece la red, menos vale cada token, y el total emitido siempre vale lo mismo que un solo kWh.

La corrección es usar **costo total ÷ energía total**, que da el costo real de un kWh. Aun así, eso es una referencia y no un piso: un token vale ese precio solo si alguien está dispuesto a pagarlo.

## 7. Propuesta

La idea central se mantiene: nodos físicos que sostienen una economía propia. Cambia **por qué se paga**.

1. **Pagar por servicios que la red pueda comprobar:** transportar datos, guardar archivos, dar conexión. Un nodo que miente sobre su energía pero presta el servicio es un problema ambiental, no uno económico. Estos servicios también se pueden falsear, así que cada uno necesita su propia prueba.
2. **Usar la generación como un extra chico y con tope.** Empezar en 0 y no pasar de 14 a 15 USD por año, solo cuando haya un medidor difícil de copiar.
3. **No dar votos por generación.** Usar un consenso ya probado.
4. **En el piloto, conocer a los participantes.** Pocos nodos, instalados o visitados por alguien del proyecto, sin recompensas con valor económico.
5. **Definir el reparto al final**, cuando se sepa quién paga y por qué servicio.

## 8. Límites de este cálculo

- **Muchos costos son estimaciones mías**: batería, regulador, medidor sellado, fuente falsa, vida útil y mantenimiento. Están marcados con "e" en [modelo.py](modelo.py), y se pueden cambiar.
- El medidor sellado no existe todavía. Supuse que no se puede copiar ni abrir, y eso habría que demostrarlo.
- Los precios y la tarifa son de Uruguay. En un país con electricidad más barata, falsear cuesta menos.
- Un nodo honesto puede participar sin ganar dinero. El modelo solo mira el dinero.
- No calculé cuánto pagaría alguien por los servicios de la red. Es la pregunta que falta responder.

## Fuentes

- [Tarifas de UTE desde enero de 2026, decreto 339/025](https://www.impo.com.uy/bases/decretos/339-2025): 8,452 pesos por kWh entre 101 y 600 kWh. Le sumé 22 % de IVA y usé 41,63 pesos por dólar.
- [Consumo de la Raspberry Pi 4](https://pidramble.com/node/27): 2,7 W en reposo y 6,4 W a pleno.
- Precio de la Raspberry Pi 4 de 4 GB: [Liliputing](https://liliputing.com/?p=198888) y [Tom's Hardware](https://www.tomshardware.com/raspberry-pi/component-shortages-drive-raspberry-pi-prices-up-by-up-to-23-percent-escalating-lpddr4-lpddr5-costs-trigger-the-third-price-hike-of-the-year). No coinciden, así que usé un rango de 75 a 115 USD.
- [Paneles de 100 W en Mercado Libre Uruguay](https://listado.mercadolibre.com.uy/panel-solar-12v).
- [NASA POWER](https://power.larc.nasa.gov/): 4,84 kWh/m² por día de sol en Montevideo. Con 20 % de pérdidas da unos 1.400 kWh por kW al año.
- [Marco sobre redes físicas con incentivos en tokens, arXiv](https://arxiv.org/abs/2405.16495): cuanto mayor es la recompensa, mayor es el incentivo para enviar datos falsos.
