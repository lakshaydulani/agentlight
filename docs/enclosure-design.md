# Enclosure design

![Exploded view](images/exploded.png)

All geometry is driven by [cad/config.scad](../cad/config.scad). Every part is modelled in one shared
coordinate system (origin = centre of the base footprint on the desk, +Z up, LEDs face −Y, USB faces +Y),
so the assembly view is always consistent with the printed parts.

## Overall dimensions

| Component        | W × D × H (mm)        | Notes                                   |
| ---------------- | --------------------- | --------------------------------------- |
| Head             | 38 × 32 × 78          | Overall, **visors included**: 26 mm body + 6 mm visors |
| Stem (exposed)   | 22 × 20 × 24          | 30 mm long incl. 2 × 3 mm sockets        |
| Base incl. cover | 66 × 56 × 28          |                                         |
| **Total height** | **130**               | 28 + 24 + 78                            |

## A. Traffic-light head

- **Envelope**: the full head, visors included, fits the specified 38 × 32 × 78 mm. `head_d` is the
  overall depth; the body depth is derived as `head_body_d = head_d − visor_len` (26 mm), centred
  over the stem, and the visors project forward from its front face. An `assert` checks that body +
  visors equal `head_d`. Setting `visor_enable = false` gives a full 32 mm deep body.
- 2.4 mm walls, 3 mm rounded vertical and top edges, 0.6 mm bed chamfer.
- LED centres 17 / 39 / 61 mm from the top (red, yellow, green), 22 mm pitch.
- **LED mount** (`led_boss`): a 9 mm boss behind the front wall with a 5.2 mm hole. The LED is pushed
  in from the inside until its 5.8 mm flange stops against the boss. The boss length (6.4 mm) is
  derived from `led_body_len` so the dome tip ends just behind the diffuser. The boss has a 45°
  teardrop keel underneath so it prints without support.
- **Diffuser recess**: Ø11 × 1.2 mm counterbore on the front face takes a push-fit translucent lens
  (`lenses` STL, printed in natural/clear PETG) that stands 0.6 mm proud.
- **Visors** (`led_visor`): pointed-arch hoods (Ø16 mm, 1.2 mm thick, 6 mm deep, inside the 32 mm
  envelope). The arch flanks are 45° and the legs are trimmed at 45°, so they print upright with no
  support.
- **Interior**: ~33 × 21 × 55 mm free space; ~14.8 mm between the back of the LED bosses and the rear
  panel for leads, three resistors and heat-shrink. The ceiling is a 45° gable so the upright print has
  no large bridge.
- **Rear access panel**: 4 mm rim around a 30 × 70 mm opening; the 2.4 mm panel sits flush and is held
  by 4 × M2×6 screws into corner bosses (bottom bosses stand on the floor, top bosses have 45° gussets).

![Head front](images/part_head_front.png) ![Head interior](images/part_head_rear.png)

## B. Stem and joints

- 22 × 20 mm hollow tube, 12 × 10 mm clear wiring passage (≥ 10 × 10 required), 4 wires.
- Both ends sit in **3 mm deep rectangular sockets** (head floor and base top, 0.2 mm clearance per side)
  that take all bending and twisting loads. No snap fits.
- Each end is clamped by **4 × M2×8** screws in the front and back stem walls at (±6.5, ±7.5) mm
  (`stem_screws`), ≥ 1.65 mm of plastic around every Ø1.7 pilot.
  - Head side: screws are driven *down* from inside the head (1.5 mm ball-end hex key through the rear
    opening). `stem_scr_x` is derived so the screw heads clear the rear-panel bosses and a driver passes
    beside the LED bosses; `assert`s enforce both.
  - Base side: screws are driven *up* from inside the base with the bottom cover removed.
- Head floor and base top are locally thickened by `joint_pad` (3 mm) so 2.4 mm of material remains
  under each socket.

![Section](images/section.png)

## C. Electronics base

- Open-bottom shell, 2.4 mm walls, rounded top edges, engraved "AgentLight" label on the front.
- 4 corner bosses (Ø6) with Ø1.7 pilots for the bottom cover screws.
- Rear USB opening 13 × 8.5 mm (fits USB-C and micro-B plug over-moulds), height computed from the board stack.
- BOOT button access: Ø3 hole in the top with a guide tube down to just above the button – press with a
  paper clip / toothpick.
- Footprint 66 × 56 mm vs. 130 mm height: the tipping angle with the head's mass high up is still ≈ 25°.
  Four Ø8 rubber feet recesses on the cover add grip. For extra stability, fill the base cavity corners
  with steel washers or increase infill of the cover.

![Base (print orientation)](images/part_base_print.png)

## D. Bottom cover and board cradle

The board mounts on the **cover**, so removing the cover gives full access to the electronics.

- 3 mm locating lip inside the base walls (notched for bosses and the USB opening).
- 4 support pads lift the PCB by `board_standoff_h` (3 mm) for solder-joint clearance.
- Corner fences locate the PCB; four flexible **edge clips** (1.0 mm PETG tabs, 0.5 mm hook) retain it.
- Optional M2 screw standoffs when `board_mount = "screws"` or `"both"` and `board_holes` are known.
- 4 × M2×8 counterbored screws from below.

![Cover](images/part_base_cover.png)

## Adapting to your real CH552G board

Edit these values in [config.scad](../cad/config.scad):

| Parameter          | Meaning                                                         |
| ------------------ | --------------------------------------------------------------- |
| `board_l`, `board_w`, `board_t` | PCB length (USB axis), width, thickness            |
| `board_env_h`      | Total height incl. tallest component                            |
| `board_standoff_h` | PCB underside clearance                                         |
| `board_offset_x`   | Sideways shift of the board                                     |
| `usb_x`, `usb_z`, `usb_overhang` | Connector centre (PCB-relative) and protrusion beyond the PCB edge |
| `usb_open_w/h`     | Size of the wall opening (match your cable's plug over-mould)  |
| `boot_xy`, `boot_btn_h` | BOOT button position (PCB-relative, +Y toward USB edge) and cap height |
| `board_mount`, `board_holes` | `"clips"`, `"screws"` or `"both"`; hole centres (PCB-relative) |

Design-rule `assert`s in `config.scad` stop the render with a clear message if the board collides with
the walls, the stem pad, or the USB opening would cut into the cover. If your board is bigger, increase
`base_w` / `base_d` / `base_h`.

Example – board measured at 52 × 21 mm with USB-C 1.7 mm above the PCB:

```powershell
python tools/export_stl.py base base_cover -D board_l=52 -D board_w=21 -D usb_z=1.7
```

## Tolerances

| Parameter        | Default | Effect                                                    |
| ---------------- | ------- | --------------------------------------------------------- |
| `fit_clear`      | 0.20    | Per-side clearance: panel, cover lip, stem sockets         |
| `hole_comp`      | 0.00    | Added to every small hole diameter (LED, M2)               |
| `led_hole_d`     | 5.2     | Pick from the test coupon                                  |
| `lens_clear`     | 0.05    | Per-side clearance of the diffuser push-fit                |
| `m2_pilot_d`     | 1.7     | Pick from the coupon pilot block                           |
| `m2_clear_d`     | 2.4     | Screw clearance                                            |
