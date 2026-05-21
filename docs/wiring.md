# Wiring

This document describes the circuit in three independent forms, so you can
cross-check before plugging anything in:

1. A schematic (Mermaid — renders inline on GitHub).
2. A connection table — every wire enumerated.
3. A breadboard / Perma-Proto layout.

## 1. Schematic

```mermaid
flowchart LR
    USB([USB-C 5V<br/>from QT Py])
    GND([GND])
    A0([QT Py A0])

    C1[/C1<br/>1000µF<br/>electrolytic/]
    C2[/C2<br/>0.1µF<br/>ceramic/]
    D1[/D1: 1N5819<br/>band toward +5V/]
    SOL[/L1: Solenoid<br/>Adafruit #2776<br/>5V mini push-pull/]
    Q1[/Q1: IRLB8721<br/>logic-level<br/>N-MOSFET/]

    USB -- +5V rail --> C1
    USB -- +5V rail --> C2
    USB -- +5V rail --> D1
    USB -- +5V rail --> SOL

    SOL -- Sol– lead --> Q1
    D1  -- diode anode --> Q1

    A0 -- gate --> Q1
    Q1 -- source --> GND
    C1 -- C1 negative --> GND
    C2 -- second leg --> GND
```

**Key topology points:**

- D1 is in **parallel with the solenoid coil** (not in series). Cathode (the
  banded end) goes to **+5 V**, anode goes to the MOSFET drain / solenoid (–)
  lead. When the gate switches off, the inductor's collapsing field drives
  current up through the diode back to +5 V instead of spiking and frying the
  MOSFET.
- C1 (bulk) and C2 (HF) are both **across +5 V to GND**, near the MOSFET.
  C1 rides out the solenoid current spike; C2 kills high-frequency noise.
- The MOSFET is in a **low-side configuration**: solenoid sits on +5 V, MOSFET
  switches its ground path on and off.

## 2. Connection table

Every connection in the circuit. If you build from this table and the schematic
matches, you're done.

| # | Node A | Node B | Component / wire | Polarity / notes |
|---|--------|--------|------------------|------------------|
| 1 | QT Py `5V` pin | +5V rail | jumper | — |
| 2 | QT Py `GND` pin | GND rail | jumper | — |
| 3 | QT Py `A0` pin | Q1 gate (leg 1) | jumper | logic signal |
| 4 | Q1 source (leg 3) | GND rail | jumper | — |
| 5 | Q1 drain (leg 2) | Solenoid (–) lead | jumper | — |
| 6 | Solenoid (+) lead | +5V rail | jumper | solenoid has no polarity; "+" is just whichever lead you tie to +5V |
| 7 | D1 cathode (banded end) | +5V rail | flyback diode | **band toward +5V** |
| 8 | D1 anode | Solenoid (–) / Q1 drain node | flyback diode | parallel with the coil |
| 9 | C1 (+) | +5V rail | bulk cap | **polarized** — long lead / unmarked side is + |
| 10 | C1 (–) | GND rail | bulk cap | **polarized** — short lead / striped side is – |
| 11 | C2 leg 1 | +5V rail | ceramic cap | no polarity |
| 12 | C2 leg 2 | GND rail | ceramic cap | no polarity |

## 3. Breadboard / Perma-Proto layout

The final build sits on an Adafruit Perma-Proto Half-Sized PCB ([#1609][1609]),
which has the same hole layout as a standard half-size breadboard, so the
breadboard prototype translates 1:1. The layout below works for both.

[1609]: https://www.adafruit.com/product/1609

### Placement strategy

Think in **nodes** (electrical groups), not specific holes. There are exactly
five distinct nodes in this circuit:

| Node | Reaches |
|------|---------|
| **+5V** | top + power rail |
| **GND** | bottom – power rail |
| **GATE** | one short jumper out of QT Py A0; goes to Q1's gate pin |
| **DRAIN** | Q1's drain pin; also where the solenoid (–) lead and D1's anode meet |
| **SOURCE** | Q1's source pin; jumpered to GND rail (so SOURCE = GND once wired) |

### Step-by-step layout

```
Half-size breadboard, USB-C pointing UP, looking at it from above.

    + rail ●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●  (+5V)
    – rail ●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●  (GND)
              a  b  c  d  e         f  g  h  i  j
    Row  1   .  ●━━━━━━━━━━━━━━━━━━━━━━━━━━━━━●  .  .  ┐
    Row  2   .  ●                             ●  .  .  │  QT Py RP2040
    Row  3   .  ●     QT Py RP2040 #4900      ●  .  .  │  USB-C up
    Row  4   .  ●     left pins in col b      ●  .  .  │  spans rows 1–7
    Row  5   .  ●     right pins in col i     ●  .  .  │  (use silkscreen
    Row  6   .  ●                             ●  .  .  │   to find 5V,
    Row  7   .  ●━━━━━━━━━━━━━━━━━━━━━━━━━━━━━●  .  .  ┘   GND, A0)
    Row  8   .  .  .  .  .   .   .  .  .  .  .
    Row  9   .  .  .  .  .   .   .  .  .  .  .
    Row 10   .  .  .  .  .   .   .  .  .  .  .
    Row 11   .  .  .  .  .   .   .  .  .  .  .
    Row 12   .  .  .  .  .   .   .  .  .  .  .
    Row 13   .  .  [G] .  .  .   .  .  .  .  .   ← Q1 leg 1 (Gate) — GATE node = row 13 left
    Row 14   .  .  [D] .  .  .   .  .  .  .  .   ← Q1 leg 2 (Drain)
    Row 15   .  .  [S] .  .  .   .  .  .  .  .   ← Q1 leg 3 (Source)
    Row 16   .  .  .  .  .   .   .  .  .  .  .

    – rail ●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●  (GND)
    + rail ●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●●  (+5V)
```

> **Q1 orientation matters.** The IRLB8721 is a TO-220 package: three legs in
> a row at 0.1" pitch. If you push all three legs into adjacent columns of
> the *same row*, you will short gate, drain, and source together. Instead,
> bend the legs so they enter three *separate rows* of the *same column*
> (column c above). The leg order with the printed face of the TO-220
> toward you is: **gate–drain–source** (1, 2, 3).

### Components, node-by-node

| Component | Pin / lead | Node |
|-----------|------------|------|
| **QT Py 5V pin** | — | +5V (jumper from QT Py hole to top +rail) |
| **QT Py GND pin** | — | GND (jumper from QT Py hole to top –rail) |
| **QT Py A0 pin** | — | GATE (jumper from QT Py A0 hole to any hole in row 13 left) |
| **Q1 IRLB8721** | Gate (leg 1) | GATE (c13) |
| **Q1 IRLB8721** | Drain (leg 2) | DRAIN (c14) |
| **Q1 IRLB8721** | Source (leg 3) | SOURCE → GND (jumper c15 → bottom –rail) |
| **Solenoid (+) lead** | — | +5V (any +rail hole) |
| **Solenoid (–) lead** | — | DRAIN (any hole in row 14 left, e.g., a14 or e14) |
| **D1 1N5819** | Cathode (banded) | +5V (any +rail hole, or place D1 axially: cathode in row 11 left, anode in row 14 left, jumper row 11 → +rail) |
| **D1 1N5819** | Anode | DRAIN (any hole in row 14 left) |
| **C1 1000µF** | + lead (long lead / unmarked side) | +5V (top +rail) |
| **C1 1000µF** | – lead (short lead / striped side) | GND (top –rail) |
| **C2 0.1µF** | either leg | +5V |
| **C2 0.1µF** | other leg | GND |

> Holes labeled "top +rail" or "top –rail" can be any hole along that rail —
> the rail is one continuous node. Place C1 and C2 as close to Q1 as the
> holes allow, for best decoupling.
>
> The DRAIN node (row 14 left) is the rendezvous point where Q1's drain pin,
> the solenoid (–) lead, and D1's anode all meet. The five holes in row 14
> cols a–e are all electrically one node, so the order doesn't matter — just
> get all three leads landing somewhere in that strip.

### Cross-check before powering on

Walk this checklist with a multimeter in continuity mode, before plugging in
USB:

- [ ] +rail and –rail are **not** shorted.
- [ ] QT Py 5V pin is on the +rail.
- [ ] QT Py GND pin is on the –rail.
- [ ] QT Py A0 reaches the MOSFET gate.
- [ ] MOSFET source reaches the –rail.
- [ ] MOSFET drain reaches the solenoid (–) lead and the D1 anode.
- [ ] D1 cathode (banded end) reaches the +rail. **Reverse this and the
      diode will short the rail when you power up.**
- [ ] C1 long lead / unmarked side is on the +rail; striped side on –rail.

Once that's clean, plug in USB-C. The QT Py's onboard LED should breathe
normally. Open the CIRCUITPY serial port and send `B` — you should hear the
solenoid click.
