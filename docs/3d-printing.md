# 3D printing

Four STL files in [`/stl/`](../stl/) make up the physical build:

| File | What it is |
|------|------------|
| `base.stl` | The bottom of the mountain pedestal. Houses the Perma-Proto board, the QT Py, and the USB-C cable strain relief. |
| `top.stl` | The faceted mountain shell. Snaps / slots onto the base, hides the electronics, and has a hole on top for the solenoid plunger and figure mount. |
| `collar.stl` | The transition piece around the solenoid plunger where it exits the top of the mountain. Hides the mechanism and keeps debris out. |
| `claude-mini.stl` | The Claude figure that sits on top. Mounts on springy wire legs anchored to the solenoid plunger. |

## Recommended print settings

These are starting points — tune for your printer.

| Setting | Value | Notes |
|---------|-------|-------|
| Material | PLA | PETG also fine; ABS overkill |
| Layer height | 0.2 mm | 0.16 mm if you want the facets crisper |
| Walls | 3 perimeters | Mountain shell takes mechanical stress from snap-fit |
| Top/bottom layers | 4 | |
| Infill | 15% gyroid | Light, stiff enough |
| Supports | Yes, on `top.stl` only | The mountain has overhangs above 50° |
| Build plate adhesion | Brim if needed | The base has a small footprint |

## Color suggestions

| Part | Color | Why |
|------|-------|-----|
| `base.stl` + `top.stl` + `collar.stl` | Black | Hides the electronics behind it; the faceted geometry reads better in a dark color |
| `claude-mini.stl` | Anthropic-orange (≈ #D97757) | Matches the brand color and makes the sprite pop against the black mountain |

## Mounting the Claude figure

The 3 mm solenoid plunger throw, applied directly to the figure, is too
subtle to read across a room. The build pictured uses **springy wire legs**
to amplify the motion:

1. Cut two ~3–4 cm lengths of 0.8 mm steel music wire.
2. Anchor one end of each wire to the top of the solenoid plunger (super-glue
   or a tiny clamp).
3. Press the other end of each wire into two small holes on the underside of
   `claude-mini.stl`. (If your slicer fills these in, drill them out with a
   1 mm bit.)
4. The wires let the figure ride above the plunger like a mass on a spring —
   each 3 mm pulse becomes a several-millimeter visible bounce at the head,
   with a satisfying decay.

If you want bigger motion still, lengthen the wires; if you want less wobble,
shorten them or use thicker (1.0 mm) wire.

## Assembling the housing

1. Solder up the Perma-Proto per [wiring.md](./wiring.md).
2. Trim the Perma-Proto if needed to fit inside `base.stl` (a hacksaw or
   Dremel through FR4 is fine; wear a dust mask).
3. Mount the solenoid into the top of the mountain so its plunger pokes
   through the hole, then thread `collar.stl` over the plunger.
4. Route the solenoid's two leads down to the Perma-Proto and solder.
5. Route the USB-C cable in through the strain-relief slot in `base.stl`.
6. Snap `top.stl` onto `base.stl`.
7. Attach `claude-mini.stl` to the plunger via wire legs.
