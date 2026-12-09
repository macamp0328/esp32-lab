# p006 bench, stage 2: the whole circuit, the s3mini on the cells

Drawings: [p006-2-breadboard.svg](p006-2-breadboard.svg) (every hole, badge = step number) and
[p006-2-schematic.svg](p006-2-schematic.svg). Names follow the README's phase 2 wiring checklist.

**Not before all four:**
1. Stage 1b built and measured (M1-M6).
2. Q2, the 2N7000 (due 2026-12-09).
3. The stage 2 firmware, flashed over USB with the cells out: I set `CELL_WIRED 1` in
   `include/config.h` and flash it when you are ready. Q1 keeps the ring unpowered until GPIO 2
   turns it on. The firmware drives GPIO 2 only while the ring glows, holds DI and CI low while it
   is off, and keeps the ring off with no cells on the bus. It reads the cells on GPIO 1 (a `cell`
   event) and logs the button on GPIO 9 (a `button` event). Written and tested 2026-12-09; the
   cutoff itself is proven only on this board.
4. The bench lead, from one 4-pin JST SM pair and your stage 0 B pin map:
   - hidden-contact half (the box tail): a male Dupont pin crimped on each of its 4 wires;
   - pin half: a female Dupont pin and a 1-pin housing on each wire, so the ring's 4 male leads
     plug in by pin number: 1 red 5V, 2 yellow CI, 3 green DI, 4 black G;
   - a tape flag with the pin number on all 8 wires. The pin half gets soldered to the ring's
     lead for good only later, after the lead is threaded through the printed parts.

**Rules for the whole stage** (as 1b, plus two)
- Switch **OFF** before you plug, unplug or move anything, and before you reset, flash or
  `just watch` the s3mini.
- The s3mini now runs from the cells through D1. USB can stay in for logs: D1 keeps USB's 5 V off
  the cells.
- The ring plugs into the tail only after the meter checks, and only with the switch OFF.
- Row **3** (3V3) and the top + rail stay empty.

**Before building:** meter the button (continuity, ~10 s). The two legs on a short side, 0.2 in
apart, beep only while pressed; two legs across the long side beep all the time. If that is the
other way round, stop and tell me.

## Build (empty board except the s3mini; cells out, USB out, switch OFF)
1. Everything off the board except the s3mini in **d1-d9** (same silkscreen check as 1b).
2. Black **a2 → bottom − rail** (row 3). Black rail link **bottom − rail → top − rail**, row 29.
3. **D1** standing on end: band end into **a1**, the other leg into the bottom + rail beside row 1.
4. Cell sense: **R5** 100k standing, **b4 → b2** · **C** 100 nF (marked 104), **c2 → c4** ·
   **R4** 100k standing, **a4 →** bottom + rail beside row 4. R5 and C pass over row 3; nothing
   goes into it.
5. **R7** 100 Ω **b7 → b14** (data) · **R6** 100 Ω **a8 → a16** (clock).
6. Orange **c5 → c19** (GPIO 2, the ring-on line).
7. **Q2** 2N7000, flat face toward you (column a): **S d18, G d19, D d20**. **R3** 100k
   standing, **b19 → b18**. Black **a18 → bottom − rail** (row 19).
8. Purple **e20 → f20**, across the channel (Q2's drain to Q1's gate).
9. **Q1** on its adapter: **G g20, S g21, D g22** (G on the left: the other way round from Q3).
   **R1** 100k standing, **j20 → j21**.
10. Red **bottom + rail (row 21) → f21**, across the channel (the + bus to Q1's source).
11. **F1**: legs in **i22** and **i24**.
12. **Q3** on its adapter: **D c26, S c27, G c28**. Red **a27 → bottom + rail** (row 27). Black
    **a28 → bottom − rail** (row 28).
13. **F2 c32 → c37** · **F3 d32 → d36**. Their far ends in different rows, as in 1b.
14. Button: legs **f11, i11, f13, i13** (the short sides along the rows). White **j7 → j11**
    (GPIO 9). Black **j13 → top − rail** (row 13).
15. Toggle, OFF: leads into **e32** and **e26**.
16. Holders, cells out: B red **e36**, B black **top − rail** row 35 · A red **e37**, A black
    **top − rail** row 39.
17. Tail (hidden-contact half): pin 3 data **e14** · pin 2 clock **e16** · pin 4 ground **top −
    rail** row 17 · pin 1 + **j24**. Ring not plugged in.

## Meter checks (cells out, USB out, switch OFF; the README's step 11)
- Rails beep end to end: bottom − row 3 to row 29 · top − row 13 to row 39 · bottom + row 1 to
  row 27. No beep: tell me (a split rail gets a jumper).
- Beep: row 32 to row 37 (F2), row 32 to row 36 (F3). **No** beep: row 37 to row 36.
- Row 32 to row 26: no beep with the switch OFF, beep with it ON. Back to **OFF**.
- Beep: row 28 to the − rail. Button: top row 11 to row 13, no beep; pressed, beep.
- Ω, bottom + rail to − rail: 100 kΩ or more (it may climb as the s3mini's capacitors charge;
  about 200 kΩ is the divider). Under 1 kΩ: stop.
- No beep from the bottom + rail, rows 32, 36, 37, 26 or top row 24 to any − rail.
- Plug the ring into the tail (switch OFF). Beep: top row 24 to the ring's 5V pad, row 16 to CI,
  row 14 to DI, top − rail to G. **No** beep: top row 24 to rows 14 or 16 or the − rail. Unplug
  the ring again.

## Power (the new firmware already on the s3mini)
18. Cells one at a time, as 1b step 14: row 37 then row 36 to the − rail, each its cell's
    voltage; row 32 between the two. F2 and F3 not warm.
19. Ring still unplugged. Switch **ON**: the s3mini boots from the cells. During the 60 s boot
    glow, top row 24 reads the + bus (the cutoff on). After it, outside 18:00-22:00, row 24 reads
    ~0 V and rows 14 and 16 ~0 V (the cutoff off, DI and CI held low). With USB in, the log shows
    `cell` level `ok` and `ring` `on`, then `off`. A short press and a long press of the button
    each log a `button` event.
20. Switch **OFF**, plug the ring in, switch **ON**: boot glow, then the clock decides.

## Measure (README "Measure" rows this stage can settle)
| # | What | How | Expect |
| --- | --- | --- | --- |
| N1 | Q1's gate, ring on | top row 20 to − rail | under 0.3 V |
| N2 | Q3's drop, ring lit | red row 26, black row 27, mV | under 50 mV |
| N3 | s3mini 3V3 on full cells | red probe on the s3mini's 3V3 pad (row 3), black on − rail | 3.2-3.35 V |
| N4 | + bus, switch OFF, USB in | bottom + rail to − rail | anywhere 0.5-4.5 V (D1's leakage) |
| N5 | Cell sense | the `cell` event's `v` against the meter on the + bus, same minute | within ~0.1 V; the ratio becomes `CELL_CAL` |

Done: switch OFF, then USB out. Overnight: cells out. Send back the stage 0 B pin map (before
step 17) and N1-N5; I write them in the README.
