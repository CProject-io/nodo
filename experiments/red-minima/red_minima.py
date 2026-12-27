"""Red minima: cuatro nodos virtuales en una computadora, con Reticulum.

        B (repetidor)
       /             \\
  A --+               +-- D        A y D no tienen conexion directa.
       \\             /
        C (repetidor)

Cada nodo es un proceso aparte. Los enlaces son TCP dentro de la misma
computadora: no hay radios. A manda mensajes cifrados a D y solo cuenta como
entregado el que D confirma con su firma.

Uso:  python red_minima.py            (tarda alrededor de un minuto)
"""
import json
import os
import queue
import socket
import subprocess
import sys
import tempfile
import threading
import time

APP = "cproject"
MARCA = b"MENSAJE-EN-CLARO"
ESPERA = 2.0  # segundos que se espera cada confirmacion


# ---------------------------------------------------------------- nodo
def decir(**datos):
    print(json.dumps(datos), flush=True)


def nodo(nombre, carpeta):
    import RNS

    # Reticulum pide un calculo contra el spam antes de cada identidad nueva. En una
    # PC lleva de segundos a minutos, asi que aca se desactiva. Una red real lo usaria.
    RNS.Transport.STAMP_DESTINATIONS = False
    RNS.Transport.STAMPS_ENFORCED = False

    visto = {"paquetes": 0, "con_texto": 0}
    if nombre in "BC":  # el repetidor cuenta lo que pasa y busca texto legible
        original = RNS.Transport.inbound

        def espiar(raw, interface=None):
            visto["paquetes"] += 1
            visto["con_texto"] += MARCA in raw
            return original(raw, interface)

        RNS.Transport.inbound = staticmethod(espiar)

    RNS.Reticulum(carpeta, loglevel=RNS.LOG_CRITICAL)
    propio = None
    if nombre == "D":
        propio = RNS.Destination(RNS.Identity(), RNS.Destination.IN,
                                 RNS.Destination.SINGLE, APP, "mensajes")
        propio.set_proof_strategy(RNS.Destination.PROVE_ALL)
        propio.set_packet_callback(lambda datos, p: decir(recibido=datos.decode()))
        decir(listo=nombre, direccion=propio.hash.hex())
    else:
        decir(listo=nombre)

    destino = None
    for linea in sys.stdin:
        orden = json.loads(linea)
        if orden["que"] == "anunciar":
            # D se vuelve a anunciar cada tanto, para que un repetidor que se
            # reinicio sin memoria pueda encontrarlo.
            def repetir(cada=orden["cada"]):
                while True:
                    propio.announce()
                    time.sleep(cada)
            threading.Thread(target=repetir, daemon=True).start()
        elif orden["que"] == "visto":
            decir(visto=visto)
        elif orden["que"] == "enviar":
            direccion = bytes.fromhex(orden["a"])
            inicio = time.time()
            entregado, via, saltos, intentos = False, None, None, 0
            while not entregado and time.time() - inicio < orden["limite"]:
                if not RNS.Transport.has_path(direccion):
                    RNS.Transport.await_path(direccion, timeout=2)
                if not RNS.Transport.has_path(direccion):
                    continue
                if destino is None:
                    destino = RNS.Destination(
                        RNS.Identity.recall(direccion), RNS.Destination.OUT,
                        RNS.Destination.SINGLE, APP, "mensajes")
                via = RNS.Transport.next_hop_interface(direccion)
                via = via.name if via else None
                saltos = RNS.Transport.hops_to(direccion)
                intentos += 1
                recibo = RNS.Packet(destino, orden["texto"].encode()).send()
                fin = time.time() + ESPERA
                while recibo and time.time() < fin:
                    if recibo.get_status() == RNS.PacketReceipt.DELIVERED:
                        entregado = True
                        break
                    time.sleep(0.005)
                if not entregado:  # ese camino no responde: buscar otro
                    RNS.Transport.expire_path(direccion)
                    RNS.Transport.request_path(direccion)
                    time.sleep(0.5)
            decir(envio=orden["texto"], entregado=entregado, via=via, saltos=saltos,
                  intentos=intentos, segundos=round(time.time() - inicio, 3))


# --------------------------------------------------------- coordinador
def puerto_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Proceso:
    def __init__(self, nombre, base, puertos):
        self.nombre = nombre
        carpeta = os.path.join(base, nombre)
        os.makedirs(carpeta, exist_ok=True)
        repite = nombre in "BC"
        texto = ("[reticulum]\n  enable_transport = %s\n  share_instance = No\n"
                 "[logging]\n  loglevel = 0\n[interfaces]\n" % ("Yes" if repite else "No"))
        if repite:
            # gateway: si no conoce un camino, pregunta por el. Sin esto, un repetidor
            # recien reiniciado ignora el pedido hasta el proximo anuncio de D.
            texto += ("  [[%s]]\n    type = TCPServerInterface\n    enabled = yes\n"
                      "    mode = gateway\n"
                      "    listen_ip = 127.0.0.1\n    listen_port = %d\n" % (nombre, puertos[nombre]))
        else:
            for r in "BC":
                texto += ("  [[%s]]\n    type = TCPClientInterface\n    enabled = yes\n"
                          "    target_host = 127.0.0.1\n    target_port = %d\n" % (r, puertos[r]))
        with open(os.path.join(carpeta, "config"), "w") as f:
            f.write(texto)
        self.p = subprocess.Popen([sys.executable, __file__, "--nodo", nombre, carpeta],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.salida = queue.Queue()
        threading.Thread(target=self._leer, daemon=True).start()
        self.info = self.esperar("listo", 20)

    def _leer(self):
        for linea in self.p.stdout:
            try:
                self.salida.put(json.loads(linea))
            except ValueError:
                pass

    def pedir(self, **orden):
        self.p.stdin.write(json.dumps(orden) + "\n")
        self.p.stdin.flush()

    def esperar(self, clave, limite):
        fin = time.time() + limite
        while time.time() < fin:
            try:
                dato = self.salida.get(timeout=max(0.01, fin - time.time()))
            except queue.Empty:
                break
            if clave in dato:
                return dato
        raise RuntimeError("%s no respondio '%s'" % (self.nombre, clave))

    def apagar(self):
        self.p.kill()
        self.p.wait()


def main():
    base = tempfile.mkdtemp(prefix="red-minima-")
    puertos = {"B": puerto_libre(), "C": puerto_libre()}
    red, fallas = {}, []

    def comprobar(ok, texto):
        print("   %s  %s" % ("BIEN" if ok else "MAL ", texto))
        if not ok:
            fallas.append(texto)

    def enviar(etapa, n, limite):
        respuestas = []
        for k in range(n):
            red["A"].pedir(que="enviar", a=direccion, limite=limite,
                           texto="%s %s-%d" % (MARCA.decode(), etapa, k))
            respuestas.append(red["A"].esperar("envio", limite + 10))
            if not respuestas[-1]["entregado"]:
                break
        return respuestas

    def recibidos():
        textos = []
        while not red["D"].salida.empty():
            d = red["D"].salida.get()
            if "recibido" in d:
                textos.append(d["recibido"])
        return textos

    try:
        for nombre in "BCAD":
            red[nombre] = Proceso(nombre, base, puertos)
        direccion = red["D"].info["direccion"]
        time.sleep(2)
        red["D"].pedir(que="anunciar", cada=10)
        time.sleep(2)

        print("1. Los cuatro nodos encendidos: 20 mensajes de A a D")
        r = enviar("normal", 20, 10)
        primero = r[-1]["via"]
        otro = "C" if primero == "B" else "B"
        comprobar(sum(x["entregado"] for x in r) == 20, "confirmados %d de 20" % sum(x["entregado"] for x in r))
        comprobar(all(x["saltos"] == 2 for x in r), "pasan por un repetidor (%s)" % primero)
        time.sleep(0.5)
        llegaron = recibidos()
        comprobar({x["envio"] for x in r} == set(llegaron), "D recibio exactamente esos textos")
        red[primero].pedir(que="visto")
        v = red[primero].esperar("visto", 5)["visto"]
        comprobar(v["paquetes"] >= 20 and v["con_texto"] == 0,
                  "%s paso %d paquetes y en ninguno se lee el texto" % (primero, v["paquetes"]))

        print("2. Se apaga %s, el repetidor que se estaba usando" % primero)
        red[primero].apagar()
        r = enviar("corte", 20, 20)
        comprobar(sum(x["entregado"] for x in r) == 20, "confirmados %d de 20" % sum(x["entregado"] for x in r))
        comprobar(r[-1]["via"] == otro, "la red cambio a %s" % r[-1]["via"])
        print("         el primer mensaje tardo %.1f s; los demas, %.3f s como maximo"
              % (r[0]["segundos"], max([x["segundos"] for x in r[1:]] or [0])))

        print("3. Se apaga tambien %s: no queda ningun camino" % otro)
        red[otro].apagar()
        r = enviar("aislado", 1, 8)
        comprobar(not r[0]["entregado"], "el mensaje no se da por entregado")

        print("4. Vuelve %s" % primero)
        red[primero] = Proceso(primero, base, puertos)
        r = enviar("vuelta", 5, 30)
        comprobar(sum(x["entregado"] for x in r) == 5, "confirmados %d de 5" % sum(x["entregado"] for x in r))
        print("         el primer mensaje tardo %.1f s" % r[0]["segundos"])
    finally:
        for p in red.values():
            p.apagar()

    print("\nRESULTADO: %s" % ("todo bien" if not fallas else "%d fallas" % len(fallas)))
    return 1 if fallas else 0


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--nodo":
        nodo(sys.argv[2], sys.argv[3])
    else:
        sys.exit(main())
