# Can a cheap meter tell a solar panel from a power supply?

*Condensed English version of the [design](DISENO.md) and the [guide](README.md), both in Spanish.*

**Status:** design, firmware and analysis software. The firmware ran only against simulated hardware. Nothing has been built or measured.

## The question

The owner of a node controls the meter and whatever is connected to it. They could plug in a mains power supply and report that energy as solar.

A solar panel has a current-voltage (I-V) curve with a soft knee. An ordinary power supply does not. Our meter sweeps almost the whole curve in about a quarter of a second in full sun and checks its shape.

## Simulation results

200 curves per case, with noise similar to the sensor's. Thresholds came from a separate set of 200 panel curves ([simulacion.py](simulacion.py)).

| Case | Accepted as a panel | Outcome |
|---|---|---|
| Unshaded panel | 96 % | Correct |
| A1. Supply with a current limit | 0 % | Detected |
| A2. Supply with a series resistor | 0 % | Detected |
| A3. Current-limited supply with a tuned resistor | 0 % | Detected |
| **A4. Current source with a diode string** | **98 %** | **Not detected** |
| Real panel, partly shaded | 0 % | Rejected by mistake |

A4 passes because a diode string is almost the equivalent circuit of a panel, and the diodes cost a few dollars.

We then ran the real firmware logic against a virtual sensor, relay and capacitor. Shaded curves are now marked "inconclusive". The panel was accepted 95 % of the time and flagged as suspicious 5 %, exactly at our limit. A4 passed 58 % of the time when the supply had an output capacitor, and **100 % without it**. That virtual test bench is not in this repository.

**Conclusion:** the curve is a first filter, not proof of solar generation.

## How it works

```text
Panel (+) -- 1 A fuse --+-- IN+ [INA226, R100] IN- -- 2.2 ohm -- NO -+
                        |                                            |
                      VBUS                                     COM (relay) --+-- (+) 4700 uF
                                                                     |       |
                            GND -- 100 ohm ------------------- NC ---+      (-)
                                                                             |
Panel (-) ------------- common GND (INA226, ESP32, relay) -------------------+

INA226 SDA/SCL -- ESP32 GPIO21/22      INA226 VCC -- 3.3 V      Relay IN -- ESP32 GPIO26
```

1. **At rest (NC):** the capacitor discharges through 100 ohm and the open-circuit voltage is measured.
2. **Sweep (NO):** the panel charges the capacitor, so the voltage rises from about 1.5 V (because of the series resistance) to open circuit and covers almost the whole curve. By calculation, this takes about 0.25 s in full sun and 1.3 s at 20 % sun.
3. The analysis computes the fill factor and how far the curve is from a single-diode model.

Each curve is marked *compatible*, *inconclusive* (shade steps or too little light) or *suspicious*.

## Parts

Prices are in USD. Those marked * are our own estimates.

| Part | Specification | Price |
|---|---|---|
| Solar panel | 10 W, 12 V nominal, Voc up to 23 V, **Isc up to 0.65 A** | 28–46 |
| ESP32 DevKit | Any with I²C | 5–20 |
| INA226 module | With an **R100** (0.1 ohm) shunt | 2–9 |
| 1-channel relay module | 5 V coil, **3.3 V compatible input**, NO and NC contacts | 2–5 * |
| Electrolytic capacitor | 4700 µF, 35 V or more | 2–4 * |
| 5 W resistors | 2.2 ohm and 100 ohm | 1–3 * |
| Fuse and holder | 1 A | 1–2 * |

You also need a multimeter, a breadboard and wires. To try A4 you need about 35 1N4007 diodes and a supply with adjustable voltage and current limits.

## Safety

- **Check with a multimeter that the voltage is below 30 V before connecting the INA226.** Its absolute limit is 36 V, so two 12 V panels in series are too much.
- **Check the capacitor's polarity twice.** Connected backwards, it can burst.
- Diodes and resistors get hot. Do not leave them running unattended.
- While testing fakes, power the ESP32 from a USB battery or an unplugged laptop, so that grounds are not joined through a charger.
- Do not open the power supply or charger.

## Build and measure

1. Open `firmware/trazador/trazador.ino` in the Arduino IDE. It compiles with version 2.0.17 of the esp32 package; version 3 is untested.
2. Connect one part at a time: first the ESP32 and INA226, then the relay, then the panel in the sun, and the capacitor last. In the serial monitor at 460800 baud, `i` takes a reading and `b` runs a sweep.
3. Close the serial monitor and capture curves:

```bash
python capturar.py --puerto COM3 --caso panel --cantidad 100 --carpeta datos/calibracion --nota "clear sky"
python analizar.py calibrar "datos/calibracion/*.csv" --isc-nominal 0.60
python analizar.py probar "datos/prueba/*.csv"
```

Use your own port and the Isc printed on your panel. Save new curves in `datos/prueba` before running `probar`. The program refuses to change the thresholds once they exist, because tuning them after seeing the test data would invalidate the result.

## What counts as success

- At most 5 % of unshaded panel curves are marked suspicious.
- At most 5 % of shaded curves are marked suspicious.
- At least 95 % of A1, A2 and A3 curves are detected, each on its own.
- The A4 result is published, whatever it is.

Calibration takes 3 days with varied skies. The thresholds are then frozen and tested for another 3 days, with at least 100 curves per case.

## Known limits

- The simulations use ideal models. Real panels may behave differently.
- Many 10 W panels have no bypass diodes, so shade may bend the curve instead of adding a step.
- The firmware does not sign its data. Anyone can edit a CSV file.
- A real panel lit by a lamp would pass. It wastes almost all the energy, so it is probably not worth doing.

## Prior work

- [I-V measurement with a capacitive load, Cox and Warner](https://www.osti.gov/biblio/5494902)
- [Low-cost microcontroller I-V tracer, De Riso et al.](https://eprints.whiterose.ac.uk/214597/1/micromachines-15-00896.pdf)
- [Panel simulator with a current source and diodes, Cornell](https://people.ece.cornell.edu/land/courses/eceprojectsland/STUDENTPROJ/2018to2019/odk8_kk969/project_159_report.pdf), a precedent for A4
- [INA226 datasheet, Texas Instruments](https://www.ti.com/lit/gpn/INA226)
