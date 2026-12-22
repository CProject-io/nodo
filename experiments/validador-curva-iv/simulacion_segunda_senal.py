"""Simulacion de la segunda senal: comparar la corriente del panel con una luz de referencia.

Modelo: un campo de nubes que se mueve con el viento. Cada ventana dura 30 minutos con una
muestra cada 10 s. La "diferencia" compara los cambios del panel con los de la referencia:
0 es identico y 1 es lo que da una fuente que no cambia nunca.

Es un modelo ideal, no una medicion. Requiere numpy. Uso: python simulacion_segunda_senal.py [semilla]
"""
import sys

import numpy as np

DT, MUESTRAS = 10.0, 180            # segundos, muestras por ventana (30 min)
CELDA = 20.0                        # metros por celda del campo de nubes
NX, NY = 4096, 1024                 # unos 82 km x 20 km
DISTANCIAS = [0, 50, 200, 1000, 3000]
VARIACION_MINIMA = 0.05             # la luz tiene que variar al menos 5 % para decidir
CAMPOS, POR_CAMPO = 24, 25          # por conjunto (calibracion y prueba)

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 7)


def campo_nubes():
    """Transmision de la luz (1 = despejado) sobre un mapa periodico."""
    kx = np.fft.fftfreq(NX, CELDA)[:, None]
    ky = np.fft.rfftfreq(NY, CELDA)[None, :]
    k = np.hypot(kx, ky)
    amp = (k ** 2 + (1 / 5000) ** 2) ** (-1.35)     # manchas de cientos de metros a km
    f = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((NX, NY))) * amp, s=(NX, NY))
    f = (f - f.mean()) / f.std()
    umbral = rng.uniform(-1.2, 2.2)                  # de casi cubierto a casi despejado
    return 1 - rng.uniform(.5, .75) / (1 + np.exp(-(f - umbral) / .12))


def leer(campo, x, y):
    """Interpolacion bilineal periodica."""
    x, y = np.asarray(x) / CELDA, np.asarray(y) / CELDA
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = x - i, y - j
    c = lambda p, q: campo[p % NX, q % NY]
    return ((1 - a) * (1 - b) * c(i, j) + a * (1 - b) * c(i + 1, j)
            + (1 - a) * b * c(i, j + 1) + a * b * c(i + 1, j + 1))


def sol(t0):
    """Subida o bajada lenta de un dia despejado durante la ventana."""
    h = t0 + np.arange(MUESTRAS) * DT / 3600
    return np.sin(np.pi * (h - 6) / 12)


def medir(g):
    """Ruido de sensor y de temperatura: 1 % por muestra y una deriva lenta de hasta 2 %."""
    deriva = 1 + rng.uniform(-.02, .02) * np.linspace(0, 1, len(g))
    return np.maximum(g * deriva * (1 + .01 * rng.standard_normal(len(g))), 1e-3)


def cambios(g):
    """Logaritmo sin su tendencia recta: elimina escala, suciedad y el paso lento del sol."""
    y, x = np.log(g), np.linspace(-1, 1, len(g))
    return y - y.mean() - x * (x @ y) / (x @ x)


def diferencia(panel, ref):
    p, r = cambios(panel), cambios(ref)
    return float(np.std(p - r) / np.std(r)), float(np.std(r))


def ventana(campo, otro):
    v, t0 = rng.uniform(3, 12), rng.uniform(8, 15.5)
    x0, y0 = rng.uniform(0, NX * CELDA), rng.uniform(0, NY * CELDA)
    t = np.arange(MUESTRAS) * DT
    luz = lambda c, dx=0., dy=0., ret=0.: leer(c, x0 + dx - v * (t - ret), y0 + dy)
    s = sol(t0)
    real = luz(campo) * s
    honesto = medir(real)
    # Un vecino en una direccion cualquiera respecto del viento
    refs = {}
    for d in DISTANCIAS:
        ang = rng.uniform(0, 2 * np.pi)
        refs[d] = medir(luz(campo, d * np.cos(ang), d * np.sin(ang)) * s)
    # Dato publico de luz: promedio de 10 min que llega 10 min tarde
    largo = leer(campo, x0 - v * (np.arange(-120, MUESTRAS) * DT), y0)
    api = np.repeat([largo[120 + k - 120:120 + k - 60].mean() for k in range(0, MUESTRAS, 60)], 60)
    sombra = real.copy()
    a = rng.integers(20, 120)
    sombra[a:a + rng.integers(20, 60)] *= rng.uniform(.3, .7)
    ataques = {
        "honesto": honesto,
        "honesto, sombra solo en el panel": medir(sombra),
        "B1 fuente fija": medir(np.full(MUESTRAS, .6)),
        "B2 sigue el reloj": medir(s),
        "B3 repite otro dia": medir(luz(otro) * s),
        "B4 dato publico de luz": medir(api * s),
        "B5 copia la luz, 60 s tarde": medir(luz(campo, ret=60) * s),
        "B5 copia la luz, 10 s tarde": medir(luz(campo, ret=10) * s),
        "B5 copia la luz, 1 s tarde": medir(luz(campo, ret=1) * s),
    }
    return {(n, d): diferencia(p, r) for n, p in ataques.items() for d, r in refs.items()}


def conjunto():
    campos = [campo_nubes() for _ in range(CAMPOS)]
    out = []
    for k, c in enumerate(campos):
        out += [ventana(c, campos[(k + 1) % CAMPOS]) for _ in range(POR_CAMPO)]
    return out


def main():
    calib, prueba = conjunto(), conjunto()
    casos = list(dict.fromkeys(n for n, _ in calib[0]))
    print(f"{len(calib)} ventanas de calibracion y {len(prueba)} de prueba, con nubes distintas")
    umbral, utiles = {}, {}
    for d in DISTANCIAS:
        c = [w["honesto", d][0] for w in calib if w["honesto", d][1] >= VARIACION_MINIMA]
        umbral[d] = float(np.percentile(c, 95))
        utiles[d] = [w for w in prueba if w["honesto", d][1] >= VARIACION_MINIMA]
    fila = lambda n, xs: print(f"{n:34s}" + "".join(f"{x:>9s}" for x in xs))
    fila("distancia a la referencia", [f"{d} m" for d in DISTANCIAS])
    fila("umbral de diferencia", [f"{umbral[d]:.2f}" for d in DISTANCIAS])
    fila("ventanas con luz variable", [f"{100*len(utiles[d])/len(prueba):.0f} %" for d in DISTANCIAS])
    print("Porcentaje de ventanas aceptadas (solo las que tienen luz variable):")
    for n in casos:
        fila(n, [f"{100*np.mean([w[n, d][0] <= umbral[d] for w in utiles[d]]):.0f} %"
                 for d in DISTANCIAS])


if __name__ == "__main__":
    main()
