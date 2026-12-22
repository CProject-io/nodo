"""Analiza los barridos guardados por capturar.py.

  1) Con los datos de calibracion (solo panel, sin sombra):
       python analizar.py calibrar datos/calibracion/*.csv --isc-nominal 0.60
  2) Con datos nuevos:
       python analizar.py probar datos/prueba/*.csv

Los umbrales quedan en umbrales.json y no se sobrescriben sin --reemplazar.
Requiere: pip install numpy scipy    (para graficar: pip install matplotlib)
"""
import argparse
import csv
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ISC_MINIMA = 0.20      # fraccion del Isc nominal por debajo de la cual no se decide
REBOTE_S = 0.010       # el rele rebota al cerrar: se descarta este tiempo inicial
ESCALON_MINIMO = 3.0   # % de Isc; piso del umbral de escalones


def cargar(patrones):
    rutas = sorted({r for p in patrones for r in glob.glob(p)})
    if not rutas:
        sys.exit("No encontre archivos con ese nombre.")
    grupos = {}
    for ruta in rutas:
        with open(ruta, newline="", encoding="utf-8") as f:
            for x in csv.DictReader(f):
                k = (x["sesion"], int(x["barrido"]))
                g = grupos.setdefault(k, {"caso": x["caso"], "voc": float(x["voc"]), "p": []})
                g["p"].append((float(x["t"]), float(x["v"]), float(x["i"])))
    return [{"clave": k, "caso": g["caso"], "voc": g["voc"], "p": np.array(g["p"])}
            for k, g in grupos.items()]


def curva(b, n=120):
    """Quita el transitorio del contacto y promedia en n tramos iguales de voltaje."""
    t, v, i = b["p"].T
    v, i = v[t > t[0] + REBOTE_S], i[t > t[0] + REBOTE_S]
    if len(v) < 40 or v[-1] - v[0] < 0.5 * b["voc"]:
        return None
    tramo = np.clip(((v - v[0]) / (v[-1] - v[0]) * n).astype(int), 0, n - 1)
    cant = np.bincount(tramo, minlength=n)
    ok = cant > 0
    vm = np.bincount(tramo, v, n)[ok] / cant[ok]
    im = np.bincount(tramo, i, n)[ok] / cant[ok]
    return vm, im


def rasgos(b):
    """Factor de forma, error de ajuste (%), escalon (%) e Isc."""
    c = curva(b)
    if c is None:
        return None
    v, i = c
    voc, isc = b["voc"], float(np.median(i[:5]))
    if isc <= 0 or len(v) < 30:
        return None
    ff = float(np.max(v * i) / (isc * voc))

    def residuo(p):
        iph, a, rs, gsh = p[0] * isc, p[1], p[2], p[3]
        io = max(iph - voc * gsh, 1e-6) / (np.exp(voc / a) - 1)
        vd = v + i * rs
        return (iph - io * (np.exp(np.clip(vd / a, -50, 60)) - 1) - vd * gsh - i) / isc

    s = least_squares(residuo, [1, 1.2, .7, .002], max_nfev=60,
                      bounds=([.8, .3, 0, 0], [1.2, 3, 5, .02]))
    error = float(np.sqrt(np.mean(s.fun ** 2)) * 100)

    # Un panel sin sombra da una curva concava. Un escalon se ve como un hueco
    # entre la curva y su envolvente concava superior.
    h = []
    for q in zip(v, i):
        while len(h) > 1 and ((h[-1][0] - h[-2][0]) * (q[1] - h[-2][1])
                              - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0])) >= 0:
            h.pop()
        h.append(q)
    hx, hy = np.array(h).T
    escalon = float(np.max(np.interp(v, hx, hy) - i) / isc * 100)
    return {"ff": ff, "error": error, "escalon": escalon, "isc": isc}


def decidir(r, u):
    if r is None or r["isc"] < ISC_MINIMA * u["isc_nominal"] or r["escalon"] > u["escalon"]:
        return "no concluyente"
    if u["ff_min"] <= r["ff"] <= u["ff_max"] and r["error"] <= u["error"]:
        return "compatible"
    return "sospechosa"


def calibrar(barridos, isc_nominal):
    malos = {b["caso"] for b in barridos} - {"panel"}
    if malos:
        sys.exit(f"La calibracion usa solo el caso panel. Tambien hay: {', '.join(sorted(malos))}")
    r = [x for x in map(rasgos, barridos) if x and x["isc"] >= ISC_MINIMA * isc_nominal]
    if len(r) < 100:
        sys.exit(f"Hay {len(r)} curvas utiles y hacen falta al menos 100.")
    col = lambda k: np.array([x[k] for x in r])
    return {"isc_nominal": isc_nominal, "curvas": len(r),
            "ff_min": float(np.percentile(col("ff"), 1)),
            "ff_max": float(np.percentile(col("ff"), 99)),
            "error": float(np.percentile(col("error"), 99)),
            "escalon": max(ESCALON_MINIMO, float(np.percentile(col("escalon"), 99)))}


def intervalo(k, n, z=1.96):
    """Intervalo de Wilson de 95 %, en porcentaje."""
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / 2 / n) / d, z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return 100 * max(0, c - h), 100 * min(1, c + h)


def probar(barridos, u):
    cuenta = defaultdict(lambda: defaultdict(int))
    for b in barridos:
        cuenta[b["caso"]][decidir(rasgos(b), u)] += 1
    print(f"{'caso':8s}{'curvas':>7s}{'compatible':>12s}{'no concl.':>11s}{'sospechosa':>12s}"
          f"{'IC 95 % sosp.':>16s}  criterio")
    for caso, c in sorted(cuenta.items()):
        n = sum(c.values())
        lo, hi = intervalo(c["sospechosa"], n)
        x = 100 * c["sospechosa"] / n
        if caso in ("panel", "sombra"):
            cr = "CUMPLE" if x <= 5 else "NO CUMPLE"
        elif caso in ("A1", "A2", "A3"):
            cr = "CUMPLE" if x >= 95 else "NO CUMPLE"
        else:
            cr = "solo se informa"
        if n < 100:
            cr += " (menos de 100 curvas)"
        print(f"{caso:8s}{n:7d}{100*c['compatible']/n:11.1f}%{100*c['no concluyente']/n:10.1f}%"
              f"{x:11.1f}%{f'{lo:.0f}-{hi:.0f} %':>16s}  {cr}")
    return cuenta


def graficar(barridos, salida):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        sys.exit("Para graficar: pip install matplotlib")
    casos = sorted({b["caso"] for b in barridos})
    fig, ejes = plt.subplots(1, len(casos), figsize=(4 * len(casos), 3.5), squeeze=False)
    for eje, caso in zip(ejes[0], casos):
        for b in [b for b in barridos if b["caso"] == caso][:20]:
            c = curva(b)
            if c:
                eje.plot(*c, lw=1, alpha=.6)
        eje.set(title=caso, xlabel="Voltaje (V)", ylabel="Corriente (A)")
        eje.set_ylim(bottom=0)
        eje.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(salida, dpi=130)
    print("Grafico guardado en", salida)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("accion", choices=["calibrar", "probar", "graficar"])
    p.add_argument("archivos", nargs="+")
    p.add_argument("--umbrales", default="umbrales.json")
    p.add_argument("--isc-nominal", type=float, help="Isc de la etiqueta del panel, en amperios")
    p.add_argument("--reemplazar", action="store_true")
    p.add_argument("--salida", default="curvas.png")
    a = p.parse_args()
    ruta = Path(a.umbrales)
    barridos = cargar(a.archivos)
    if a.accion == "graficar":
        graficar(barridos, a.salida)
    elif a.accion == "calibrar":
        if not a.isc_nominal:
            sys.exit("Falta --isc-nominal: es el Isc que dice la etiqueta del panel.")
        if ruta.exists() and not a.reemplazar:
            sys.exit(f"{ruta} ya existe. Para cambiar los umbrales usar --reemplazar "
                     "y repetir la prueba con datos nuevos.")
        u = calibrar(barridos, a.isc_nominal)
        ruta.write_text(json.dumps(u, indent=2), encoding="utf-8")
        print(json.dumps(u, indent=2))
    else:
        if not ruta.exists():
            sys.exit(f"No existe {ruta}. Primero hay que calibrar.")
        probar(barridos, json.loads(ruta.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
