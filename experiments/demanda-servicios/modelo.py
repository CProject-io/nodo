"""Que servicio podria pagar un nodo de C-Project. Cuentas simples, no es un pronostico.

Cada dato tiene un valor bajo, uno medio y uno alto; se sortean 20.000 combinaciones.
Requiere numpy. Uso: python modelo.py [semilla]
"""
import sys

import numpy as np

N = 20_000
UYU = 41.63                    # pesos por USD, 22/12/2026
NAFTA = 87.01 / UYU            # USD por litro, diciembre 2026
INTERNET = 665 * 12 / UYU      # Antel inalambrico con limite de 100 GB, USD por anio
MERCADO = 150                  # Autolink Agro RTU, USD por equipo y por anio, sin IVA

# (bajo, medio, alto). Todas son estimaciones sin fuente, salvo "nodo".
DATOS = {
    "nodo": (72, 89, 115),             # USD/anio, de ../economia-nodo-falso
    "radio_nodo": (30, 60, 120),       # USD, receptor y antena LoRa
    "sensor": (50, 80, 140),           # USD, placa, radio, medidor, panel chico, bateria y caja
    "vida": (2, 4, 6),                 # anios a la intemperie
    "horas_campo": (3, 6, 12),         # horas de atencion por campo y por anio
    "horas_punto": (.5, 1, 2.5),       # horas de arreglos por punto y por anio
    "hora": (8, 12, 20),               # USD por hora de trabajo tecnico
    "viaje": (15, 30, 60),             # USD por visita al campo
    "visitas": (1, 2, 4),              # visitas por campo y por anio
}


def main():
    rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    d = {k: rng.triangular(a, m, b, N) for k, (a, m, b) in DATOS.items()}

    print("1. Ingreso maximo por anio en otros servicios")
    print(f"   guardar 1 TB lleno, pago de Storj:          {1.35*12:6.1f} USD")
    print(f"   guardar 1 TB lleno, precio de Backblaze B2: {6.95*12:6.1f} USD (lo que paga el cliente)")
    print(f"   servidor comun de Hetzner:                  {5.49*12:6.1f} EUR (lo que paga el cliente)")
    print(f"   Helium IoT, uso pagado por equipo:          {17700*4/43000:6.1f} USD")

    print("\n2. Agua del ganado: resultado por campo y por anio, USD: mediana (90 % central)")
    fijo = d["nodo"] + d["radio_nodo"] / d["vida"] + d["horas_campo"] * d["hora"] + d["visitas"] * d["viaje"]
    punto = d["sensor"] / d["vida"] + d["horas_punto"] * d["hora"]
    p = lambda x: "{1:5.0f} ({0:.0f} a {2:.0f})".format(*np.percentile(x, [5, 50, 95]))
    print("   costo fijo del campo, con internet propio del productor", p(fijo))
    print("   costo por punto medido", p(punto))
    for nombre, extra in (("con internet del productor", 0), ("pagando internet aparte", INTERNET)):
        for precio in (MERCADO, 100, 60):
            fila = []
            for n in (1, 3, 5, 10):
                r = n * (precio - punto) - fijo - extra
                fila.append(f"{n} puntos: {np.median(r):5.0f}, gana en {100*np.mean(r > 0):3.0f} %")
            print(f"   {nombre}, a {precio} USD/punto | " + " | ".join(fila))

    print("\n3. Un nodo compartido por 3 campos vecinos, 3 puntos cada uno")
    atencion = 3 * (d["horas_campo"] * d["hora"] + d["visitas"] * d["viaje"])
    for precio in (MERCADO, 100, 60):
        r = 9 * (precio - punto) - atencion - d["nodo"] - d["radio_nodo"] / d["vida"]
        print(f"   a {precio} USD/punto: {p(r)}, gana en {100*np.mean(r > 0):.0f} %")

    print("\n4. Lo que ahorra el productor en nafta, USD por anio (10 litros cada 100 km)")
    for km in (5, 20, 40):
        print(f"   {km} km ida y vuelta, 2 viajes menos por semana: {km*.1*NAFTA*104:.0f}")


if __name__ == "__main__":
    main()
