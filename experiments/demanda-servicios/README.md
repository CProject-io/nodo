# ¿Quién pagaría por los servicios de la red?

*[English version](README.en.md)*

> **English summary:** desk research on which service a C-Project node could sell first. Generic storage and computation cannot fund a solar node. Remote monitoring of livestock water is the best candidate: local companies already publish prices for it. It only covers its costs with about 3 or more measured points per farm at current market prices. No farmer has been interviewed yet, and nothing has been built or sold.

**Estado:** investigación de escritorio, diciembre de 2026. No hablamos con ningún productor. No hay equipos, clientes ni ventas. **Nada de esto es una promesa de ingresos.**

## 1. Resultado

1. **Guardar archivos o alquilar cómputo no paga un nodo nuevo**, que cuesta unos 89 USD por año ([cálculo anterior](../economia-nodo-falso/README.md)).
2. **El mejor candidato es avisar a distancia si falta agua para el ganado.** Resuelve un problema concreto y en Uruguay ya hay empresas que lo cobran.
3. **El margen es chico.** A 150 USD por punto y por año, un campo se paga recién con unos 3 puntos medidos, si el productor ya tiene internet.
4. **Es un mercado con competencia.** Antes de construir para vender hay que hablar con productores.

Un "punto" es un tanque, bebedero o tajamar con su sensor.

## 2. Servicios descartados como primer paso

| Servicio | Lo que se paga hoy por año | Por qué no |
|---|---|---|
| Guardar 1 TB | 16 USD a quien presta el disco (Storj); 83 USD paga el cliente en Backblaze | No cubre el nodo aunque el disco esté siempre lleno |
| Cómputo | Un servidor común cuesta desde 66 EUR | Es más confiable que una Raspberry Pi en una casa |
| Red de sensores abierta a cualquiera | Unos 2 USD de uso real por equipo (Helium IoT) | Muchos equipos y muy pocos clientes |
| Vender datos del clima | No encontré ventas ni precios publicados | Falta información |

El caso de Helium deja una enseñanza: instalar primero miles de equipos no trae clientes. El dato sale de 17.700 USD de uso en un trimestre y unos 43.000 equipos activos, según fuentes secundarias que no coinciden del todo. Sirve como orden de magnitud.

**Conectividad:** [guifi.net](https://core.ac.uk/download/288627162.pdf) muestra que una red comunitaria puede repartir costos entre quienes la usan. En Uruguay competiría con Antel y Starlink, y habría que ver los permisos. Queda como segunda etapa.

## 3. Por qué agua para el ganado

- **El nodo aporta algo propio:** funciona con sol y recibe por radio datos de lugares sin señal de celular. Un servidor lejano no puede hacer eso.
- **El que paga comprueba el servicio.** El productor ve si el aviso llegó y si el tanque estaba vacío. Un nodo falso no tiene a quién cobrarle, siempre que no se emitan recompensas aparte.
- **Hay un ahorro posible.** Con dos recorridas menos por semana, solo en nafta serían unos 109 USD por año si el viaje es de 5 km, y 435 USD si es de 20 km.
- **Hay muchos posibles interesados:** unos 50.000 establecimientos ganaderos. No sé cuántos tienen este problema ni cuántos pagarían.

## 4. Quién ya lo hace

| Empresa | Qué ofrece | Precio publicado |
|---|---|---|
| [Autolink](https://www.autolink.com.uy/precios/) (Uruguay) | Nivel de tanque y control de bombas; dice funcionar sin señal de celular | Equipo desde 399 USD, más 15 USD por mes o 150 por año, más IVA |
| [MetricAgro](https://metricagro.com/) (Salto) | Sensores de nivel con alertas, por red celular NB-IoT | Suscripción, sin precio publicado |
| [AguaSens](https://www.aguasens.com.ar/) (Argentina) | Sensores solares con radio LoRa y un receptor por campo | Abono, sin precio publicado |

AguaSens hace algo muy parecido a lo que haríamos. **La tecnología sola no nos diferencia.** Lo que podría diferenciarnos:
- equipo abierto, que el productor o un técnico de la zona puede reparar;
- datos en manos del productor, que siguen disponibles aunque la empresa cierre;
- un nodo compartido entre vecinos.

Falta averiguar si a los productores les importa alguna de las tres.

## 5. ¿Se paga?

Resultado por campo y por año, en dólares. Incluye nodo, sensores, visitas y horas de atención. No incluye ventas, impuestos, seguros ni el desarrollo del producto.

| Precio por punto | 1 punto | 3 puntos | 5 puntos | 10 puntos |
|---|---|---|---|---|
| 150 USD | -173 | **45** | **263** | **812** |
| 100 USD | -223 | -105 | 13 | **312** |
| 60 USD | -263 | -225 | -187 | -88 |

- El costo fijo de atender un campo es de unos 281 USD por año, y el nodo es menos de un tercio. **Lo más caro son el trabajo y los viajes.**
- Si hay que pagar internet aparte, son unos 192 USD más por año, y hacen falta unos 5 puntos a 150 USD.
- Con 3 campos vecinos de 3 puntos que comparten un nodo, quedan unos 354 USD por año a 150 USD por punto. A 100 USD se pierde plata.

Estos resultados salen de 20.000 combinaciones de precios. La tabla muestra el valor del medio. Con 3 puntos a 150 USD, un 23 % de las combinaciones da pérdida.

## 6. Qué significa para C-Project

1. **El primer dinero sería una cuota en pesos o dólares**, no un token. El token recién tendría sentido cuando haya varios operadores que necesiten liquidar cuentas entre sí.
2. **Un solo campo no necesita blockchain.** Podría servir cuando el nodo de una persona atienda sensores de otra. Hay que demostrar que ahí ayuda más que un registro común.
3. **Lo que se pagaría es el aviso entregado**, no la energía generada.
4. **El primer nodo cambia de tarea:** recibir por radio, guardar los datos y avisar. Para eso puede alcanzar un equipo más simple que una Raspberry Pi, que además consume menos.

## 7. Cómo comprobarlo

**Paso 1: hablar con 10 productores.** Sin mostrar el proyecto ni ofrecer nada.
1. ¿Cuándo fue la última vez que un tanque o bebedero se quedó sin agua? ¿Qué pasó?
2. ¿Cada cuánto van a mirar el agua y cuántos kilómetros hacen?
3. ¿Cuántos puntos de agua revisan? ¿En cuáles no hay señal de celular?
4. ¿Hay internet en algún lugar del campo?
5. ¿Probaron algún sistema de aviso? ¿Cuánto pagaron? ¿Por qué lo siguen usando o lo dejaron?
6. ¿Quién decide una compra así?

**Seguir** si al menos 5 de 10 tienen 3 puntos o más y ya gastan tiempo o dinero en el problema, y al menos 2 aceptan una prueba. **Parar o cambiar de servicio** si no se llega. Son límites que elegí yo para no engañarnos, no una regla estadística.

**Paso 2: un sensor y un nodo en un solo campo, durante 60 días.** Se mide cuántos avisos llegan, cuántos son falsos y cuántas visitas de arreglo hacen falta. El productor no debe dejar de revisar el agua durante la prueba: una falla puede costar animales.

**Paso 3: pedir un pago.** Que alguien diga que le interesa no alcanza.

## 8. Límites

- **Casi todos los costos son estimaciones mías:** sensores, vida útil, horas de atención y viajes. Están en [modelo.py](modelo.py) y se pueden cambiar.
- El ahorro en nafta supone 10 litros cada 100 km y dos viajes menos por semana. Muchos productores aprovechan el viaje para otras tareas, así que el ahorro real puede ser menor.
- Los datos de las empresas salen de sus propias páginas. No los comprobé.
- El precio de 150 USD de Autolink no incluye el equipo. En el modelo, nuestra cuota sí lo incluye.
- Falta consultar a URSEC por las frecuencias de radio y los permisos para dar servicio a terceros.
- Solo miré Uruguay y servicios que puede dar un nodo chico.

## Fuentes

- [Pagos de Storj a quienes prestan disco](https://storj.dev/node/payouts), desde septiembre de 2026.
- [Precios de Backblaze B2](https://www.backblaze.com/cloud-storage/pricing) y de [servidores de Hetzner](https://www.hetzner.com/cloud/).
- Helium IoT: [uso por trimestre, Coinpaprika](https://coinpaprika.com/education/helium-hnt) y [equipos activos, Million Miner](https://millionminer.com/news/helium-mining-2026-complete-operator-guide). Los leí en los resultados de búsqueda, no en la página completa.
- [Precios de internet de Antel, 2026](https://antel.com.uy/documents/37544/151022/precios-generales-datos-2026-v2.pdf): inalámbrico con límite de 100 GB, 665 pesos por mes.
- [Nafta súper en diciembre de 2026](https://datosuruguay.com/actualizaciones/combustible-2026-12-01): 87,01 pesos por litro. Dólar a 41,63 pesos.
- [Cantidad de establecimientos ganaderos, según DICOSE](https://www.montevideo.com.uy/18-capitales/El-stock-bovino-crecio-3-y-supero-los-11-8-millones-de-cabezas-segun-DICOSE-uc975589).
- Referencias de otros países sobre el costo de revisar el agua: [Universidad Estatal de Utah](https://extension.usu.edu/rangelands/research/remote-sensing-stock-tanks.php) y [Universidad Estatal de Dakota del Sur](https://extension.sdstate.edu/water-monitoring-systems-livestock).
