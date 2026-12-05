# claude-arduino

Aprueba lo que hace [Claude Code](https://docs.claude.com/en/docs/claude-code) con un **botón físico**.

Una Arduino Uno con una pantalla LCD 16x2 muestra cada comando que Claude quiere ejecutar. Si pulsas el botón A, se acepta. Si nadie pulsa en 25 segundos, Claude Code sigue como siempre y pregunta en el ordenador.

```
Claude Code ──► hook_permiso.py ──► puente.py ──USB──► Arduino + LCD
     ▲                                                     │
     └──────────────── "allow" ◄──────── botón A pulsado ◄─┘
```

> **Estado: en pruebas.** La parte física ya funciona probada a mano: hook → puente → Arduino → botón → `allow`. Lo que falta confirmar es que Claude Code llame al hook en todas sus versiones; en la app de escritorio todavía no lo hemos visto pasar.

## Qué necesitas

- Arduino Uno R3 (o compatible) y su cable USB
- Pantalla LCD 1602A (controlador HD44780), la que viene en el Starter Kit
- 1 pulsador
- 1 resistencia de 220 Ω (luz de fondo) y 1 de 1 kΩ (contraste, en lugar del potenciómetro)
- Protoboard y cables
- Un ordenador con macOS, Python 3 y [arduino-cli](https://arduino.github.io/arduino-cli/) o el IDE de Arduino

## Conexiones

La LCD funciona en modo de 4 bits.

| Pin LCD | Nombre | Va a |
|---|---|---|
| 1 | VSS | GND |
| 2 | VDD | 5V |
| 3 | V0 (contraste) | resistencia de 1 kΩ → GND |
| 4 | RS | pin 12 |
| 5 | RW | GND |
| 6 | E | pin 11 |
| 11 | D4 | pin 5 |
| 12 | D5 | pin 4 |
| 13 | D6 | pin 3 |
| 14 | D7 | pin 2 |
| 15 | A (luz +) | resistencia de 220 Ω → 5V |
| 16 | K (luz −) | GND |

**Botón A:** entre el **pin 7** y **GND**. No hace falta resistencia, porque el programa usa la resistencia interna de la placa (`INPUT_PULLUP`).

Si ves la pantalla encendida pero sin texto, ajusta el contraste: prueba con una resistencia algo distinta en V0, o vuelve a poner un potenciómetro de 10 kΩ.

## Instalación

### 1. Programa la Arduino

```bash
arduino-cli lib install LiquidCrystal
arduino-cli compile --fqbn arduino:avr:uno claude_permisos
arduino-cli upload  --fqbn arduino:avr:uno -p /dev/cu.usbmodemXXXX claude_permisos
```

Para ver el puerto: `arduino-cli board list`. Al arrancar, la pantalla muestra el bichito, `CLAUDE CODE` y `> esperando`.

### 2. Arranca el puente

```bash
python3 puente.py
```

Abrir el puerto USB reinicia la Arduino, así que el puente lo mantiene abierto y atiende las peticiones por un socket local (`~/.claude-permisos.sock`). Busca solo la primera placa en `/dev/cu.usbmodem*`; si tienes otra, pásale el puerto: `python3 puente.py /dev/cu.usbmodemXXXX`. Déjalo en marcha mientras uses Claude Code.

No necesita instalar nada: solo usa la biblioteca estándar de Python.

### 3. Activa el hook

El archivo `.claude/settings.json` de este repositorio ya lo configura. Abre Claude Code **en esta carpeta**:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Write|Edit|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/hook_permiso.py\"",
            "timeout": 45
          }
        ]
      }
    ]
  }
}
```

Para usarlo en otro proyecto, copia este bloque en el `.claude/settings.json` de ese proyecto y cambia la ruta por la ruta completa a `hook_permiso.py`.

## Cómo funciona

1. Antes de ejecutar un `Bash`, `Write` o `Edit`, Claude Code llama a `hook_permiso.py`.
2. El hook resume la petición (por ejemplo `Bash` + el comando) y se la manda al puente.
3. El puente se la pasa a la Arduino por USB: `R<herramienta>|<detalle>`.
4. La pantalla muestra `? Bash` alternando con `A = aceptar`, y el comando se va deslizando por la segunda línea.
5. **Pulsas A** → la Arduino responde `A` → el hook contesta `allow` y Claude Code lo ejecuta sin preguntar.
6. **No pulsas en 25 s** → el puente manda `C`, la pantalla pone `Sin respuesta` y el hook no decide nada: Claude Code actúa como siempre.

### Seguridad

- **Nunca acepta por su cuenta.** Solo hay `allow` si alguien pulsa el botón. Si el puente no está en marcha, la Arduino está desconectada o algo falla, el hook no decide nada y manda Claude Code.
- El socket solo lo puede usar tu usuario (permisos `600`).
- Cada llamada queda apuntada en `~/.claude-permisos-hook.log`, útil para comprobar si Claude Code está llamando al hook.

## Archivos

| Archivo | Qué hace |
|---|---|
| `claude_permisos/claude_permisos.ino` | Programa de la Arduino: pantalla, animación y botón |
| `puente.py` | Mantiene el USB abierto y atiende peticiones por el socket |
| `hook_permiso.py` | Hook de Claude Code (vale para `PreToolUse` y `PermissionRequest`) |
| `.claude/settings.json` | Activa el hook en esta carpeta |

## Licencia

[MIT](LICENSE)
