# Experimento 1: ¿se puede distinguir un panel solar de una fuente?

*[English version](README.en.md)*

**Estado:** diseño y software de prueba. No hay hardware construido ni mediciones reales. Los únicos resultados son de simulaciones.

## 1. Qué queremos averiguar

El dueño de un nodo controla el medidor y lo que conecta a él. Podría enchufar una fuente a la red eléctrica y declarar esa energía como solar.

La pregunta del experimento es:

> ¿Un medidor barato puede reconocer un panel real por la forma en que responde cuando le cambiamos la carga?

Un panel tiene una curva de corriente y voltaje (curva I-V) con un codo suave. Una fuente común no. El medidor recorre casi toda la curva en alrededor de un cuarto de segundo con sol pleno y mira su forma.

**Fuera de alcance:** blockchain, tokens, firma de datos, medidor sellado y energía eólica.

## 2. Lo que ya nos dice la simulación

Antes de comprar nada simulé 200 curvas por caso, con ruido parecido al del sensor ([simulacion.py](simulacion.py)). Los umbrales se fijaron con 200 curvas de panel distintas de las de prueba.

| Caso | Curvas aceptadas como panel | Resultado |
|---|---|---|
| Panel sin sombra | 96 % | Correcto |
| A1. Fuente con límite de corriente | 0 % | Detectada |
| A2. Fuente con resistencia en serie | 0 % | Detectada |
| A3. Fuente limitada, con resistencia ajustada para imitar el codo | 0 % | Detectada |
| **A4. Fuente de corriente con una cadena de diodos** | **98 %** | **No detectada** |
| **Panel real con sombra parcial** | **0 %** | **Rechazado por error** |

Conclusiones para el diseño:

1. **La curva sirve como primer filtro, no como prueba.** Una cadena de diodos es casi el circuito equivalente de un panel, y cuesta pocos dólares.
2. **La sombra no puede contar como fraude.** Una curva con escalones se marca "no concluyente" y se repite más tarde.
3. **Hace falta una segunda señal** que no dependa de la forma de la curva (sección 7).

La simulación usa modelos ideales. El experimento real tiene que confirmarla o desmentirla.

## 3. Trampas que vamos a probar

| | Trampa | Qué esperamos |
|---|---|---|
| A1 | Fuente de laboratorio con límite de corriente | Detectarla |
| A2 | Fuente con resistencia en serie | Detectarla |
| A3 | Fuente limitada, con resistencia ajustada | Detectarla |
| A4 | Fuente limitada con diodos en paralelo a la salida | No detectarla con la curva sola |
| A5 | Panel real iluminado con una lámpara (opcional) | No detectarla con la curva: el panel es auténtico |

A5 desperdicia casi toda la energía, así que probablemente no sea rentable. De noche la descarta el reloj.

## 4. Componentes

| Componente | Especificación | Precio aprox. (USD) |
|---|---|---|
| Panel solar | 10 W, 12 V nominal, Voc ≤ 23 V, **Isc ≤ 0,65 A** | 28–46 |
| ESP32 DevKit | Cualquiera con I²C | 5–20 |
| Módulo INA226 | Con resistencia **R100** (0,1 Ω) | 2–9 |
| Módulo relé de 1 canal | Bobina de 5 V, **entrada compatible con 3,3 V**, contactos NA y NC | 2–5 * |
| Capacitor electrolítico | 4700 µF, 35 V o más | 2–4 * |
| Resistencias de 5 W | 2,2 Ω y 100 Ω | 1–3 * |
| Fusible y portafusible | 1 A | 1–2 * |
| Sensor de temperatura DS18B20 | Pegado atrás del panel, con resistencia de 4,7 kΩ | 2–4 * |
| Diodos 1N4007 | 35 unidades, para la trampa A4 | 2–4 * |
| **Total sin herramientas** | | **45–97** |

\* Estimación mía, sin verificar. El panel tiene precios de Uruguay e internacionales; el ESP32 y el INA226, solo internacionales, sin envío ni impuestos.

**Herramientas:** multímetro y una fuente con límite de corriente para las trampas. No hace falta una de laboratorio: ver la etapa 2.

### Compras por etapas, empezando de cero

**Etapa 1: ver la primera curva real (unos 56–119 USD)**

- [ ] Panel, ESP32, INA226, relé, capacitor, resistencias de 5 W y fusible: 41–89
- [ ] Multímetro básico: 10–20 *
- [ ] Protoboard y cables: 5–10 *

El ESP32 se alimenta por USB. Pedí los módulos con los pines ya soldados; si no, hace falta un soldador.

**Etapa 2: probar las trampas (unos 8–21 USD)**

- [ ] Módulo reductor XL4015 **con ajuste de voltaje y de corriente (CC/CV)**: 2–8 *
- [ ] Diodos 1N4007: 2–4 *
- [ ] Resistencias de 10 W para A2 y A3, de 8,2 Ω y 56 Ω: 2–5 *
- [ ] Sensor DS18B20: 2–4 *
- [ ] Cargador de notebook viejo, de 19–20 V: conviene conseguirlo prestado o usado

El cargador con el XL4015 reemplaza a la fuente de laboratorio. Los vendedores piden entre 1 y 2 V más en la entrada que en la salida, así que con 19,5 V se llega a unos 17 V. Alcanza, porque lo que se compara es la forma de la curva y no el voltaje exacto.

La etapa 2 se compra solo si la etapa 1 da curvas limpias.

**Límites que no hay que pasar:**
- El INA226 mide hasta **36 V**. No sirve para dos paneles de 12 V en serie.
- Con R100 mide hasta **0,82 A** (81,92 mV ÷ 0,1 Ω). Por eso el panel debe ser de 10 W y no de 20 W.

## 5. Conexión

```text
Panel (+) ── fusible 1 A ──┬── IN+ [INA226, R100] IN− ── 2,2 Ω ── NA ┐
                           │                                         │
                         VBUS                                  COM (relé) ──┬── (+) 4700 µF
                                                                     │      │
                              GND ── 100 Ω ──────────────────── NC ┘      (−)
                                                                            │
Panel (−) ─────────────── GND común (INA226, ESP32, relé) ──────────────────┘

INA226 SDA/SCL ── ESP32 GPIO21/22      INA226 VCC ── 3,3 V
Relé IN ── ESP32 GPIO26                DS18B20 ── ESP32 GPIO4
```

**Cómo funciona**
1. **Reposo (NC):** el capacitor se descarga por los 100 Ω. El panel queda abierto y se mide Voc.
2. **Barrido (NA):** el panel carga el capacitor. El voltaje sube desde cerca de 1,5 V (por la resistencia en serie) hasta Voc y recorre casi toda la curva.
3. Se guardan voltaje y corriente todo el tiempo.

**Números**
- Duración con sol pleno: unos **0,25 s**. Con 20 % de sol, unos 1,3 s. Es un cálculo con el modelo de un diodo, hasta que la corriente cae al 2 %. La cuenta simple (4700 µF × 21 V ÷ 0,6 A ≈ 0,16 s) da menos porque supone corriente constante, y la corriente baja cerca de Voc.
- El INA226 convierte cada canal en unos 0,14 ms. Con la lectura por I²C, esperamos entre 0,3 y 0,6 ms por punto: **unos 400 puntos o más** con sol pleno.
- La descarga tiene una constante de 0,47 s. Con 3 s alcanza; el pico en la resistencia es de unos 4,4 W y dura muy poco.
- La resistencia de 2,2 Ω limita el golpe de corriente de la fuente en las trampas. No altera la curva, porque el voltaje se mide antes de ella.

**Trampa A4:** la fuente reemplaza al panel. Poné los diodos en serie desde la salida positiva a la negativa, conduciendo en directa. Fijá primero el límite de corriente (0,2 a 0,6 A). Con el cargador y el XL4015, empezá con unos 20 diodos: el voltaje de la cadena tiene que quedar al menos 1 V por debajo del máximo de la fuente, para que mande el límite de corriente. Con una fuente de laboratorio, usá unos 28 diodos y un máximo de 28 V.

**Seguridad**
- Respetá la polaridad del capacitor: al revés puede reventar.
- Verificá siempre con el multímetro que haya menos de 30 V antes de conectar el INA226.
- Los diodos y las resistencias se calientan. No los dejes funcionando solos.
- Durante las pruebas, alimentá el ESP32 con una batería USB o una notebook desenchufada, para no unir masas con el cargador.
- Todo es baja tensión. No abras la fuente ni el cargador.

## 6. Qué se mide y cómo se decide

**Se guarda por barrido (CSV):** fecha y hora, caso (panel, A1…A5), temperatura, Voc, y la lista de voltaje, corriente y tiempo. También una nota sobre el cielo y las sombras.

**Se calculan dos valores:**
- **Factor de forma:** potencia máxima ÷ (Voc × Isc). Dice qué tan cuadrada es la curva.
- **Error de ajuste:** cuánto se aparta la curva del modelo de un diodo, en porcentaje de Isc.

**Decisión por curva**
- *Compatible con panel:* los dos valores están dentro de los umbrales.
- *No concluyente:* la curva tiene escalones de sombra, o Isc es menor al 20 % del nominal.
- *Sospechosa:* el resto.

Un atacante podría fingir sombra para quedar siempre en "no concluyente". Por eso esas curvas no suman recompensa, aunque tampoco penalizan.

**Protocolo**
1. **Calibración:** 3 días con el panel real, a distintas horas y con distinto cielo. De acá salen los umbrales.
2. **Congelar los umbrales** y anotarlos antes de seguir.
3. **Prueba:** otros 3 días con el panel, más las trampas. Al menos 100 curvas por caso, con 10 ajustes distintos de la fuente en cada trampa.
4. Incluir sombra parcial a propósito, marcada como tal.

No se cambian los umbrales después de ver los datos de prueba. Si hay que cambiarlos, se repite la prueba con datos nuevos.

## 7. Segunda señal: comparar con la luz real

Para A4, la curva no alcanza. La segunda prueba compara la corriente del panel con un **sensor de luz independiente**: una celda solar chica en cortocircuito sobre una resistencia, cerca del panel.

Cuando pasa una nube, las dos señales tienen que bajar juntas. Una fuente fija no lo hace.

En una red real, esa referencia sería **un nodo vecino que el atacante no controla**, a unos 50 o 200 metros como máximo. Si controla los dos, o si copia la luz real en su fuente, la trampa vuelve a pasar. Esto aumenta el costo de mentir, pero no lo vuelve imposible.

Se hace después de completar la sección 6, para saber cuánto aporta cada prueba por separado. El diseño completo, con su simulación, está en [SEGUNDA_SENAL.md](SEGUNDA_SENAL.md).

## 8. Criterio de éxito

| Pregunta | Se cumple si |
|---|---|
| ¿Acepta paneles reales? | Marca como sospechosas **5 % o menos** de las curvas sin sombra |
| ¿Trata bien la sombra? | Marca como sospechosas **5 % o menos** de las curvas con sombra |
| ¿Detecta las trampas simples? | Detecta **95 % o más** en A1, A2 y A3, cada una por separado |
| ¿Qué pasa con A4? | Se publica el resultado, sea cual sea |

Con 100 curvas, un 95 % medido equivale a un valor real de entre 89 % y 98 %, aproximadamente. Las curvas de un mismo día se parecen entre sí, así que la incertidumbre real es mayor.

**Qué hacemos con el resultado**
- **Falla con A1–A3:** se descarta la prueba de curva y se buscan otras señales.
- **Pasa A1–A3 y no detecta A4 (lo esperado):** la curva queda como primer filtro y se sigue con la sección 7.
- **También detecta A4:** hay que entender por qué antes de celebrarlo. Puede ser un defecto de nuestra imitación.

## 9. Qué significa para C-Project

Aunque todo salga bien, el medidor **no va a demostrar** que la energía es renovable. Va a descartar las trampas fáciles. Por eso el protocolo debería cumplir dos reglas:

1. **Que mentir rinda poco:** tope de recompensa por nodo, según el panel declarado y lo que el nodo consume.
2. **Que mentir no ponga en riesgo la cadena:** la energía influye en las recompensas, pero la seguridad de los bloques usa un consenso ya probado.

## 10. Pasos

- [ ] Comprar la etapa 1
- [ ] Armar el circuito y comparar voltaje y corriente con el multímetro
- [x] Escribir el firmware de barrido y guardado (probado solo con hardware simulado)
- [ ] Obtener la primera curva limpia y comprar la etapa 2
- [ ] Calibración: 3 días
- [ ] Congelar umbrales
- [ ] Prueba con panel, sombra y trampas A1–A4
- [ ] Publicar datos, código y resultado, también si sale mal
- [ ] Decidir si seguimos con la segunda señal

## Fuentes

- [Hoja de datos del INA226, Texas Instruments](https://www.ti.com/lit/gpn/INA226): límites de voltaje, corriente y tiempos.
- [Medición de curvas I-V con carga capacitiva, Cox y Warner](https://www.osti.gov/biblio/5494902) y [trazador de bajo costo con microcontrolador, De Riso et al.](https://eprints.whiterose.ac.uk/214597/1/micromachines-15-00896.pdf): método del capacitor.
- [Simulador de panel con fuente de corriente y diodos, Cornell](https://people.ece.cornell.edu/land/courses/eceprojectsland/STUDENTPROJ/2018to2019/odk8_kk969/project_159_report.pdf): antecedente de la trampa A4.
- Precios de panel en Uruguay: [Terko, Montevideo](https://www.terko.com.uy/energia-solar/panel-solar-fotovoltaico-terko-10-watt-12-volt-eficiencia-detail.html) y [Mercado Libre](https://listado.mercadolibre.com.uy/panel-solar-10w).
- Módulo XL4015: [especificaciones de un vendedor](https://phippselectronics.com/support/xl4015-5a-adjustable-cc-cv-step-down-dc-power-supply-module).
- Precios internacionales de panel: [ACOPOWER](https://www.acopower.com/products/hy-12m-10w), [Newpowa](https://ussolarsupplier.com/products/newpowa-10w-monocrystalline-30-cell-solar-panel-npa10s-12i) y [SLD Tech](https://thesolarstore.com/products/sld-tech-solarland-10w-12v-monocrystalline-solar-panel-st-10p-12). El Newpowa sirve como referencia de precio, pero comprobá su Isc: su corriente de trabajo ya es de 0,69 A y supera nuestro límite.
- Precios de [INA226](https://componentindex.net/components/ina226/) y [ESP32](https://www.walmart.com/c/kp/esp-board).
