<div align="center">

# 🔘 Arduino × Claude Code

**Approve what Claude Code does by pressing a real button.**

An LCD screen shows every command Claude wants to run.<br>
Press button A and it runs. Don't press it and Claude Code asks you as usual.

[![Arduino Uno](https://img.shields.io/badge/Arduino-Uno_R3-00878F?logo=arduino&logoColor=white)](https://docs.arduino.cc/hardware/uno-rev3/)
[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Claude Code](https://img.shields.io/badge/Claude_Code-hook-D97757?logo=claude&logoColor=white)](https://docs.claude.com/en/docs/claude-code)
[![MIT License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**English** · [Español](README.md)

<img src="docs/montaje.jpg" alt="Arduino Uno with a blue LCD showing CLAUDE CODE and > esperando, wired on a breadboard next to button A" width="380">

[What it does](#-what-it-does) · [Parts](#-parts) · [Wiring](#-wiring) · [Software](#-software) · [How it works](#-how-it-works) · [Troubleshooting](#-troubleshooting)

</div>

> [!NOTE]
> **Tested and working** on macOS: Claude Code calls the hook, the screen shows the command, and pressing A runs it without asking.

<br>

## ✨ What it does

<p align="center">
  <img src="docs/screens.svg" alt="Three LCD screens: idle showing CLAUDE CODE, a Bash request with its command, and Aceptado after pressing A" width="100%">
</p>

| | |
|---|---|
| 👀 **See what's about to happen** | Every `Bash`, `Write` or `Edit` shows up on the screen before it runs |
| 👆 **Decide with your hand** | A physical button to approve; great for live demos |
| 🛟 **Never approves on its own** | If nobody presses within 25 s, Claude Code falls back to its normal prompt |
| 📦 **No dependencies** | Only Python's standard library and the `LiquidCrystal` library |

The firmware's on-screen text is in Spanish: `esperando` = waiting, `A = aceptar` = A = accept, `Aceptado` = accepted, `Sin respuesta` = no answer.

<br>

## 🧰 Parts

| | Part | What it's for |
|:-:|---|---|
| 1 | **Arduino Uno R3** + USB cable | Reads the button and writes to the screen |
| 1 | **LCD 1602A** (HD44780) | Shows the request. Comes in the Arduino Starter Kit |
| 1 | 4-leg **push button** | Button A |
| 1 | **220 Ω resistor** · 🔴🔴🟤 | Protects the backlight |
| 1 | **1 kΩ resistor** · 🟤⚫🔴 | Sets the contrast (or a 10 kΩ potentiometer) |
| 1 | **Breadboard** + ~16 wires | To connect everything without soldering |

**On your computer:** macOS · Python 3.9+ · [arduino-cli](https://arduino.github.io/arduino-cli/) or the Arduino IDE · [Claude Code](https://docs.claude.com/en/docs/claude-code)

<br>

## 🔌 Wiring

<p align="center">
  <img src="docs/wiring.svg" alt="Diagram: each LCD pin connected to its Arduino pin, with the 1 kΩ resistor on contrast, the 220 Ω resistor on the backlight, and the button between pin 7 and GND" width="100%">
</p>

> [!TIP]
> On a breadboard, the holes in **each column are connected inside**, and the two long rails on the edges (**+** and **−**) run along the whole board. That's why every screen pin needs its own column.

<table>
<tr><th>Step</th><th>What to do</th><th>✅ How to tell it's right</th></tr>
<tr><td align="center"><b>1</b></td><td>Push the LCD into the breadboard, each pin in a different column</td><td>All 16 pins go in straight, none bent</td></tr>
<tr><td align="center"><b>2</b></td><td>Arduino <b>5V</b> → <b>+</b> rail · Arduino <b>GND</b> → <b>−</b> rail</td><td>—</td></tr>
<tr><td align="center"><b>3</b></td><td>LCD <b>1</b> → − · LCD <b>2</b> → + · LCD <b>5</b> → −</td><td>—</td></tr>
<tr><td align="center"><b>4</b></td><td>LCD <b>15</b> → <b>220 Ω</b> resistor → + · LCD <b>16</b> → −</td><td>When you plug in USB, the screen lights up blue</td></tr>
<tr><td align="center"><b>5</b></td><td>LCD <b>3</b> → <b>1 kΩ</b> resistor → −</td><td>A row of little boxes appears</td></tr>
<tr><td align="center"><b>6</b></td><td>Data: LCD <b>4</b>→12 · <b>6</b>→11 · <b>11</b>→5 · <b>12</b>→4 · <b>13</b>→3 · <b>14</b>→2</td><td>Pins 7–10 stay unconnected</td></tr>
<tr><td align="center"><b>7</b></td><td>Button with its legs in different columns: one → <b>pin 7</b>, the opposite one → −</td><td>No resistor needed (<code>INPUT_PULLUP</code>)</td></tr>
</table>

<br>

## 💻 Software

**1 · Get the project**

```bash
git clone https://github.com/adnanbkz/Arduino-claude-connection.git
cd Arduino-claude-connection
```

**2 · Set up arduino-cli** <sub>(skip this if you use the Arduino IDE)</sub>

```bash
brew install arduino-cli
arduino-cli core install arduino:avr
arduino-cli lib install LiquidCrystal
```

**3 · Upload the program to the board**

```bash
arduino-cli board list          # note the port: /dev/cu.usbmodemXXXX
arduino-cli compile --fqbn arduino:avr:uno claude_permisos
arduino-cli upload  --fqbn arduino:avr:uno -p /dev/cu.usbmodemXXXX claude_permisos
```

✅ The screen shows the critter, `CLAUDE CODE` and `> esperando`.

<details>
<summary>With the Arduino IDE</summary>

Open `claude_permisos/claude_permisos.ino`, choose the **Arduino Uno** board and its port, and click **Upload**.
</details>

**4 · Start the bridge** and leave the terminal open

```bash
python3 puente.py
```

✅ It prints `Arduino lista.` and `Escuchando en ...`

<details>
<summary>Why is a bridge needed?</summary>

Every time the USB port is opened, the Arduino restarts. The bridge opens it once, keeps it open and receives requests over a local socket (`~/.claude-permisos.sock`). If you have several boards, tell it which one: `python3 puente.py /dev/cu.usbmodemXXXX`.
</details>

**5 · Open Claude Code in this folder** and ask it something like *"run `echo hello`"*

✅ The screen shows `? Bash` with the command scrolling. **Press A** within 25 s and it runs without asking you.

<details>
<summary>Use it in another project</summary>

The hook is enabled by `.claude/settings.json`. Copy this block into the other project's `.claude/settings.json` and replace the path with the full path to `hook_permiso.py`:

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

## 🧠 How it works

```mermaid
sequenceDiagram
    autonumber
    participant C as 🤖 Claude Code
    participant H as hook_permiso.py
    participant P as puente.py
    participant A as 🔘 Arduino
    C->>H: About to run Bash "echo hello"
    H->>P: {"tool": "Bash", "detail": "echo hello"}
    P->>A: RBash|echo hello
    Note over A: The screen shows the request
    alt You press A
        A-->>P: A
        P-->>H: allow
        H-->>C: permissionDecision: allow
        Note over C: Runs without asking
    else Nobody presses within 25 s
        P->>A: C (the screen shows "Sin respuesta")
        P-->>H: timeout
        H-->>C: (no decision)
        Note over C: Asks on the computer, as usual
    end
```

### 🔒 Safety

- **It never approves on its own.** You only get `allow` if someone presses the button. If the bridge is stopped, the Arduino is unplugged or anything fails, the hook makes no decision.
- Only your user can use the socket (permissions `600`).
- Every call is logged to `~/.claude-permisos-hook.log`.

<br>

## 🛠 Troubleshooting

| Symptom | Fix |
|---|---|
| The screen doesn't light up | Check pins 15 and 16 and the wires to + and − |
| It lights up but shows no text | Contrast: check the resistor on pin 3 or use a potentiometer |
| Only a row of boxes | The program didn't upload: repeat step 3 and check RS (4) and E (6) |
| Garbled characters | Wires D4–D7 are swapped |
| The button does nothing, or approves by itself | Two legs in the same column: rotate the button 90° |
| `No encuentro ninguna Arduino` | Charge-only USB cable, or the board is on another port |
| Claude Code shows nothing on the screen | Check `~/.claude-permisos-hook.log`: empty = Claude Code isn't calling the hook (did you open it in this folder?) |

<br>

## 📁 Files

```
.
├── claude_permisos/
│   └── claude_permisos.ino   Arduino program: screen, animation and button
├── puente.py                 keeps the USB port open and handles requests
├── hook_permiso.py           Claude Code hook (PreToolUse and PermissionRequest)
├── .claude/settings.json     enables the hook in this folder
└── docs/                     photo and diagrams
```

<br>

<div align="center">

Made to learn Arduino while demoing Claude Code live · [MIT License](LICENSE)

</div>
