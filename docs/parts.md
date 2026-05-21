# Parts list

Total parts cost is roughly **$25–35 USD** if you don't already have the
microcontroller, plus filament for the 3D-printed enclosure.

## Bill of materials

| # | Part | Qty | Source | Notes |
|---|------|-----|--------|-------|
| 1 | Adafruit QT Py RP2040 | 1 | [Adafruit #4900](https://www.adafruit.com/product/4900) | The microcontroller. USB-C, runs CircuitPython. Solder headers on. |
| 2 | Adafruit 5V Mini Push-Pull Solenoid | 1 | [Adafruit #2776](https://www.adafruit.com/product/2776) | The actuator. 3 mm throw, ~80 g push force, returns via internal spring. |
| 3 | IRLB8721 logic-level N-channel MOSFET | 1 | [Adafruit #355](https://www.adafruit.com/product/355) or any electronics supplier | Drives the solenoid. Must be *logic-level* — a standard IRF540 will not switch fully on at 3.3 V. |
| 4 | 1N5819 Schottky diode | 1 | DigiKey / Mouser / any | Flyback protection across the solenoid coil. |
| 5 | 1000 µF electrolytic capacitor, 10 V+ | 1 | DigiKey / Mouser | Bulk decoupling for the solenoid inrush current. Polarized — observe orientation. |
| 6 | 0.1 µF (100 nF) ceramic capacitor | 1 | DigiKey / Mouser | High-frequency decoupling. Non-polarized. |
| 7 | Adafruit Perma-Proto Half-Sized PCB | 1 | [Adafruit #1609](https://www.adafruit.com/product/1609) | Final soldered board. Has the same layout as a standard half-size breadboard, so the breadboard prototype translates 1:1. Can be cut down with a hacksaw or Dremel to fit the enclosure. |
| 8 | Header pins, male, 0.1" pitch | 1 strip | included with QT Py | For mounting the QT Py to the Perma-Proto. |
| 9 | Solid-core hookup wire, 22 AWG | a few feet | any | Jumpers on the breadboard and Perma-Proto. |
| 10 | USB-C cable | 1 | any | Data + power to the QT Py. Must be a *data* cable, not charge-only. |
| 11 | Steel wire, ~0.8 mm (20 AWG music wire or similar) | ~6 in | hobby store | Springy "legs" that mount the Claude figure to the solenoid plunger and let the 3 mm throw translate into visible head motion. |
| 12 | 3D printer filament | ~50 g | any | PLA is fine for all parts. Black for the mountain, Anthropic-orange-ish for the Claude figure. |

## Solenoid spec details (Adafruit #2776)

The solenoid is the part the design is most sensitive to — if you substitute,
verify the new part matches these characteristics or expect to retune:

| Spec | Value |
|------|-------|
| Drive voltage | 5 V DC |
| Coil resistance | 4.5 Ω |
| Steady-state current | ~1.1 A (at 5 V into 4.5 Ω) |
| Inrush current | ~1 A (rises over a few ms as the field collapses on release) |
| Stroke | 3 mm |
| Force | ~80 g push |
| Mass | 12.6 g |
| Body | 12 × 11 mm |
| Mounting holes | 2× Ø1.5 mm, spaced 6 × 10 mm |
| Wire leads | bare-tinned, ~12 cm, no polarity (DC solenoid) |

> The QT Py is powered from USB-C, which can supply up to 1.5 A at 5 V on a
> typical host. The bulk cap (C1) is there to ride out the brief current
> spike when the solenoid energizes, so the QT Py's 3.3 V regulator stays
> happy.

## MOSFET pinout (IRLB8721, TO-220, label facing you)

```
   ┌──────┐
   │      │
   │ TAB  │  (tab is internally tied to Drain)
   │      │
   └──┬─┬─┬──┘
      │ │ │
      G D S
      1 2 3
```

- **Gate (1)** → QT Py A0
- **Drain (2)** → Solenoid (–) lead
- **Source (3)** → GND rail

## What you don't need

- **A gate resistor** — the QT Py's A0 pin can charge the IRLB8721 gate
  capacitance directly at the speeds we use here. A 100–470 Ω in series with
  the gate is fine if you have one handy, but it's not required for the
  circuit to work.
- **A pull-down resistor on the gate** — also optional. Adds noise immunity
  but the build worked reliably without it.
- **A separate 5 V supply** — USB-C provides enough current. If you swap to
  a beefier solenoid you may need to revisit this.

See [wiring.md](./wiring.md) for how everything connects.
