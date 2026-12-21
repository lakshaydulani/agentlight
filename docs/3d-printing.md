# 3D printing

## Material and global settings

| Setting        | Value                                                                  |
| -------------- | ---------------------------------------------------------------------- |
| Material       | PETG (preferred), matte black. PLA is fine for fit tests.              |
| Lenses         | Natural / translucent PETG (or clear PLA). Print on a textured sheet for a frosted look. |
| Nozzle         | 0.4 mm                                                                 |
| Layer height   | 0.2 mm                                                                 |
| Walls          | 6 perimeters (= 2.4 mm, makes all walls solid)                        |
| Top/bottom     | 5 layers                                                               |
| Infill         | 20–30 % gyroid; 40 % for the base cover if you want more weight         |
| Supports       | **None** – every part is designed support-free                         |
| Brim           | Optional for the head (tall, narrow part)                               |
| Elephant foot  | Enable slicer compensation 0.1–0.2 mm (parts also have 0.6 mm bed chamfers) |

## Parts and orientation

The STL files in [stl/](../stl) are already in print orientation – just drop them on the plate.

| STL                          | Qty | Orientation                       | Notes |
| ---------------------------- | --- | --------------------------------- | ----- |
| `agentlight_coupon.stl`      | 1   | Upright wall (as exported)        | **Print first.** LED holes are horizontal, exactly as in the head |
| `agentlight_head.stl`        | 1   | Upright, bottom on bed            | Stem socket roof is a ~22 mm bridge – enable bridge settings. Visors, LED bosses, gable roof are 45° self-supporting |
| `agentlight_head_panel.stl`  | 1   | Flat, outer face down             | |
| `agentlight_stem.stl`        | 1   | Standing on end                   | Pilot holes vertical = best thread quality |
| `agentlight_base.stl`        | 1   | Upside down (top face on bed)     | No internal bridges; USB opening is a short 13 mm bridge |
| `agentlight_base_cover.stl`  | 1   | Flat, outer face down             | Clips print vertically – keep cooling on |
| `agentlight_lenses.stl`      | 1 (3 lenses) | Flat                     | Translucent filament |

Approximate print time at 0.2 mm: head 3.5 h, base 2.5 h, cover 1 h, stem 0.5 h, rest < 0.5 h.

## Test coupon procedure (do this first)

![Coupon](images/part_coupon.png)

The coupon contains:

- LED holes 4.9 – 5.5 mm (0.1 mm steps) in a 2.4 mm wall, printed horizontally like the head.
- One complete LED module (`led_hole_d` + boss + diffuser recess) for testing a real LED and lens.
- An M2 pilot block with 1.5 / 1.6 / 1.7 / 1.8 mm holes.

1. Print the coupon (≈ 20 min) in the **same filament and settings** as the enclosure.
2. Push a 5 mm LED into each hole. Choose the smallest hole where the LED slides in by hand and
   stays put without wobbling. Set `led_hole_d` to that labelled value.
3. Insert an LED into the full module from the back: the flange must seat on the boss and the dome
   should sit just behind the lens recess floor. Adjust `led_body_len` if your LEDs differ.
4. Print one lens (`lenses` STL) and press it into the module recess. Tighten/loosen with `lens_clear`.
5. Drive an M2 screw into each pilot hole. Pick the smallest hole that does not crack or require
   excessive torque and set `m2_pilot_d` (1.6 for PLA, 1.7 for PETG are typical).
6. If *all* holes are uniformly small/large, use `hole_comp` instead.
7. Regenerate the STLs: `python tools/export_stl.py`.

## Regenerating STLs

Requires OpenSCAD 2021.01 or newer (`OPENSCAD` env var, PATH, or default install location).

```powershell
python tools/export_stl.py                   # all parts
python tools/export_stl.py head coupon       # selected parts
python tools/export_stl.py --png             # + docs/images previews
python tools/export_stl.py -D led_hole_d=5.1 -D fit_clear=0.25
```

In the OpenSCAD GUI open `cad/agentlight.scad` and choose `PART` in the Customizer
(`assembly`, `exploded`, `section`, or any single part).
