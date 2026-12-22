"""Cuanto cuesta y cuanto gana un nodo falso frente a uno honesto.

Cada dato tiene un valor bajo, uno medio y uno alto. Se sortean 20.000 combinaciones para ver
si las conclusiones dependen de un numero en particular. No es un pronostico.

Requiere numpy. Uso: python modelo.py [semilla]
"""
import sys

import numpy as np

N = 20_000
PESOS_POR_USD = 41.63            # 22/12/2026
KWH_USD = 8.452 * 1.22 / PESOS_POR_USD   # UTE residencial simple, 101-600 kWh, con IVA

# (bajo, medio, alto). USD salvo que se indique. "e" = estimacion sin fuente.
DATOS = {
    "panel_100w": (80, 100, 130),       # publicaciones de Uruguay: 98 y 104
    "bateria_500wh": (120, 180, 300),   # e
    "regulador": (15, 30, 50),          # e
    "raspberry": (75, 100, 115),        # precios 2026 para 4 GB
    "medidor": (30, 50, 80),            # e: medidor sellado, todavia no existe
    "caja_cables": (30, 50, 80),        # e
    "mantenimiento_anual": (5, 10, 20), # e
    "fuente_falsa": (10, 25, 50),       # e: cargador, regulador y celda que copia la luz
    "perdida": (.20, .35, 1.0),         # e: energia que se pierde si se recircula; 1 = toda
    "consumo_w": (4, 5, 8),             # Raspberry Pi 4: 2,7 W en reposo y 6,4 W a pleno
    "vida_equipos": (4, 6, 8),          # e, anios
    "vida_panel": (15, 20, 25),         # e, anios
    "rendimiento": (1250, 1400, 1550),  # kWh por kW de panel y por anio
}


def sortear(rng):
    d = {k: rng.triangular(a, m, b, N) for k, (a, m, b) in DATOS.items()}
    return costos(d)


def costos(d):
    """Costo anual de cada tipo de nodo."""
    d = dict(d)
    d["kwh_nodo"] = d["consumo_w"] * 8.76                 # lo que consume el nodo en un anio
    d["kwh_panel"] = .1 * d["rendimiento"]                # lo que genera un panel de 100 W
    v = d["vida_equipos"]
    comun = d["medidor"] / v
    d["honesto_nuevo"] = (comun + d["panel_100w"] / d["vida_panel"]
                          + (d["bateria_500wh"] + d["regulador"] + d["raspberry"]
                             + d["caja_cables"]) / v + d["mantenimiento_anual"])
    d["honesto_con_panel"] = comun + d["raspberry"] / v   # ya tiene energia solar en su casa
    d["honesto_con_todo"] = comun                         # ya tiene energia solar y computadora
    d["falso_equipo"] = (comun + d["fuente_falsa"] / v
                         + d["kwh_nodo"] * KWH_USD * d["perdida"])
    d["falso_programa"] = np.zeros_like(comun)            # una PC firma por miles de nodos
    return d


def deposito(ganancia_anual, inversion, auditoria_anual, anios=3):
    """Deposito que deja en cero la ganancia esperada de un nodo falso.

    Cada mes puede tocarle una inspeccion fisica; si le toca, pierde el deposito y deja de cobrar.
    """
    q = 1 - (1 - auditoria_anual) ** (1 / 12)
    sigue = (1 - q) ** np.arange(1, 12 * anios + 1)
    return np.maximum(0, (ganancia_anual / 12 * sigue.sum() - inversion) / (1 - sigue[-1]))


def rango(x):
    a, m, b = np.percentile(x, [5, 50, 95])
    return f"{m:7.0f}   ({a:.0f} a {b:.0f})"


def main():
    rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    d = sortear(rng)
    print(f"Precio de la electricidad: {KWH_USD:.3f} USD/kWh. Valores: mediana (90 % central)\n")

    print("1. Valor de la energia, USD por anio")
    print("   lo que consume el nodo      ", rango(d["kwh_nodo"] * KWH_USD))
    print("   todo lo que da un panel 100 W", rango(d["kwh_panel"] * KWH_USD))

    print("\n2. Costo de cada nodo, USD por anio")
    for k in ("honesto_nuevo", "honesto_con_panel", "honesto_con_todo", "falso_equipo", "falso_programa"):
        print(f"   {k:20s}", rango(d[k]))
    print(f"   el falso con equipo cuesta menos que el honesto nuevo en "
          f"{100*np.mean(d['falso_equipo'] < d['honesto_nuevo']):.1f} % de los sorteos")

    print("\n3. Tope de recompensa anual por nodo")
    tope = np.percentile(d["falso_equipo"], 5)
    print(f"   prudente (el falso pierde en 95 % de los sorteos): {tope:.0f} USD")
    print(f"   parte del costo de un nodo honesto nuevo que cubre: "
          f"{100*tope/np.median(d['honesto_nuevo']):.0f} %")
    for k, n in (("honesto_con_panel", "ya tiene panel"),
                 ("honesto_con_todo", "ya tiene panel y computadora")):
        print(f"   cubre todo el costo del que {n} en {100*np.mean(d[k] <= tope):.0f} % de los sorteos")

    print("\n4. Reparto: si se emite el valor de toda la energia de un panel de 100 W")
    for parte in (.6, .3):
        r = parte * d["kwh_panel"] * KWH_USD
        print(f"   {parte*100:.0f} % para el nodo", rango(r), "USD/anio;",
              f"cubre {100*np.median(r/d['honesto_nuevo']):.0f} % del costo honesto nuevo")

    print("\n5. Bolsa fija de 5.000 USD por anio, repartida por igual")
    m = {k: float(np.median(d[k])) for k in ("honesto_nuevo", "falso_equipo")}
    print(f"   sin falsos alcanza para {5000/m['honesto_nuevo']:.0f} nodos honestos nuevos")
    print(f"   con falsos, entran hasta {5000/m['falso_equipo']:.0f} nodos y cada uno cobra "
          f"{m['falso_equipo']:.0f}: el honesto nuevo pierde {m['honesto_nuevo']-m['falso_equipo']:.0f}")

    print("\n6. Deposito necesario si se paga el costo completo de un nodo honesto nuevo")
    inv = d["medidor"] + d["fuente_falsa"]
    gasto = d["kwh_nodo"] * KWH_USD * d["perdida"]
    for p in (.05, .10, .25, .50):
        a = deposito(d["honesto_nuevo"] - gasto, inv, p)
        b = deposito(d["honesto_nuevo"], 0, p)
        print(f"   inspeccion anual {p*100:3.0f} %: con equipo {rango(a)}   solo programa {rango(b)}")

    print("\n7. Llegar a 1/3 de los votos de una red con 100 nodos honestos: 50 nodos falsos")
    print(f"   con equipo: {rango(50*inv)} USD de inversion; solo programa: casi 0")

    print("\n8. Parte de costo de la primera formula (C_avg / E_total), con 1 token por kWh")
    for nodos in (1, 100, 10_000):
        e = nodos * 140
        print(f"   {nodos:6d} nodos: token {KWH_USD/e:.2e} USD; todo lo emitido en el anio vale "
              f"{KWH_USD/e*e:.2f} USD")


if __name__ == "__main__":
    main()
