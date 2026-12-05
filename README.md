# claude-arduino

Aprueba lo que hace [Claude Code](https://docs.claude.com/en/docs/claude-code) con un **botón físico**.

Una Arduino Uno con una pantalla LCD 16x2 muestra cada comando que Claude quiere ejecutar. Si pulsas el botón A, se acepta. Si nadie pulsa en 25 segundos, Claude Code sigue como siempre y pregunta en el ordenador.

```
Claude Code ──► hook_permiso.py ──► puente.py ──USB──► Arduino + LCD
     ▲                                                     │
     └──────────────── "allow" ◄──────── botón A pulsado ◄─┘
```

<p align="center">
  <img src="docs/montaje.jpg" alt="Arduino Uno con una pantalla LCD azul que muestra CLAUDE CODE y > esperando, cableada en una protoboard con el botón A" width="420">
</p>

> **Estado: en pruebas.** La parte física ya funciona probada a mano: hook → puente → Arduino → botón → `allow`. Lo que falta confirmar es que Claude Code llame al hook en todas sus versiones; en la app de escritorio todavía no lo hemos visto pasar.

## Requisitos

### Material

| Cantidad | Pieza | Para qué |
|---|---|---|
| 1 | Arduino Uno R3 (o compatible) + cable USB | El cerebro: lee el botón y escribe en la pantalla |
| 1 | Pantalla LCD 1602A (controlador HD44780) | Muestra la petición. Es la del Arduino Starter Kit |
| 1 | Pulsador de 4 patas | El botón A, para aceptar |
| 1 | Resistencia de 220 Ω (rojo-rojo-marrón) | Limita la corriente de la luz de fondo |
| 1 | Resistencia de 1 kΩ (marrón-negro-rojo) | Fija el contraste. Vale también un potenciómetro de 10 kΩ |
| 1 | Protoboard | Para conectar sin soldar |
| ~16 | Cables macho-macho | Para las conexiones |

### Software

- **macOS** (es donde está probado; el puente busca la placa en `/dev/cu.usbmodem*`)
- **Python 3.9 o superior** (`python3 --version`). No hace falta instalar paquetes
- **[arduino-cli](https://arduino.github.io/arduino-cli/)** o el **IDE de Arduino**, para subir el programa a la placa
- **[Claude Code](https://docs.claude.com/en/docs/claude-code)**

## Paso a paso

### Parte 1: montaje

**1. Pon la pantalla en la protoboard.** Pincha sus 16 pines en una misma fila, de forma que cada pin quede en una columna distinta. En una protoboard, los 5 agujeros de cada columna están unidos por dentro, así que cada pin de la LCD tendrá sus propios agujeros libres al lado para enchufar cables.

**2. Lleva la corriente a los raíles.** Un cable del pin **5V** de la Arduino a la línea **+** de la protoboard, y otro de **GND** a la línea **−**. Esas líneas largas recorren toda la placa y sirven para dar corriente a todo lo demás.

**3. Alimenta la pantalla.**
- Pin 1 (VSS) → **−**
- Pin 2 (VDD) → **+**
- Pin 5 (RW) → **−** (la pantalla solo va a recibir datos, nunca enviarlos)

**4. Enciende la luz de fondo.**
- Pin 15 (A) → resistencia de **220 Ω** → **+**
- Pin 16 (K) → **−**

Al enchufar el USB, la pantalla debería iluminarse en azul.

**5. Ajusta el contraste.** Pin 3 (V0) → resistencia de **1 kΩ** → **−**. Sin esto la pantalla se ve encendida pero vacía, o con una fila de cuadrados llenos.

**6. Conecta los cables de datos.**

| Pin LCD | Nombre | Pin Arduino |
|---|---|---|
| 4 | RS | 12 |
| 6 | E | 11 |
| 11 | D4 | 5 |
| 12 | D5 | 4 |
| 13 | D6 | 3 |
| 14 | D7 | 2 |

Los pines 7 a 10 de la pantalla se quedan sin conectar: en modo de 4 bits no hacen falta.

**7. Coloca el botón A.** Pínchalo de forma que sus patas queden en columnas distintas (si dos patas comparten columna, el botón queda siempre "pulsado"). Una pata → **pin 7** de la Arduino; la pata del lado opuesto → **−**. No hace falta resistencia: el programa activa la que lleva la propia placa (`INPUT_PULLUP`).

Resumen de todas las conexiones:

| Pin LCD | Nombre | Va a |
|---|---|---|
| 1 | VSS | GND |
| 2 | VDD | 5V |
| 3 | V0 | 1 kΩ → GND |
| 4 | RS | pin 12 |
| 5 | RW | GND |
| 6 | E | pin 11 |
| 11–14 | D4–D7 | pines 5, 4, 3, 2 |
| 15 | A | 220 Ω → 5V |
| 16 | K | GND |
| — | Botón A | pin 7 y GND |

### Parte 2: software

**8. Descarga el proyecto.**

```bash
git clone https://github.com/adnanbkz/Arduino-claude-connection.git
cd Arduino-claude-connection
```

**9. Instala arduino-cli y el soporte para la Uno** (si usas el IDE de Arduino, sáltate este paso).

```bash
brew install arduino-cli
arduino-cli core install arduino:avr
arduino-cli lib install LiquidCrystal
```

**10. Sube el programa a la Arduino.** Conéctala por USB y busca su puerto:

```bash
arduino-cli board list
```

Te saldrá algo como `/dev/cu.usbmodem1301`. Úsalo en lugar de `XXXX`:

```bash
arduino-cli compile --fqbn arduino:avr:uno claude_permisos
arduino-cli upload  --fqbn arduino:avr:uno -p /dev/cu.usbmodemXXXX claude_permisos
```

Con el IDE de Arduino: abre `claude_permisos/claude_permisos.ino`, elige la placa **Arduino Uno** y su puerto, y pulsa **Subir**.

La pantalla debería mostrar el bichito, `CLAUDE CODE` y `> esperando`, como en la foto.

**11. Arranca el puente** en una terminal y déjalo abierto:

```bash
python3 puente.py
```

Tiene que decir `Arduino lista.` y `Escuchando en ...`. Si tienes más de una placa conectada, indícale cuál: `python3 puente.py /dev/cu.usbmodemXXXX`.

¿Por qué hace falta? Cada vez que se abre el puerto USB, la Arduino se reinicia. El puente lo abre una sola vez, lo mantiene abierto y atiende las peticiones por un socket local (`~/.claude-permisos.sock`).

**12. Abre Claude Code en la carpeta del proyecto.** El archivo `.claude/settings.json` ya activa el hook:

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

Para usarlo en otro proyecto, copia este bloque en el `.claude/settings.json` de ese proyecto y pon la ruta completa a `hook_permiso.py`.

**13. Pruébalo.** Pídele a Claude Code algo como *"ejecuta `echo hola`"*. La pantalla mostrará `? Bash` y el comando deslizándose. Pulsa **A** antes de 25 segundos y se ejecutará sin preguntarte en el ordenador.

Si no aparece nada en la pantalla, mira `~/.claude-permisos-hook.log`: si está vacío, Claude Code no está llamando al hook (revisa que abriste Claude Code en esta carpeta); si tiene líneas, el problema está en el puente o en la Arduino.

### Problemas frecuentes

| Qué pasa | Qué mirar |
|---|---|
| La pantalla no se enciende | Pines 15 y 16, y los cables a + y − |
| Se enciende pero no hay texto | El contraste: resistencia del pin 3, o pon un potenciómetro |
| Una fila de cuadrados llenos | El programa no ha llegado: repite el paso 10, y revisa RS y E |
| Letras raras | Los cables D4–D7 están cruzados |
| El botón no hace nada, o acepta solo | Dos patas del botón en la misma columna; gíralo 90° |
| `No encuentro ninguna Arduino` | Cable USB de solo carga, o la placa está en otro puerto |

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
