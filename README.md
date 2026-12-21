# AgentLight

A miniature desktop traffic light that shows what your AI coding agents are doing.
It plugs into a Windows laptop over USB (power + data) and is driven by hooks from
**GitHub Copilot**, **Claude Code** and **Cursor**.

| Light            | Meaning                 |
| ---------------- | ----------------------- |
| 🔴 Red           | Agent failed            |
| 🟡 Yellow        | Agent working           |
| 🟡 Blinking      | Agent needs attention   |
| 🟢 Green         | Agent finished          |
| ⚫ Off           | Agent idle              |

![Assembly](docs/images/assembly.png)

## Design principles

- Off-the-shelf **CH552G** USB development board, three 5 mm LEDs, three resistors. No custom PCB,
  no batteries, no external supply.
- The **firmware only switches LEDs**. All logic (multi-agent aggregation, time-outs, integrations)
  runs in the Windows Python application.
- Fully **parametric OpenSCAD** enclosure, FDM-printable without supports, assembled with M2 screws only.

## Repository layout

```
cad/                      Parametric OpenSCAD models
  config.scad             ALL parameters + design-rule checks (edit this)
  agentlight.scad         Top level: assembly / exploded / section / per-part selector
  lib/shapes.scad         Rounded boxes, teardrops, helpers
  parts/head.scad         Head, LED bosses, visors, rear panel, diffuser lens
  parts/stem.scad         Hollow stem
  parts/base.scad         Base shell, bottom cover, board cradle, placeholder board
  parts/coupon.scad       LED-hole / screw-pilot test coupon
stl/                      Generated STL files (one per printed part)
tools/export_stl.py       Regenerates all STLs (+ preview PNGs)
firmware/agentlight_ch552 CH552G firmware (Arduino IDE + ch55xduino)
app/                      Windows Python application (daemon, CLI, agent integrations, tests)
app/hooks/                Ready-made hook configs for Claude Code, Copilot, Cursor
docs/                     Build documentation
```

## Documentation

1. [Enclosure design](docs/enclosure-design.md) – geometry, joints, parameters, adapting to your board
2. [3D printing](docs/3d-printing.md) – orientation, slicer settings, test coupon procedure
3. [Electronics & wiring](docs/electronics-wiring.md) – BOM, schematic, pin map, resistor values
4. [Firmware](docs/firmware.md) – flashing the CH552G, serial protocol
5. [Assembly](docs/assembly.md) – step-by-step build, screw list
6. [Software & agent integrations](docs/software.md) – install, daemon, hooks, adding new agents

## Quick start

```powershell
# 1. Print the test coupon first, then all parts (see docs/3d-printing.md)
python tools/export_stl.py            # regenerate STLs after changing cad/config.scad

# 2. Flash firmware/agentlight_ch552 with Arduino IDE + ch55xduino (docs/firmware.md)

# 3. Install the Windows app
cd app
pip install .
agentlight ports          # find the light
agentlight demo           # cycle through all states

# 4. Wire up your agents (example for Claude Code)
agentlight hooks-config claude-code    # paste into ~/.claude/settings.json
```

## Status of the design

The CH552G board envelope (45 x 25 x 12 mm), USB connector height and BOOT button position are
**placeholders**. Measure your actual board and update the `[Dev board]`, `[USB connector]` and
`[BOOT button access]` sections of [cad/config.scad](cad/config.scad) before printing the base.
The model refuses to render (with an explanatory message) if the board no longer fits.
