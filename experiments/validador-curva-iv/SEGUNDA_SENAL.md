# Experimento 2: comparar el panel con la luz real

*[English version](SECOND_SIGNAL.en.md)*

> **English summary:** design for a second validation signal. It compares changes in panel current with an independent light reference. In simulation it stops fixed supplies, but it needs a reference within about 50 to 200 m, says nothing under steady light, and does not stop an attacker who copies the local light in real time. Nothing has been built or measured.

**Estado:** diseño. No hay nada construido ni medido. Los resultados son de una simulación con nubes inventadas.

## 1. Qué queremos averiguar

La curva sola no detecta una fuente con diodos (trampa A4 de [DISENO.md](DISENO.md)). Pero esa fuente no sabe cuándo pasa una nube.

> ¿Se puede detectar una fuente comparando la corriente del panel con la luz que mide otro sensor?

## 2. Cómo funciona

1. Cada 10 segundos se mide la corriente de cortocircuito (Isc) del panel y la de una **celda de referencia**.
2. Se juntan 30 minutos de datos: 180 pares.
3. Se quita la tendencia lenta de las dos señales. Así no importan el tamaño del panel, la suciedad ni el movimiento del sol.
4. Se calcula la **diferencia**: cuánto se apartan los cambios del panel de los de la referencia, dividido por lo que cambió la referencia.

Una diferencia de 0 significa que se mueven igual. Una fuente fija da 1.

**Decisión por ventana de 30 minutos**
- *No concluyente:* la luz de referencia varió menos de 5 %. Sin nubes no hay nada para comparar.
- *Compatible:* la diferencia está por debajo del umbral.
- *Sospechosa:* el resto.

## 3. Lo que dice la simulación

Son 600 ventanas de calibración y 600 de prueba, con nubes distintas, repetidas con dos semillas ([simulacion_segunda_senal.py](simulacion_segunda_senal.py)). La tabla muestra el porcentaje de ventanas **aceptadas** según la distancia a la referencia. Donde las dos corridas difieren, van los dos valores.

| Caso | 0 m | 50 m | 200 m | 1 km | 3 km |
|---|---|---|---|---|---|
| Panel honesto | 96 | 96–97 | 96–99 | 96–97 | 95–97 |
| B1. Fuente fija | 0 | 0 | 0 | **100** | **100** |
| B2. Fuente que sigue el reloj | 0 | 0 | 0 | **100** | **100** |
| B3. Repite los datos de otro día | 0 | 0 | 1–2 | **79–83** | **88–92** |
| B4. Usa un dato público de luz | 0 | 0 | 3–7 | **97** | **99** |
| B5. Copia la luz del lugar, 60 s tarde | 0 | 0 | **52–68** | **95–97** | **95–97** |
| B5. Copia la luz del lugar, 10 s tarde | **27–32** | **75–79** | **95–98** | **96–97** | **95–97** |
| **B5. Copia la luz del lugar, 1 s tarde** | **96** | **96–97** | **96–99** | **96–97** | **95–97** |
| Panel honesto con una sombra que no toca la referencia | 0 | 0–1 | 38–42 | 70–79 | 82–85 |

Conclusiones:

1. **Funciona de cerca.** Hasta 50 m detecta todas las fuentes que no miran la luz del lugar.
2. **A 1 km no sirve.** La nube que tapa un lugar no tapa el otro al mismo tiempo. Es coherente con mediciones reales: en una red de 99 sensores en Alemania, a más de 1 km las variaciones de menos de unos 3 minutos no tenían ninguna relación entre sí.
3. **A 200 m queda poco margen.** El umbral es de 0,79 a 0,91 y una fuente fija da 1.
4. **No detecta a quien copia la luz en tiempo real.** Alcanza con otra celda que controle la fuente. Ningún ajuste de umbral lo resuelve, porque las dos señales son correctas.
5. **Una sombra propia parece fraude.** El panel y la referencia tienen que estar libres de sombras de árboles o paredes.

En la simulación, entre el 76 y el 85 % de las ventanas tuvo luz variable. Ese número depende de cómo inventé las nubes: **no dice nada sobre el clima de Uruguay**.

## 4. Componentes extra

| Componente | Especificación | Precio aprox. (USD) |
|---|---|---|
| Segundo INA226 | R100, con la dirección cambiada a **0x41** | 2–9 |
| Panel solar chico | 5 o 6 V, 1 W, **Isc menor a 0,65 A** | 2–5 * |
| **Total** | | **4–14** |

\* Estimación mía, sin verificar.

Usar un segundo INA226 evita agregar otro tipo de sensor. Un sensor de luz común para Arduino no conviene: muchos se saturan a pleno sol y no ven los mismos colores que un panel.

## 5. Conexión

```text
Panel chico (+) ── IN+ [INA226 n.º 2, R100] IN− ── Panel chico (−) ── GND común

INA226 n.º 2:  SDA/SCL ── los mismos GPIO21/22      VCC ── 3,3 V      A0 ── VCC (dirección 0x41)
```

- La resistencia de 0,1 Ω deja al panel chico casi en cortocircuito: con 0,2 A caen solo 20 mV. En esa condición, la corriente es casi proporcional a la luz.
- El sensor distingue pasos de 25 µA, de sobra para una señal de unos 200 mA.
- En muchos módulos, la dirección se cambia uniendo con estaño el contacto marcado A0. Hay que comprobarlo en el que se compre.
- Los dos paneles van **lado a lado, con la misma inclinación y orientación**.

**Cambio en el firmware:** leer la referencia justo antes y justo después de cada barrido, y guardar el promedio. Si las dos lecturas difieren más de 5 %, se descarta esa muestra. Todavía no está escrito.

## 6. Protocolo

Se empieza cuando el experimento 1 dé curvas limpias.

1. **Calibración:** 3 días con nubes, con el panel y la referencia juntos. De acá sale el umbral: el 95 % de las ventanas honestas queda por debajo.
2. **Congelar el umbral** y anotarlo.
3. **Prueba honesta:** otros 3 días con nubes.
4. **B1 real:** la fuente con diodos reemplaza al panel, con la referencia al sol.
5. **B2 a B5 en la computadora:** se combina la referencia real con una señal calculada, de otro día o atrasada. No hace falta comprar nada.
6. **Sombra propia:** tapar solo el panel grande a propósito.

Hacen falta al menos 100 ventanas con luz variable por caso. Las ventanas de un mismo día se parecen, así que hay que informar también la cantidad de días.

**Probar la distancia** requiere un segundo equipo que mida solo la referencia. Queda para después, y solo si lo anterior funciona.

## 7. Criterio de éxito

| Pregunta | Se cumple si |
|---|---|
| ¿Acepta el panel real? | Marca como sospechosas **5 % o menos** de las ventanas con luz variable |
| ¿Detecta las fuentes que no miran la luz? | Detecta **95 % o más** en B1, B2, B3 y B4, cada una por separado |
| ¿Qué pasa con B5? | Se publica el resultado según el atraso, sea cual sea |

En la red, una sola ventana no debería decidir nada. Una regla posible es exigir 8 compatibles de cada 10 ventanas con luz variable, repartidas en 3 días o más. Si las ventanas fueran independientes, un nodo honesto la cumpliría el 99 % de las veces. Es una propuesta, no un resultado.

## 8. Qué significa para C-Project

**La referencia no puede estar en manos del dueño del nodo.** Si controla las dos, puede iluminar o simular ambas. Tiene que ser de un vecino independiente.

**Ese vecino tiene que estar muy cerca**, a unos 50 o 200 metros. Una red que recién empieza no va a tener nodos tan juntos. Por eso:

1. Esta señal **no puede ser un requisito** para participar. Puede sumar confianza donde haya vecinos.
2. Dos vecinos que se ponen de acuerdo la anulan.
3. Un atacante que copia la luz pasa las dos pruebas, la de la curva y esta.

**Conclusión de diseño:** con sensores baratos no se puede probar que la energía es solar. Se puede hacer que mentir sea más trabajoso. La protección principal tiene que ser económica: que falsear un nodo cueste más de lo que rinde. Eso requiere un tope de recompensa por nodo y calcularlo antes de definir los tokens.

## 9. Pasos

- [ ] Completar el experimento 1
- [ ] Comprar el segundo INA226 y el panel chico
- [ ] Agregar la referencia al firmware, a la captura y al análisis
- [ ] Calibrar, congelar el umbral y probar
- [ ] Publicar datos y resultado, también si sale mal

## Fuentes

- [Variabilidad de la luz entre 99 sensores, Atmospheric Chemistry and Physics (2017)](https://acp.copernicus.org/articles/17/3317/2017/acp-17-3317-2017.pdf): relación entre distancia y rapidez de los cambios.
- [Cambios de luz en menos de un minuto, Atmospheric Chemistry and Physics (2016)](https://acp.copernicus.org/articles/16/6365/2016/acp-16-6365-2016.pdf): mediciones desde decenas de metros hasta unos 10 km.
- [Sensor de irradiancia con un módulo solar chico, Energies (2017)](https://www.mdpi.com/1996-1073/10/7/998): antecedente de medir la luz con la corriente de cortocircuito.
- [Hoja de datos del INA226, Texas Instruments](https://www.ti.com/lit/gpn/INA226): resolución y direcciones.
