# USB Claude Bot

A small 3D-printed Claude figure on a faceted mountain pedestal that
physically bounces when Claude Code finishes a turn. Single USB-C cable —
the same cable powers the microcontroller and carries the bounce signal from
the host.

![Finished build](media/finished-build.jpg)

A short demo video of it bouncing lives at [`media/bouncing-demo.mov`](media/bouncing-demo.mov).

## How it works

```
┌────────────────┐                ┌──────────────────────────┐
│ Claude Code    │                │ QT Py RP2040             │
│ on your Mac    │   USB-C        │ + CircuitPython          │
│                │ ──serial───►   │ + MOSFET                 │ ──drives──►  Solenoid ──flexes──►  Claude figure
│ Stop hook fires│   (115200      │ + flyback diode          │              (5V mini       (on springy
│ → 1 byte sent  │    baud)       │ + bulk + HF caps         │               push-pull)     wire legs)
└────────────────┘                └──────────────────────────┘
```

When the assistant finishes a turn, Claude Code's `Stop` hook runs
[`host/claude-bounce.py`](host/claude-bounce.py), which finds the QT Py by
USB VID/PID and sends a single `B` byte over CDC serial. The firmware on the
QT Py ([`firmware/code.py`](firmware/code.py)) reads the byte, pulses pin A0
high for 80 ms, the IRLB8721 MOSFET energizes the solenoid coil for that
window, and the plunger fires. Springy wire legs on the Claude figure turn
the 3 mm plunger throw into visible head motion.

## Quick start

1. **Print the four STL files** in [`/stl/`](stl/) — see
   [`docs/3d-printing.md`](docs/3d-printing.md) for settings and color
   suggestions.
2. **Source the parts** — full BOM in [`docs/parts.md`](docs/parts.md). Total
   is roughly $25–35 of electronics plus filament.
3. **Wire the circuit** — see [`docs/wiring.md`](docs/wiring.md) for the
   schematic, connection table, and breadboard layout.
4. **Flash the firmware** — drop [`firmware/code.py`](firmware/code.py) onto
   the QT Py's `CIRCUITPY` drive.
5. **Install the host hook** — see "Phase 6" in [`docs/build.md`](docs/build.md).

The full step-by-step build is in [`docs/build.md`](docs/build.md), including
the LED-dummy-load bring-up phase that catches most wiring mistakes before
you connect the real solenoid.

## What's in this repo

```
usb-claude-bot/
├── README.md                 ← you are here
├── LICENSE                   ← MIT (software)
├── LICENSE-HARDWARE.md       ← CC-BY-SA 4.0 (STLs, diagrams, docs, media)
├── docs/
│   ├── parts.md              ← BOM with links, MOSFET pinout, solenoid specs
│   ├── wiring.md             ← schematic + connection table + breadboard layout
│   ├── build.md              ← phased build guide with troubleshooting
│   └── 3d-printing.md        ← print settings, assembly, figure mounting
├── firmware/
│   └── code.py               ← CircuitPython firmware for the QT Py RP2040
├── host/
│   ├── claude-bounce.py      ← Mac/Linux Stop hook script (sends one byte over serial)
│   └── settings.example.json ← example fragment for ~/.claude/settings.json
├── stl/
│   ├── base.stl              ← pedestal base (houses electronics)
│   ├── top.stl               ← faceted mountain shell
│   ├── collar.stl            ← transition collar around the plunger
│   └── claude-mini.stl       ← the figure
└── media/
    ├── finished-build.jpg
    └── bouncing-demo.mov
```

## Why

Claude Code is a CLI tool, and a CLI tool is silent by default. A physical
"task complete" indicator on your desk is a much friendlier signal than
glancing back at the terminal — your peripheral vision can pick up the
bounce without you breaking focus on whatever you switched to while Claude
worked. (And it's fun.)

## Compatibility

- **Host:** macOS or Linux. The hook script uses `pyserial`. It exits 0 on
  every failure mode (bot unplugged, port busy, etc.) so it never breaks
  Claude Code.
- **Claude Code:** v2.1.x or newer. Older versions had a hook-related bug
  that misread non-zero exits as user interrupts.
- **Microcontroller:** anything that runs CircuitPython 10.x and presents
  itself as USB CDC, in principle — but the firmware uses `board.A0` and
  the VID/PID match in the host script assumes Adafruit hardware. Swapping
  to a different board means editing both ends.

## License

- **Software** (`/firmware`, `/host`): [MIT](./LICENSE)
- **Hardware** (`/stl`, `/docs`, `/media`, wiring diagrams):
  [CC-BY-SA 4.0](./LICENSE-HARDWARE.md)

## Acknowledgments

Built by Matt Harris. Reuses the housing concept and mechanical approach
from an earlier "coco snowflake" build, re-themed for Claude.

The bot itself was designed in collaboration with Claude Code (Claude
Sonnet 4.6) — it picked the parts, drew the wiring, debugged the dud LEDs
and the reversed Schottky, wrote the firmware, wrote the host script, and
wrote this README. Recursion noted.
