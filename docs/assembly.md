# Assembly

No glue is needed for the primary assembly.

## Fasteners

| Qty | Screw                                          | Where                          |
| --- | ---------------------------------------------- | ------------------------------ |
| 4   | M2 × 6, pan or socket head                     | Head rear panel                |
| 4   | M2 × 8, **socket head (ISO 4762)**             | Head floor → stem top          |
| 4   | M2 × 8, pan or socket head                     | Base top → stem bottom         |
| 4   | M2 × 8, pan or socket head                     | Bottom cover → base            |
| (4) | M2 × 4                                         | Optional PCB standoffs         |

Thread-forming screws for plastics (e.g. "PT" / "WN 1411" style) give the best hold, but ordinary
machine screws cut their own thread in the Ø1.7 pilots in PETG. Do not over-tighten.

Tools: 1.5 mm **ball-end** hex key (head-stem joint), small Phillips/hex driver, soldering iron,
paper clip (BOOT button).

## Steps

1. **Check fits** – press a lens into each front recess of the head (flat side in, chamfer out).
   Test-fit the stem in both sockets and the rear panel in its opening. Lightly sand if tight.
2. **LEDs** – from inside the head, push the red LED into the top boss, yellow into the middle and
   green into the bottom one, until the flanges seat. Orient all cathodes (flat side) the same way.
3. **Resistors and wires** – solder a resistor to each anode, then a coloured wire to each resistor.
   Join the three cathodes and solder the black GND wire. Insulate everything with heat-shrink.
4. **Feed the wires** down through the head floor passage, then through the stem.
5. **Head → stem** – seat the stem in the head socket. Through the rear opening, drive the 4 × M2×8
   socket screws down through the head floor into the stem with the ball-end hex key.
6. **Close the head** – fit the rear panel (grooves outward) with 4 × M2×6.
7. **Stem → base** – feed the wires through the base top, seat the stem in the base socket and drive
   4 × M2×8 screws upward from inside the base.
8. **Board** – snap the CH552G board into the cover cradle (USB edge toward the notch in the lip,
   push it under the clips). Solder the four wires to the board (P1.5, P1.6, P1.7, GND by default).
   Leave a service loop.
9. **Flash** the firmware now if not done yet (see [firmware.md](firmware.md)) and run
   `agentlight test` to confirm all three LEDs work.
10. **Close the base** – lower the base over the cover (USB connector into the rear opening), check that the
    BOOT hole lines up over the button, and fit 4 × M2×8 from below.
11. Stick the rubber feet into the recesses.

## Service

- LEDs/resistors: remove the rear panel (4 screws).
- Board: remove the bottom cover (4 screws) – the board comes out with the cover.
- Head and stem can be separated from the base without desoldering only if you un-solder the four wires
  at the board; leave enough slack to lift the head ~3 cm for access.
