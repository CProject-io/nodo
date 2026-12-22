# Experimento 1 del validador: guía de uso

*[English version](README.en.md)*

> **English summary:** test software for a low-cost I-V curve tracer (ESP32 + INA226) that checks whether a power source behaves like a solar panel. Tested only against simulated hardware. A current source with a diode string still passes as a panel, so this is a first filter, not proof of solar generation.

El qué y el porqué están en [DISENO.md](DISENO.md). Acá está el cómo.

**Estado:** el software está probado con hardware simulado. Todavía no se probó con un ESP32, un sensor ni un panel reales.

| Archivo | Para qué sirve |
|---|---|
| `firmware/trazador/trazador.ino` | Programa del ESP32: hace los barridos |
| `capturar.py` | Guarda los barridos en la computadora |
| `analizar.py` | Calibra, decide y grafica |
| `simulacion.py` | Simulación previa, no hace falta para medir |
| `SEGUNDA_SENAL.md` | Diseño del experimento 2: comparar con la luz real |
| `simulacion_segunda_senal.py` | Simulación del experimento 2 |

## 1. Preparar la computadora

Instalar [Arduino IDE](https://www.arduino.cc/en/software) y, desde el gestor de placas, el paquete **esp32** de Espressif. Después, en esta carpeta:

```powershell
pip install numpy scipy pyserial matplotlib
```

## 2. Cargar el firmware

1. Abrir `firmware/trazador/trazador.ino`.
2. Elegir la placa **ESP32 Dev Module** y su puerto (por ejemplo COM3).
3. Subir el programa.
4. Abrir el monitor serie a **460800** baudios.

No hacen falta librerías adicionales. Compila sin avisos con la versión 2.0.17 del paquete esp32; no se probó con la serie 3.

## 3. Primera prueba, en este orden

Hacé cada paso antes de conectar el siguiente.

1. **Solo ESP32 e INA226.** Mandá `i`. Tiene que mostrar una lectura cercana a 0. Si dice `E,sensor`, revisá los cables.
2. **Relé.** Con el ESP32 en reposo, medí con el multímetro que COM esté unido a NC. Si está unido a NA, cambiá `RELE_ACTIVO` a `HIGH` en el firmware.
3. **Panel, al sol.** Antes de conectarlo, medí su voltaje: tiene que ser menor a 30 V. Conectalo, mandá `i` y compará con el multímetro.
4. **Capacitor.** Revisá la polaridad dos veces y mandá `b`. El barrido tiene que terminar en `completo`.
5. Cerrá el monitor serie: no puede usar el puerto al mismo tiempo que `capturar.py`.

## 4. Medir

```powershell
python capturar.py --puerto COM3 --caso panel --cantidad 100 --carpeta datos/calibracion --nota "despejado"
```

El tiempo por barrido es de unos 10 segundos: 100 curvas llevan cerca de 17 minutos. Para la prueba, usá `--carpeta datos/prueba` y el caso que corresponda: `panel`, `sombra`, `A1`, `A2`, `A3`, `A4` o `A5`.

## 5. Analizar

Calibrar una sola vez, con el Isc que dice la etiqueta del panel:

```powershell
python analizar.py calibrar "datos/calibracion/*.csv" --isc-nominal 0.60
```

Probar con los datos nuevos:

```powershell
python analizar.py probar "datos/prueba/*.csv"
```

Ver las curvas:

```powershell
python analizar.py graficar "datos/prueba/*.csv"
```

El programa se niega a cambiar los umbrales si ya existen. Es a propósito: ajustarlos después de ver la prueba invalida el resultado.

## 6. Mensajes del firmware

| Mensaje | Qué significa |
|---|---|
| `E,sensor` | El INA226 no responde |
| `E,voc_bajo` | Menos de 5 V: sin panel, sin luz o fusible quemado |
| `E,voc_alto` | Más de 30 V: **desconectar ya** |
| `sin_corriente` | El relé no cierra, el circuito está abierto o hay muy poca luz |
| `corriente_excedida` | Más de 0,82 A: ese panel no sirve con el sensor R100 |
| `tiempo` | No terminó en 3 s: muy poca luz |

`capturar.py` descarta los barridos que no terminan en `completo`.

## 7. Resultado con hardware simulado

El firmware se ejecutó contra un modelo del sensor, el relé (con rebotes) y el capacitor. Son 150 curvas de calibración y 100 nuevas por caso. Ese modelo no está incluido en esta carpeta.

| Caso | Compatible | No concluyente | Sospechosa |
|---|---|---|---|
| Panel | 95 % | 0 % | 5 % |
| Sombra | 0 % | 100 % | 0 % |
| A1, A2 y A3 | 0 % | 0 % | 100 % |
| A4, diodos y fuente con capacitor de salida | 58 % | 0 % | 42 % |
| A4, diodos y fuente sin ese capacitor | **100 %** | 0 % | 0 % |

El panel queda justo en el límite del criterio, que es 5 % de falsas sospechas. En una corrida anterior dio 3 %.

**A4 es la trampa sin resolver.** Cuando se detecta, es por el capacitor de salida de la fuente, y el atacante puede quitarlo. Por eso hace falta la [segunda señal](SEGUNDA_SENAL.md), que tampoco alcanza si el atacante copia la luz del lugar.

## 8. Limitaciones conocidas

- Muchos paneles de 10 W no traen diodos de bypass. Con sombra, su curva puede inclinarse en vez de mostrar un escalón, y terminar como "sospechosa". Hay que medirlo.
- El sensor de temperatura de la etapa 2 todavía no está en el firmware.
- El firmware no firma los datos. Cualquiera puede modificar un CSV.
