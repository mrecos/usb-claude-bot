# code.py
#
# Firmware for the USB Claude Bot.
#
# Target board: Adafruit QT Py RP2040 (#4900) running CircuitPython 10.x.
# Drop this file on the CIRCUITPY drive as `code.py` and CircuitPython will
# pick it up on next reboot.
#
# Function:
#   Listens on USB CDC serial for single-byte commands and drives a logic-level
#   N-channel MOSFET (IRLB8721) gate on pin A0 to actuate a 5V mini push-pull
#   solenoid (Adafruit #2776).
#
# Wire protocol (115200 baud, USB CDC):
#   B   single bounce          (PULSE_MS high then low)
#   J   jiggle                 (JIGGLE_COUNT rapid on/off pulses)
#   H   hold high              (auto-reverts after MAX_HIGH_HOLD_MS safety)
#   L   force low              (releases a held high)
#   ?   status query           (prints state + uptime in ms)
#   V   firmware version banner
#
# Safety / good-citizen behavior:
#   - COOLDOWN_MS gate prevents back-to-back actuations that could overheat the
#     solenoid coil.
#   - MAX_HIGH_HOLD_MS forces the gate low even if the host forgets, so the
#     solenoid can't be pinned on for more than ~2 seconds at a time.
#   - All commands are best-effort. The bot never blocks on the host.

import time
import board
import digitalio
import usb_cdc
import supervisor

# --- Tunables -----------------------------------------------------------------
GATE_PIN        = board.A0     # MOSFET gate
PULSE_MS        = 80           # single bounce pulse width
JIGGLE_COUNT    = 8            # number of pulses in a jiggle
JIGGLE_ON_MS    = 25           # on-time per jiggle pulse
JIGGLE_OFF_MS   = 25           # off-time between jiggle pulses
COOLDOWN_MS     = 200          # minimum gap between actuations
MAX_HIGH_HOLD_MS = 2000        # auto-revert for 'H' command
FIRMWARE_VERSION = "claude-bot 1.0"
# ------------------------------------------------------------------------------

gate = digitalio.DigitalInOut(GATE_PIN)
gate.direction = digitalio.Direction.OUTPUT
gate.value = False

# Prefer the data CDC channel if it's enabled; fall back to console otherwise.
serial = usb_cdc.data if usb_cdc.data is not None else usb_cdc.console

last_fire_ms = -COOLDOWN_MS
hold_started_ms = None

def now_ms():
    # supervisor.ticks_ms wraps at 2**29; that's fine for our short windows.
    return supervisor.ticks_ms()

def in_cooldown():
    return (now_ms() - last_fire_ms) < COOLDOWN_MS

def pulse(ms):
    """Drive gate high for `ms` milliseconds, then low. Blocking but short."""
    gate.value = True
    time.sleep(ms / 1000.0)
    gate.value = False

def bounce():
    global last_fire_ms
    if in_cooldown():
        return
    pulse(PULSE_MS)
    last_fire_ms = now_ms()

def jiggle():
    global last_fire_ms
    if in_cooldown():
        return
    for i in range(JIGGLE_COUNT):
        gate.value = True
        time.sleep(JIGGLE_ON_MS / 1000.0)
        gate.value = False
        if i < JIGGLE_COUNT - 1:
            time.sleep(JIGGLE_OFF_MS / 1000.0)
    last_fire_ms = now_ms()

def hold_high():
    global hold_started_ms
    gate.value = True
    hold_started_ms = now_ms()

def force_low():
    global hold_started_ms
    gate.value = False
    hold_started_ms = None

def maybe_release_hold():
    """Safety: if H was sent, force low after MAX_HIGH_HOLD_MS regardless."""
    global hold_started_ms
    if hold_started_ms is None:
        return
    if (now_ms() - hold_started_ms) >= MAX_HIGH_HOLD_MS:
        gate.value = False
        hold_started_ms = None

def write(line):
    if serial is not None:
        try:
            serial.write((line + "\r\n").encode("ascii"))
        except Exception:
            pass

# Boot banner
write(FIRMWARE_VERSION + " ready")

while True:
    maybe_release_hold()

    if serial is None or serial.in_waiting == 0:
        time.sleep(0.005)  # 5ms idle slice
        continue

    raw = serial.read(1)
    if not raw:
        continue

    cmd = raw.decode("ascii", "ignore").upper()

    if cmd == "B":
        bounce()
    elif cmd == "J":
        jiggle()
    elif cmd == "H":
        hold_high()
    elif cmd == "L":
        force_low()
    elif cmd == "?":
        state = "HIGH" if gate.value else "LOW"
        write("state={} uptime_ms={} cooldown_left_ms={}".format(
            state,
            now_ms(),
            max(0, COOLDOWN_MS - (now_ms() - last_fire_ms)),
        ))
    elif cmd == "V":
        write(FIRMWARE_VERSION)
    # anything else: silently ignore
