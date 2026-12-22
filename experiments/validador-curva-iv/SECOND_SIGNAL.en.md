# Does comparing a panel with real sunlight catch fakes?

*Condensed English version of [SEGUNDA_SENAL.md](SEGUNDA_SENAL.md), in Spanish.*

**Status:** design only. The results come from a simulation with invented clouds.

## The idea

A power supply with a diode string can imitate [the shape of a panel's curve](README.en.md), but it does not know when a cloud passes.

Every 10 seconds we compare the panel's short-circuit current with that of a small independent reference cell. After 30 minutes we remove the slow trend from both signals and measure how far their changes differ. If the light varied by less than 5 %, the window is inconclusive, because there is nothing to compare.

## Simulation results

Percentage of windows **accepted** as honest, by distance to the reference. There were 600 calibration and 600 test windows, repeated with two random seeds. Where the runs differ, both values are shown.

| Case | 0 m | 50 m | 200 m | 1 km | 3 km |
|---|---|---|---|---|---|
| Honest panel | 96 | 96–97 | 96–99 | 96–97 | 95–97 |
| B1. Fixed supply | 0 | 0 | 0 | **100** | **100** |
| B2. Supply that follows the clock | 0 | 0 | 0 | **100** | **100** |
| B3. Replays another day | 0 | 0 | 1–2 | **79–83** | **88–92** |
| B4. Uses public light data | 0 | 0 | 3–7 | **97** | **99** |
| B5. Copies local light, 60 s late | 0 | 0 | **52–68** | **95–97** | **95–97** |
| B5. Copies local light, 10 s late | **27–32** | **75–79** | **95–98** | **96–97** | **95–97** |
| **B5. Copies local light, 1 s late** | **96** | **96–97** | **96–99** | **96–97** | **95–97** |
| Honest panel, shade that misses the reference | 0 | 0–1 | 38–42 | 70–79 | 82–85 |

## What it means

1. **It works at close range.** Up to 50 m, it catches every fake that does not look at the local light.
2. **At 1 km it is useless.** The two places are not covered by the same cloud at the same moment. This agrees with [measurements from 99 sensors in Germany](https://acp.copernicus.org/articles/17/3317/2017/acp-17-3317-2017.pdf).
3. **It cannot catch someone who copies the light in real time.** A second cell controlling the supply is enough. No threshold fixes this, because both signals are correct.
4. **Shade on the panel alone looks like fraud.**
5. **The reference cannot belong to the node's owner.** It has to come from an independent neighbour, and a young network will not have neighbours that close.

**Conclusion:** we do not know how to prove with cheap sensors that energy is solar. We can only make lying more work. If you know a better signal, [tell us](../../CONTRIBUTING.md).

The share of windows with changing light (76 to 85 %) depends on how we invented the clouds. It says nothing about any real climate.
