<div align="center">

# 🔘 Arduino × Claude Code

**Aprueba lo que hace Claude Code pulsando un botón de verdad.**

Una pantalla LCD te enseña cada comando que Claude quiere ejecutar.<br>
Pulsas el botón A y se ejecuta. No pulsas y Claude Code pregunta como siempre.

[![Arduino Uno](https://img.shields.io/badge/Arduino-Uno_R3-00878F?logo=arduino&logoColor=white)](https://docs.arduino.cc/hardware/uno-rev3/)
[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Claude Code](https://img.shields.io/badge/Claude_Code-hook-D97757?logo=claude&logoColor=white)](https://docs.claude.com/en/docs/claude-code)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green)](LICENSE)

<img src="docs/montaje.jpg" alt="Arduino Uno con una pantalla LCD azul que muestra CLAUDE CODE y > esperando, cableada en una protoboard junto al botón A" width="380">

[Qué hace](#-qué-hace) · [Material](#-material) · [Montaje](#-montaje) · [Software](#-software) · [Cómo funciona](#-cómo-funciona) · [Problemas](#-problemas-frecuentes)

</div>

> [!NOTE]
> **Proyecto en pruebas.** La cadena completa funciona probada a mano (hook → puente → Arduino → botón → `allow`). Falta confirmar que todas las versiones de Claude Code llamen al hook; en la app de escritorio todavía no lo hemos visto.

<br>

## ✨ Qué hace

<p align="center">
  <img src="docs/pantallas.svg" alt="Tres pantallas LCD: en reposo con CLAUDE CODE, una petición de Bash con el comando, y Aceptado tras pulsar A" width="100%">
</p>

| | |
|---|---|
| 👀 **Ves lo que va a pasar** | Cada `Bash`, `Write` o `Edit` aparece en la pantalla antes de ejecutarse |
| 👆 **Decides con la mano** | Un botón físico para aceptar; ideal para demos en directo |
| 🛟 **Nunca acepta solo** | Si nadie pulsa en 25 s, Claude Code sigue con su aviso normal |
| 📦 **Sin dependencias** | Solo la biblioteca estándar de Python y la librería `LiquidCrystal` |

<br>

## 🧰 Material

| | Pieza | Para qué sirve |
|:-:|---|---|
| 1 | **Arduino Uno R3** + cable USB | Lee el botón y escribe en la pantalla |
| 1 | **Pantalla LCD 1602A** (HD44780) | Muestra la petición. Viene en el Arduino Starter Kit |
| 1 | **Pulsador** de 4 patas | El botón A |
| 1 | **Resistencia 220 Ω** · 🔴🔴🟤 | Protege la luz de fondo |
| 1 | **Resistencia 1 kΩ** · 🟤⚫🔴 | Fija el contraste (o un potenciómetro de 10 kΩ) |
| 1 | **Protoboard** + ~16 cables | Para conectarlo todo sin soldar |

**En el ordenador:** macOS · Python 3.9+ · [arduino-cli](https://arduino.github.io/arduino-cli/) o el IDE de Arduino · [Claude Code](https://docs.claude.com/en/docs/claude-code)

<br>

## 🔌 Montaje

<p align="center">
  <img src="docs/cableado.svg" alt="Esquema: cada pin de la LCD unido a su pin de la Arduino, con la resistencia de 1 kΩ en el contraste, la de 220 Ω en la luz de fondo y el botón entre el pin 7 y GND" width="100%">
</p>

> [!TIP]
> En una protoboard, los agujeros de **cada columna están unidos por dentro**, y las dos líneas largas de los bordes (**+** y **−**) recorren toda la placa. Por eso cada pin de la pantalla tiene que ir en su propia columna.

<table>
<tr><th>Paso</th><th>Qué hacer</th><th>✅ Cómo saber que va bien</th></tr>
<tr><td align="center"><b>1</b></td><td>Pincha la LCD en la protoboard, cada pin en una columna distinta</td><td>Los 16 pines entran rectos, sin doblarse</td></tr>
<tr><td align="center"><b>2</b></td><td>Arduino <b>5V</b> → línea <b>+</b> · Arduino <b>GND</b> → línea <b>−</b></td><td>—</td></tr>
<tr><td align="center"><b>3</b></td><td>LCD <b>1</b> → − · LCD <b>2</b> → + · LCD <b>5</b> → −</td><td>—</td></tr>
<tr><td align="center"><b>4</b></td><td>LCD <b>15</b> → resistencia <b>220 Ω</b> → + · LCD <b>16</b> → −</td><td>Al enchufar el USB, la pantalla se ilumina en azul</td></tr>
<tr><td align="center"><b>5</b></td><td>LCD <b>3</b> → resistencia <b>1 kΩ</b> → −</td><td>Aparece una fila de cuadraditos</td></tr>
<tr><td align="center"><b>6</b></td><td>Datos: LCD <b>4</b>→12 · <b>6</b>→11 · <b>11</b>→5 · <b>12</b>→4 · <b>13</b>→3 · <b>14</b>→2</td><td>Los pines 7–10 se quedan libres</td></tr>
<tr><td align="center"><b>7</b></td><td>Botón con las patas en columnas distintas: una → <b>pin 7</b>, la opuesta → −</td><td>No hace falta resistencia (<code>INPUT_PULLUP</code>)</td></tr>
</table>

<br>

## 💻 Software

**1 · Descarga el proyecto**

```bash
git clone https://github.com/adnanbkz/Arduino-claude-connection.git
cd Arduino-claude-connection
```

**2 · Prepara arduino-cli** <sub>(con el IDE de Arduino puedes saltarte este paso)</sub>

```bash
brew install arduino-cli
arduino-cli core install arduino:avr
arduino-cli lib install LiquidCrystal
```

**3 · Sube el programa a la placa**

```bash
arduino-cli board list          # apunta el puerto: /dev/cu.usbmodemXXXX
arduino-cli compile --fqbn arduino:avr:uno claude_permisos
arduino-cli upload  --fqbn arduino:avr:uno -p /dev/cu.usbmodemXXXX claude_permisos
```

✅ La pantalla muestra el bichito, `CLAUDE CODE` y `> esperando`.

<details>
<summary>Con el IDE de Arduino</summary>

Abre `claude_permisos/claude_permisos.ino`, elige la placa **Arduino Uno** y su puerto, y pulsa **Subir**.
</details>

**4 · Arranca el puente** y deja la terminal abierta

```bash
python3 puente.py
```

✅ Dice `Arduino lista.` y `Escuchando en ...`

<details>
<summary>¿Por qué hace falta un puente?</summary>

Cada vez que se abre el puerto USB, la Arduino se reinicia. El puente lo abre una sola vez, lo mantiene abierto y recibe las peticiones por un socket local (`~/.claude-permisos.sock`). Si tienes varias placas, indícale cuál: `python3 puente.py /dev/cu.usbmodemXXXX`.
</details>

**5 · Abre Claude Code en esta carpeta** y pídele algo como *"ejecuta `echo hola`"*

✅ La pantalla muestra `? Bash` con el comando deslizándose. **Pulsa A** antes de 25 s y se ejecuta sin preguntarte.

<details>
<summary>Usarlo en otro proyecto</summary>

El hook se activa con `.claude/settings.json`. Copia este bloque en el `.claude/settings.json` del otro proyecto y cambia la ruta por la ruta completa a `hook_permiso.py`:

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
</details>

<br>

## 🧠 Cómo funciona

```mermaid
sequenceDiagram
    autonumber
    participant C as 🤖 Claude Code
    participant H as hook_permiso.py
    participant P as puente.py
    participant A as 🔘 Arduino
    C->>H: Voy a ejecutar Bash "echo hola"
    H->>P: {"tool": "Bash", "detail": "echo hola"}
    P->>A: RBash|echo hola
    Note over A: La pantalla muestra la petición
    alt Pulsas A
        A-->>P: A
        P-->>H: allow
        H-->>C: permissionDecision: allow
        Note over C: Se ejecuta sin preguntar
    else Nadie pulsa en 25 s
        P->>A: C (la pantalla pone "Sin respuesta")
        P-->>H: timeout
        H-->>C: (sin decisión)
        Note over C: Pregunta en el ordenador, como siempre
    end
```

### 🔒 Seguridad

- **Nunca acepta por su cuenta.** Solo hay `allow` si alguien pulsa el botón. Si el puente está parado, la Arduino desconectada o algo falla, el hook no decide nada.
- El socket solo lo puede usar tu usuario (permisos `600`).
- Cada llamada queda apuntada en `~/.claude-permisos-hook.log`.

<br>

## 🛠 Problemas frecuentes

| Síntoma | Solución |
|---|---|
| La pantalla no se enciende | Revisa los pines 15 y 16 y los cables a + y − |
| Se enciende pero no hay texto | Contraste: revisa la resistencia del pin 3 o pon un potenciómetro |
| Solo una fila de cuadrados | El programa no ha llegado: repite el paso 3 y revisa RS (4) y E (6) |
| Letras raras | Los cables D4–D7 están cruzados |
| El botón no hace nada o acepta solo | Dos patas en la misma columna: gira el botón 90° |
| `No encuentro ninguna Arduino` | Cable USB solo de carga, o la placa está en otro puerto |
| Claude Code no muestra nada en la pantalla | Mira `~/.claude-permisos-hook.log`: vacío = Claude Code no llama al hook (¿lo abriste en esta carpeta?) |

<br>

## 📁 Archivos

```
.
├── claude_permisos/
│   └── claude_permisos.ino   programa de la Arduino: pantalla, animación y botón
├── puente.py                 mantiene el USB abierto y atiende las peticiones
├── hook_permiso.py           hook de Claude Code (PreToolUse y PermissionRequest)
├── .claude/settings.json     activa el hook en esta carpeta
└── docs/                     foto y esquemas
```

<br>

<div align="center">

Hecho para aprender Arduino enseñando Claude Code en directo · [Licencia MIT](LICENSE)

</div>
