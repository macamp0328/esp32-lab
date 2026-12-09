# p006 bench, stage 1b: the cells light the ring (s3mini stays on laptop USB)

Drawings: [p006-1b-breadboard.svg](p006-1b-breadboard.svg) (every hole, badge = step number)
and [p006-1b-schematic.svg](p006-1b-schematic.svg). Start only after stage 0 checked out: Q3 reads
A19T with the diode check right, F1 and the picos metered, cells within 0.05 V.

**Rules for the whole stage**
- Switch **OFF** before you plug, unplug or move anything, and before you reset, flash or
  `just watch` the s3mini (a reset lets DI and CI float; noise can clock in full white).
- Power up: USB into the laptop first, then the switch ON. Power down: switch OFF, then USB out.
- Rows **1** and **3** (the s3mini's 5V and 3V3 pins) stay empty: 4.2 V on 3V3 kills the S3.
- Firmware (flashed 2026-12-09 17:30): the evening glow. The ring glows for 60 s after each boot,
  then by the clock: 18:00-22:00, fading in until 18:05 and out from 21:55. Dark outside that is
  right, not a fault.
- Probe points: the tips won't go into the holes. Touch a part's leg, or push a spare Dupont
  jumper into a free hole of that row and touch its other end.

## Build (cells out of the holders, USB out, switch OFF)
1. Ring leads out of the board, all four (red comes out of **d3**, the 3V3 row). s3mini: pins in
   **d1-d9**, USB-C off the row-1 end, parts side up. Read the silkscreen: **d1 5V, d2 GND,
   d3 3V3, d7 4, d8 5**. The other side lands in h (or i). If the labels differ: stop, send a photo.
2. Black jumper **a2 → bottom − rail** (near row 3). Black jumper, the rail link: **bottom − rail
   → top − rail**, both near row 37.
3. **R7** 100 Ω: **b7 → b12** (data).
4. **R6** 100 Ω: **a8 → a14** (clock).
5. Ring leads: black **G → top − rail** (near row 11), green **DI → e12**, yellow **CI → e14**.
   The red 5V lead waits for step 13.
6. **F2** (3 A pico): **c28 → c33**. **F3**: **d28 → d32**. Their far ends are in different rows.
7. **Q3** on its adapter: **D c22, S c23, G c24** (the letters you wrote on it).
8. Black jumper **a24 → bottom − rail** (near row 25): Q3's gate to ground.
9. **F1** (0.5 A resettable): legs in **a21** and **a23**.
10. Red jumper, the meter link: **b21 → b17**.
11. Toggle, **OFF**: one lead **e28**, the other **e22**.
12. Holders, empty, + ends the same way: A red **e33**, A black **top − rail** (near 35);
    B red **e32**, B black **top − rail** (near 31).

## Meter check (still no cells, no USB, switch OFF, ring red lead out)
- Beep: top − rail (row 11) to bottom − rail (row 3); top − rail row 11 to row 35 (some 830s
  split their rails mid-board: no beep means tell me).
- Beep: row 33 to row 28 (F2); row 32 to row 28 (F3). **No** beep: row 33 to row 32.
- Row 28 to row 22: no beep with the switch OFF, beep with it ON. Back to **OFF**.
- Beep: row 24 to the − rail. Beep: row 23 to row 21 (F1); row 21 to row 17 (the link).
- **No** beep from rows 17, 21, 22, 23, 28, 32, 33 to the − rail, nor from row 17 to rows 1 or 3.

## Power
13. Ring red **5V → e17** (switch still OFF).
14. Cells, one at a time: cell A into holder A, + to the marked end. Meter DC V, row 33 to the
    − rail: cell A's voltage. Then cell B. Row 28 to the − rail: steady, between the two. Fingers
    on F2 and F3 for 10 s: not warm. Anything warm or odd: switch stays OFF, cells out.
15. USB-C into the laptop (the firmware starts driving DI and CI). Then switch **ON**: the ring
    lights (between 18:00 and 22:00; outside that, only for the first 60 s after USB goes in).

## Measure (write each number down)
| # | What | How | Expect |
| --- | --- | --- | --- |
| M1 | Pair joined, switch OFF | row 28 to − rail, DC V | between the two cells |
| M2 | + bus, lit | row 23 to − rail | M1 minus a few mV |
| M3 | Ring +, lit | row 17 to − rail | M2 minus ~0.1 V (F1) |
| M4 | Q3 drop, lit | red probe row 22, black row 23, mV | under 50 mV |
| M5 | Ring current, lit | switch OFF, pull the red link, red probe into the meter's **mA** jack, red tip row 21, black tip row 17, switch ON; read for a minute (low-high) | ~100-150 mA (FastLED says ~195; the ring takes ~2/3) |
| M6 | Look | brighter than on 3V3? colors right (amber, rose, honey)? any flicker, odd pixel, white flash? anything warm? | yes, yes, no, no |
| M7 | Ring dark draw | as M5, after 22:00 (the ring dark by the clock, USB still in) | ~10-14 mA |

After M5 (and again after M7): switch OFF, **move the red probe back to the V jack**, link back in b21 → b17. A probe
left in the mA jack shorts the cells on the next voltage reading.

Done: switch OFF, then USB out. Leaving it overnight: cells out too.
Send back M1-M6 (and M7 if done); I write them in the README.
