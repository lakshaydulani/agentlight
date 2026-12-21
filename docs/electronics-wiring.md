# Electronics and wiring

## Bill of materials

| Qty | Part                                   | Notes |
| --- | -------------------------------------- | ----- |
| 1   | CH552G USB development board           | Any board exposing P1.5/P1.6/P1.7 (or other free GPIOs) and a BOOT button |
| 1   | 5 mm LED, red                          | Diffused or clear, standard 8.6 mm height with flange |
| 1   | 5 mm LED, yellow / amber               | |
| 1   | 5 mm LED, green                        | |
| 3   | Resistor 1 kΩ, ¼ W or ⅛ W              | Start value; tune for equal brightness (see below) |
| ~0.5 m | 26–28 AWG silicone wire, 4 colours  | Red, yellow, green, black (GND) |
| –   | Heat-shrink tubing 1.5 / 3 mm           | |
| 1   | USB cable (data-capable)               | Matching the board's connector |
| 4   | Self-adhesive rubber feet Ø8 mm        | Optional |

Screws are listed in [assembly.md](assembly.md).

## Schematic

```
 CH552G board (5 V from USB)                Head (resistors at the LEDs)
 ---------------------------                -----------------------------
  P1.5 ─────────── red wire ──────────[1k]──►|── LED red    ─┐
  P1.6 ─────────── yellow wire ───────[1k]──►|── LED yellow ─┤
  P1.7 ─────────── green wire ────────[1k]──►|── LED green  ─┤
  GND  ─────────── black wire ───────────────────────────────┘ (common cathode)

                     4 wires run through the hollow stem
```

- LED long leg (anode, +) goes to the resistor; short leg / flat side (cathode, −) to the common GND wire.
- Placing the resistors inside the head (heat-shrunk on the anode leads) keeps exactly four wires in the stem.

## Pin map (default firmware)

| Function | CH552 pin | ch55xduino number | Firmware define |
| -------- | --------- | ----------------- | --------------- |
| Red      | P1.5      | 15                | `PIN_RED`       |
| Yellow   | P1.6      | 16                | `PIN_YELLOW`    |
| Green    | P1.7      | 17                | `PIN_GREEN`     |

Rules when choosing other pins:

- Never use **P3.6 / P3.7** (USB D+ / D−).
- Many boards use P3.6 for the BOOT button and may have an on-board LED on P1.4 or P3.3 – check your
  board's schematic.
- Change the `#define`s in the firmware to match.

## Resistor values

The CH552 runs at 5 V from USB on most boards (some have a 3.3 V jumper). Its push-pull outputs can
source only a few mA, but modern 5 mm LEDs are clearly visible at 2–5 mA.

`R = (Vcc − Vf) / I`

| LED    | Vf (typ.) | 1 kΩ @ 5 V | 1 kΩ @ 3.3 V |
| ------ | --------- | ---------- | ------------ |
| Red    | 2.0 V     | 3.0 mA     | 1.3 mA       |
| Yellow | 2.1 V     | 2.9 mA     | 1.2 mA       |
| Green  | 2.2–3.0 V | 2.0–2.8 mA | 0.3–1.1 mA   |

Equalise brightness by trying 680 Ω – 2.2 kΩ per colour (green often needs less resistance,
red more). Keep every output below ~5 mA when sourcing.

### Brighter option: sink mode

The CH552 sinks current much better than it sources. For more brightness, wire the LEDs
**common anode**: the 4th wire carries **5 V** instead of GND, LED cathodes go through the resistors
to the GPIO pins, and set `LED_ACTIVE_HIGH 0` in the firmware. 470 Ω gives ≈ 6 mA per LED at 5 V.

## Power

Total consumption < 30 mA – well within a USB 2.0 port. No external power or battery.

## Wire lengths

| Run                                     | Length |
| --------------------------------------- | ------ |
| LED → head floor passage                | ~60 mm (allow slack for opening the panel) |
| Through stem (30 mm) + base to board    | ~70 mm |
| **Cut each wire to ~150 mm** and trim during assembly. | |
