# Build guide

The build is staged into seven phases. The point of staging is to keep the
debug surface small at each step — if something doesn't work, you only have
one new thing in the system.

If you're in a hurry: phases 0–3 are the electronics bring-up, phase 6 is the
host-side hook, and phases 4–5 are the soldering/enclosure work that takes
the working breadboard build to a finished desk object.

## Phase 0 — Install CircuitPython

1. Plug the QT Py RP2040 into your computer via USB-C.
2. Press the BOOT button while plugging in (or double-tap RESET) — a `RPI-RP2`
   drive should mount.
3. Download the latest CircuitPython 10.x `.uf2` for the QT Py RP2040 from
   <https://circuitpython.org/board/adafruit_qtpy_rp2040/>.
4. Drag the `.uf2` onto the `RPI-RP2` drive. The board reboots and a
   `CIRCUITPY` drive appears.

## Phase 1 — Blink test (optional but worth it)

Drop a one-liner `code.py` on `CIRCUITPY` that blinks the onboard NeoPixel.
This proves the USB serial pipe and CircuitPython runtime are alive.

```python
import time, board, neopixel
np = neopixel.NeoPixel(board.NEOPIXEL, 1)
while True:
    np[0] = (50, 0, 0); time.sleep(0.5)
    np[0] = (0, 0, 0); time.sleep(0.5)
```

## Phase 2 — MOSFET + LED dummy load

Before you wire up the solenoid, prove the gate-drive circuit with an LED in
place of the solenoid coil. Same circuit topology, just a different load.

- Build the circuit per [wiring.md](./wiring.md), but **substitute an LED +
  330 Ω resistor in series** in place of the solenoid. The LED's anode goes
  to where the solenoid's + lead would have gone (+5V rail), and the resistor
  + LED cathode end goes to the MOSFET drain.
- **Do not** install the flyback diode in series with this LED — keep it in
  the parallel position it'd be in for the solenoid (it just won't conduct
  with a resistive load).
- Load the real `firmware/code.py` onto `CIRCUITPY`.
- Open the serial console (e.g., `screen /dev/tty.usbmodem* 115200`) and send
  `B`, `J`, `H`, `L`. The LED should bounce / jiggle / hold / release.

**Common gotchas at this phase (lessons learned the hard way):**

- The QT Py must actually be soldered into its headers — friction-fit alone
  loses connections.
- Cheap bulk-pack LEDs have a ~50% dud rate. If nothing lights, swap the LED
  before chasing wiring.
- 330 **kΩ** and 330 **Ω** look identical to humans but differ by 1000×.
  Verify with a multimeter, not by reading the color band.

## Phase 3 — Real solenoid

Once the LED phase is solid:

1. **Power off.** Always re-wire with USB unplugged.
2. Remove the LED and the 330 Ω series resistor. The solenoid coil itself
   (4.5 Ω) becomes the load.
3. Connect the solenoid's two leads where the LED used to be:
   - One lead → +5V rail (this is now "solenoid +")
   - Other lead → MOSFET drain (this is now "solenoid –")
   (The solenoid is DC and has no polarity, so it doesn't matter which lead
   you call which.)
4. **Confirm the 1N5819 diode is in parallel with the solenoid, banded end
   toward +5V.** This is the most critical wiring detail in the whole build.
   Reverse the diode and you'll short the rail when you energize the coil.
5. Confirm C1 (1000 µF) is installed across +5V to GND, with correct polarity.
6. Plug in USB. Send `B`. You should hear the solenoid click crisply.

## Phase 4 — Transfer to Perma-Proto

The Adafruit Perma-Proto Half-Sized PCB (#1609) has the same row/rail layout
as a standard half-size breadboard, so the wiring translates 1:1.

- If your enclosure is tight, cut the Perma-Proto down with a hacksaw or
  Dremel cutting wheel. The board is FR4 fiberglass — wear eye protection and
  a dust mask, and cut outside or on a vacuum mat.
- Solder components in the same logical positions as the breadboard.
- Use header sockets for the QT Py so you can pop it out for re-flashing
  CircuitPython.
- Test with `B` / `J` over serial before closing the enclosure.

## Phase 5 — Enclosure and figure mount

See [3d-printing.md](./3d-printing.md) for the STL files, recommended print
settings, and the wire-leg figure-mount technique.

## Phase 6 — Stop hook

Install the host-side script and register it as a Claude Code Stop hook so
the bot bounces every time Claude finishes a turn.

```bash
# Install pyserial
pip3 install pyserial --break-system-packages
# or use a venv if you prefer

# Test manually first — the bot should bounce
python3 host/claude-bounce.py

# Test jiggle
python3 host/claude-bounce.py --jiggle
```

Then merge the `hooks` block from
[`host/settings.example.json`](../host/settings.example.json) into your
`~/.claude/settings.json`, replacing the path with the absolute path to your
local copy of `claude-bounce.py`.

**Verify:** restart Claude Code, ask it a trivial question (`2+2`). When the
assistant finishes its response, the bot should click.

**Known stumble:** if you've installed Claude Code multiple times (npm vs
curl-installer), your shell may be running an older binary. Run
`claude --version` and `which -a claude` to confirm you're on a recent
version. Older versions had a bug where any non-zero exit from a hook would
appear as `Interrupted` on every subsequent prompt.

## Phase 7 — Tune

Once it works end-to-end, you may want to tune for personality:

- **Quieter**: stick a tiny silicone or foam bumper on the plunger tip; put
  a foam strip between the solenoid bracket and the printed mount so the
  housing doesn't act as a soundboard.
- **Softer motion**: drop `PULSE_MS` in [`firmware/code.py`](../firmware/code.py)
  from 80 down to 60, 50, 40 — the plunger still moves but with less impact.
- **More jiggle**: bump `JIGGLE_COUNT` up; or `J` more often (the
  `--command` flag on `claude-bounce.py` lets you send `J` instead of `B`).
- **Bigger visible motion**: longer wire legs on the figure (see the
  3D-printing doc).
