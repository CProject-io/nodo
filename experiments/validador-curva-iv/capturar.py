"""Guarda en CSV los barridos que manda el trazador por USB.

Ejemplo:
  python capturar.py --puerto COM3 --caso panel --cantidad 100 --nota "despejado"

Casos: panel, sombra, A1, A2, A3, A4, A5
Requiere: pip install pyserial
"""
import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

CASOS = ["panel", "sombra", "A1", "A2", "A3", "A4", "A5"]
V_LSB, I_LSB = 0.00125, 0.000025   # voltios y amperios por unidad cruda


class Lector:
    """Convierte lineas del firmware en barridos. Descarta los incompletos."""

    def __init__(self):
        self.actual = None

    def linea(self, texto):
        campos = texto.strip().split(",")
        try:
            if campos[0] == "B" and len(campos) == 5:
                self.actual = {"id": int(campos[1]), "voc": int(campos[3]) / 1000, "puntos": []}
            elif campos[0] == "P" and len(campos) == 4 and self.actual:
                self.actual["puntos"].append(
                    (int(campos[1]) / 1e6, int(campos[2]) * V_LSB, int(campos[3]) * I_LSB))
            elif campos[0] == "F" and len(campos) == 4 and self.actual:
                b, self.actual = self.actual, None
                b["motivo"] = campos[3]
                b["integro"] = b["id"] == int(campos[1]) and len(b["puntos"]) == int(campos[2])
                return b
        except ValueError:
            pass    # linea danada: el conteo final no va a coincidir
        return None


class Archivo:
    """Un archivo por sesion: una fila por punto."""

    def __init__(self, carpeta, caso, nota=""):
        Path(carpeta).mkdir(parents=True, exist_ok=True)
        self.sesion = f"{datetime.now():%Y%m%d-%H%M%S}-{caso}"
        self.ruta = Path(carpeta) / f"{self.sesion}.csv"
        self.caso, self.nota = caso, nota
        self.f = open(self.ruta, "x", newline="", encoding="utf-8")
        self.w = csv.writer(self.f)
        self.w.writerow(["sesion", "barrido", "fecha", "caso", "nota", "voc", "t", "v", "i"])

    def guardar(self, b):
        fecha = datetime.now().isoformat(timespec="seconds")
        for t, v, i in b["puntos"]:
            self.w.writerow([self.sesion, b["id"], fecha, self.caso, self.nota,
                             f"{b['voc']:.3f}", f"{t:.6f}", f"{v:.5f}", f"{i:.6f}"])
        self.f.flush()


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--puerto", required=True, help="por ejemplo COM3")
    p.add_argument("--caso", required=True, choices=CASOS)
    p.add_argument("--cantidad", type=int, default=100)
    p.add_argument("--nota", default="")
    p.add_argument("--carpeta", default="datos")
    a = p.parse_args()
    try:
        import serial
    except ImportError:
        sys.exit("Falta pyserial. Instalar con: pip install pyserial")

    lector, archivo, buenos = Lector(), None, 0
    with serial.Serial(a.puerto, 460800, timeout=1) as s:
        time.sleep(2)               # el ESP32 se reinicia al abrir el puerto
        s.reset_input_buffer()
        s.write(b"a")
        ultimo = time.time()
        try:
            while buenos < a.cantidad:
                texto = s.readline().decode("ascii", "replace")
                if texto:
                    ultimo = time.time()
                elif time.time() - ultimo > 30:
                    print("Sin datos hace 30 s. Revisar el puerto y el ESP32.")
                    ultimo = time.time()
                if texto.startswith(("E,", "#")):
                    print(texto.strip())
                b = lector.linea(texto)
                if not b:
                    continue
                if not b["integro"] or b["motivo"] != "completo":
                    print(f"Barrido {b['id']} descartado: "
                          f"{b['motivo'] if b['integro'] else 'datos incompletos'}")
                    continue
                archivo = archivo or Archivo(a.carpeta, a.caso, a.nota)
                archivo.guardar(b)
                buenos += 1
                print(f"{buenos}/{a.cantidad}  Voc {b['voc']:.2f} V, {len(b['puntos'])} puntos")
        except KeyboardInterrupt:
            print("Detenido.")
        finally:
            s.write(b"s")
    if archivo:
        archivo.f.close()
        print("Guardado en", archivo.ruta)


if __name__ == "__main__":
    main()
