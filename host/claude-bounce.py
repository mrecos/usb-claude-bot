#!/usr/bin/env python3
"""
Claude bot stop hook.

Sends a single command byte to the QT Py RP2040 over its USB CDC serial port.
Triggered by Claude Code's Stop hook when the assistant finishes a turn.

Behavior:
  - Finds the bot by USB VID/PID (Adafruit QT Py RP2040 running CircuitPython).
  - Sends one byte (default 'B' = single bounce). 'J' for jiggle, etc.
  - Exits 0 on success AND on every recoverable failure mode (bot unplugged,
    port busy, etc.) so the hook never breaks Claude Code.

Install:
  pip3 install pyserial --break-system-packages
  (or use a venv)

Test manually:
  python3 claude-bounce.py
  python3 claude-bounce.py --jiggle
  python3 claude-bounce.py --command H   # debug: hold high (auto-reverts after 2s)
"""

import argparse
import sys

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    # pyserial not installed — fail silently so the hook doesn't break Claude Code
    sys.exit(0)

# Adafruit QT Py RP2040 running CircuitPython
QT_PY_VID = 0x239A   # Adafruit
QT_PY_PID = 0x80F7   # QT Py RP2040 CDC

# Fallback: match any Adafruit board if the PID happens to differ.
ADAFRUIT_VID = 0x239A


def find_bot_port():
    """Locate the QT Py's serial port. Returns device path or None."""
    candidates = list(serial.tools.list_ports.comports())

    # Prefer exact VID+PID match
    for p in candidates:
        if p.vid == QT_PY_VID and p.pid == QT_PY_PID:
            return p.device

    # Fall back to any Adafruit device with "QT Py" in the description
    for p in candidates:
        desc = (p.description or "") + " " + (p.product or "")
        if p.vid == ADAFRUIT_VID and "QT Py" in desc:
            return p.device

    # Last-resort fallback: any Adafruit device
    for p in candidates:
        if p.vid == ADAFRUIT_VID:
            return p.device

    return None


def send_command(byte_cmd):
    """Open the bot's port, write one byte, close. Best-effort, never raises."""
    port = find_bot_port()
    if port is None:
        return  # bot unplugged — silently no-op

    try:
        with serial.Serial(
            port,
            baudrate=115200,
            timeout=0.1,
            write_timeout=0.5,
        ) as s:
            s.write(byte_cmd)
            s.flush()
    except (serial.SerialException, OSError):
        # Port busy (e.g. screen is open), permission denied, or device gone.
        # Don't fail the hook over it.
        return


def main():
    ap = argparse.ArgumentParser(description="Bounce the Claude bot.")
    ap.add_argument(
        "--command",
        default="B",
        help="Single-character command to send (default: B). "
             "B=bounce, J=jiggle, H=hold high (auto-reverts), L=low.",
    )
    ap.add_argument(
        "--jiggle", action="store_true", help="Shorthand for --command J.",
    )
    args = ap.parse_args()

    cmd = "J" if args.jiggle else args.command
    if len(cmd) != 1:
        # Hook should not crash on bad config
        sys.exit(0)

    send_command(cmd.encode("ascii"))
    sys.exit(0)


if __name__ == "__main__":
    main()
