#!/usr/bin/env python3
"""Hook de Claude Code que pregunta al botón físico antes de usar una herramienta.

Sirve como PreToolUse (se llama antes de cada Bash/Write/Edit) y como
PermissionRequest. Si el puente no está en marcha, o nadie pulsa a tiempo,
no decide nada y Claude Code sigue como siempre (pregunta o no, según sus
reglas). Nunca acepta por su cuenta: solo acepta si se pulsa el botón A.
"""
import json
import os
import socket
import sys

SOCKET_PATH = os.path.join(os.path.expanduser("~"), ".claude-permisos.sock")


def resumen(herramienta, entrada):
    """El texto más útil para leer en 16 caracteres."""
    if not isinstance(entrada, dict):
        return ""
    for clave in ("command", "file_path", "url", "pattern", "query", "path"):
        valor = entrada.get(clave)
        if isinstance(valor, str) and valor:
            return os.path.basename(valor) if clave in ("file_path", "path") else valor
    for valor in entrada.values():
        if isinstance(valor, str) and valor:
            return valor
    return ""


def nombre_corto(herramienta):
    # mcp__servidor__accion -> servidor:accion
    if herramienta.startswith("mcp__"):
        partes = herramienta.split("__")
        return ":".join(partes[1:3])
    return herramienta


REGISTRO = os.path.join(os.path.expanduser("~"), ".claude-permisos-hook.log")


def apuntar(texto):
    """Deja constancia de cada vez que Claude Code llama al hook."""
    try:
        with open(REGISTRO, "a") as f:
            f.write(texto + "\n")
    except OSError:
        pass


def main():
    try:
        evento = json.load(sys.stdin)
    except ValueError:
        return
    evento_hook = str(evento.get("hook_event_name", "PermissionRequest"))
    apuntar("hook llamado (" + evento_hook + "): " + str(evento.get("tool_name")))
    herramienta = str(evento.get("tool_name", "?"))
    peticion = {
        "tool": nombre_corto(herramienta),
        "detail": resumen(herramienta, evento.get("tool_input")),
    }
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as cliente:
            cliente.settimeout(2)
            cliente.connect(SOCKET_PATH)
            cliente.sendall((json.dumps(peticion) + "\n").encode())
            cliente.settimeout(40)
            respuesta = cliente.makefile().readline().strip()
    except OSError:
        return  # sin puente: aviso normal

    if respuesta not in ("allow", "deny"):
        return  # nadie pulsó: Claude Code sigue como siempre
    motivo = "Aceptado con el botón físico." if respuesta == "allow" else "Rechazado con el botón físico."
    if evento_hook == "PreToolUse":
        salida = {"hookEventName": "PreToolUse",
                  "permissionDecision": respuesta,
                  "permissionDecisionReason": motivo}
    else:
        decision = {"behavior": "allow"} if respuesta == "allow" else {"behavior": "deny", "message": motivo}
        salida = {"hookEventName": "PermissionRequest", "decision": decision}
    print(json.dumps({"hookSpecificOutput": salida}))


if __name__ == "__main__":
    main()
