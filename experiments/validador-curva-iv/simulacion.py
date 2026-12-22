"""Simulacion previa del experimento 1 del validador de generacion.
Compara curvas I-V de un panel de 10 W con fuentes que intentan imitarlo.
Es un modelo ideal: orienta el diseno, no reemplaza la medicion real.
Uso: python simulacion.py
"""
import numpy as np
from scipy.optimize import brentq, least_squares

rng = np.random.default_rng(1)
VT, NS = 0.02569, 36          # tension termica por celda a 25 C, celdas en serie
ISC, VOC = 0.60, 21.6         # panel de 10 W / 12 V nominal
R_CARGA = 2.3                 # resistencia serie de 2.2 ohm + shunt de 0.1 ohm
N_PTS = 120


def corriente(v, iph, io, a, rs, rsh):
    """Modelo de un diodo: resuelve I por Newton amortiguado (vectorial)."""
    i = np.full_like(v, iph * 0.5)
    for _ in range(80):
        e = np.exp(np.clip((v + i * rs) / a, -50, 60))
        f = iph - io * (e - 1) - (v + i * rs) / rsh - i
        df = -io * e * rs / a - rs / rsh - 1
        i = i - np.clip(f / df, -0.2, 0.2)
    return i


def barrido(fun, voc):
    """Mide desde cerca de cortocircuito hasta Voc, con ruido y cuantizacion."""
    v0 = brentq(lambda v: fun(np.array([v]))[0] - v / R_CARGA, 0, voc)
    v = np.linspace(v0, voc * 0.998, N_PTS)
    i = fun(v)
    v = np.round((v * (1 + rng.normal(0, .001)) + rng.normal(0, .004, N_PTS)) / .00125) * .00125
    i = np.round((i * (1 + rng.normal(0, .005)) + rng.normal(0, .0008, N_PTS)) / 25e-6) * 25e-6
    return v, i


def panel(sombra=False):
    g, dt = rng.uniform(.2, 1.05), rng.uniform(0, 40)
    a = NS * rng.uniform(1.0, 1.4) * VT * (1 + dt / 298)
    voc = VOC * (1 - .003 * dt) + a * np.log(g)
    rs, rsh, iph = rng.uniform(.3, 1.2), rng.uniform(200, 1500), ISC * g
    io = (iph - voc / rsh) / (np.exp(voc / a) - 1)
    f = lambda v: corriente(v, iph, io, a, rs, rsh)
    # nubosidad: la irradiancia cambia hasta 3 % durante el barrido
    deriva = rng.uniform(-.03, .03)
    v, i = barrido(f, voc)
    i = i + deriva * iph * np.linspace(0, 1, len(i)) * (i > 0.05 * iph)
    if sombra:   # media serie sombreada, con diodo de bypass
        k = rng.uniform(.3, .8)
        i = np.where(v > voc * .48, np.minimum(i, iph * k), i)
    return v, i


def fuente_cc_cv():
    v0, il, r = rng.uniform(17, 22), rng.uniform(.15, .6), rng.uniform(.01, .1)
    return barrido(lambda v: np.minimum(il, (v0 - v) / r), v0)


def fuente_resistencia():
    v0, isc = rng.uniform(17, 22), rng.uniform(.15, .6)
    return barrido(lambda v: isc * (1 - v / v0), v0)


def fuente_cc_resistencia():
    """Atacante que ajusta el codo para copiar el factor de forma del panel."""
    v0, il, k = rng.uniform(17, 22), rng.uniform(.15, .6), rng.uniform(.72, .85)
    return barrido(lambda v: np.minimum(il, il * (v0 - v) / (v0 * (1 - k))), v0)


def cadena_diodos():
    """Fuente de corriente + diodos en serie: el circuito equivalente del panel."""
    a = rng.uniform(28, 34) * rng.uniform(1.3, 1.9) * VT
    voc, iph = rng.uniform(18, 21.5), rng.uniform(.15, .6)
    rs, rsh = rng.uniform(.3, 1.5), rng.uniform(300, 5000)
    io = (iph - voc / rsh) / (np.exp(voc / a) - 1)
    return barrido(lambda v: corriente(v, iph, io, a, rs, rsh), voc)


def rasgos(v, i):
    isc, voc = np.median(i[:5]), v[-1]
    ff = np.max(v * i) / (isc * voc)

    def res(p):
        iph, a, rs, gsh = p[0] * isc, p[1], p[2], p[3]
        io = max(iph - voc * gsh, 1e-6) / (np.exp(voc / a) - 1)
        # forma explicita: usa la corriente medida dentro de la exponencial
        vd = v + i * rs
        return (iph - io * (np.exp(np.clip(vd / a, -50, 60)) - 1) - vd * gsh - i) / isc
    s = least_squares(res, [1, 1.2, .7, .002], bounds=([.8, .3, 0, 0], [1.2, 3, 5, .02]),
                      max_nfev=60)
    return ff, np.sqrt(np.mean(s.fun ** 2)) * 100


N = 200
casos = {"Panel, sol pleno a parcial": panel, "Panel con sombra parcial": lambda: panel(True),
         "A1 Fuente CC/CV": fuente_cc_cv, "A2 Fuente + resistencia": fuente_resistencia,
         "A3 Fuente CC + resistencia": fuente_cc_resistencia,
         "A4 Cadena de diodos": cadena_diodos}
cal = np.array([rasgos(*panel()) for _ in range(N)])          # calibracion
ff_lo, ff_hi = np.percentile(cal[:, 0], [1, 99])
e_max = np.percentile(cal[:, 1], 99)
print(f"Umbrales: FF {ff_lo:.3f}-{ff_hi:.3f}, error <= {e_max:.2f} % de Isc")
print(f"{'caso':30s} {'FF':>13s} {'error %':>13s} {'aceptadas':>10s}")
for n, f in casos.items():                                     # prueba, datos nuevos
    x = np.array([rasgos(*f()) for _ in range(N)])
    ok = (x[:, 0] >= ff_lo) & (x[:, 0] <= ff_hi) & (x[:, 1] <= e_max)
    q = lambda c: f"{np.percentile(x[:, c], 5):.2f}-{np.percentile(x[:, c], 95):.2f}"
    print(f"{n:30s} {q(0):>13s} {q(1):>13s} {ok.mean()*100:9.1f}%")
