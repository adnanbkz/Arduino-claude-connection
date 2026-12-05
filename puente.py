#!/usr/bin/env python3
"""Puente entre Claude Code y la Arduino de los botones de permiso.

Mantiene abierto el puerto USB (abrirlo reinicia la Arduino, así que no se
puede abrir en cada petición) y atiende peticiones por un socket Unix.

Cada cliente manda una línea JSON {"tool": "...", "detail": "..."} y recibe
una línea: "allow", "deny" o "timeout".

Uso:  python3 puente.py [puerto]     (por defecto, el primer /dev/cu.usbmodem*)
Solo usa la biblioteca estándar de Python.
"""
import glob
import json
import os
import select
import socket
import sys
import termios
import threading
import time
import tty
import unicodedata

SOCKET_PATH = os.path.join(os.path.expanduser("~"), ".claude-permisos.sock")
ESPERA_BOTON = 25  # segundos; después Claude Code muestra su aviso normal
BAUDIOS = termios.B115200


def abrir_puerto(ruta):
    fd = os.open(ruta, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    tty.setraw(fd)
    attrs = termios.tcgetattr(fd)
    attrs[4] = attrs[5] = BAUDIOS
    attrs[2] |= termios.CLOCAL | termios.CREAD
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    termios.tcflush(fd, termios.TCIOFLUSH)
    return fd


def leer_linea(fd, limite):
    """Lee una línea del puerto antes de `limite` (time.monotonic) o devuelve None."""
    datos = b""
    while time.monotonic() < limite:
        listos, _, _ = select.select([fd], [], [], 0.1)
        if not listos:
            continue
        trozo = os.read(fd, 64)
        datos += trozo
        if b"\n" in datos:
            return datos.split(b"\n", 1)[0].strip().decode(errors="replace")
    return None


def a_lcd(texto, maximo):
    """La LCD solo tiene ASCII: quita tildes y caracteres raros."""
    plano = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    plano = " ".join(plano.replace("|", "/").split())
    return plano[:maximo]


class Puente:
    def __init__(self, ruta):
        self.ruta = ruta
        self.fd = abrir_puerto(ruta)
        self.cerrojo = threading.Lock()  # una petición en pantalla a la vez
        print(f"Puerto {ruta} abierto, esperando a la Arduino...", flush=True)
        if leer_linea(self.fd, time.monotonic() + 5) == "READY":
            print("Arduino lista.", flush=True)
        else:
            print("Aviso: la Arduino no ha dicho READY; sigo igualmente.", flush=True)

    def preguntar(self, herramienta, detalle):
        with self.cerrojo:
            termios.tcflush(self.fd, termios.TCIFLUSH)
            orden = f"R{a_lcd(herramienta, 30)}|{a_lcd(detalle, 80)}\n"
            os.write(self.fd, orden.encode("ascii"))
            limite = time.monotonic() + ESPERA_BOTON
            while True:
                respuesta = leer_linea(self.fd, limite)
                if respuesta is None:
                    os.write(self.fd, b"C\n")
                    return "timeout"
                if respuesta == "A":
                    return "allow"
                if respuesta == "B":
                    return "deny"


def atender(puente, conexion):
    with conexion:
        conexion.settimeout(5)
        datos = b""
        while b"\n" not in datos:
            trozo = conexion.recv(4096)
            if not trozo:
                return
            datos += trozo
        peticion = json.loads(datos.split(b"\n", 1)[0])
        herramienta = str(peticion.get("tool", "?"))
        detalle = str(peticion.get("detail", ""))
        print(f"Petición: {herramienta} {detalle[:60]}", flush=True)
        resultado = puente.preguntar(herramienta, detalle)
        print(f"  -> {resultado}", flush=True)
        conexion.settimeout(None)
        conexion.sendall((resultado + "\n").encode())


def main():
    if len(sys.argv) > 1:
        ruta = sys.argv[1]
    else:
        puertos = sorted(glob.glob("/dev/cu.usbmodem*"))
        if not puertos:
            sys.exit("No encuentro ninguna Arduino en /dev/cu.usbmodem*")
        ruta = puertos[0]

    puente = Puente(ruta)
    if os.path.exists(SOCKET_PATH):
        os.unlink(SOCKET_PATH)
    servidor = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    servidor.bind(SOCKET_PATH)
    os.chmod(SOCKET_PATH, 0o600)
    servidor.listen()
    print(f"Escuchando en {SOCKET_PATH}. Ctrl+C para parar.", flush=True)
    try:
        while True:
            conexion, _ = servidor.accept()
            threading.Thread(target=atender, args=(puente, conexion), daemon=True).start()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.close()
        os.unlink(SOCKET_PATH)


if __name__ == "__main__":
    main()
