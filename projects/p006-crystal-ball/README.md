# p006-crystal-ball

**Status:** prototype, demo rotation on (rung 4 on s3mini 720c with the ring wired: WiFi, clock, fps 76; 2 h soak 2026-11-23: fps 76–77, heap flat, WiFi never dropped; OTA update ok, app0 → app1)  ·  **Last HIL check:** 2026-11-26 s3mini 720c: cap 200 mA under the orb, brighter but "not bright"; nothing warm on the ring or the s3mini (ok)

A hand-blown glass orb on a planter pot, lit from below by a small LED ring. It glows warm from
18:00 to 22:00, every day. Phase 1 runs on a breadboard from laptop USB; the battery build is
[phase 2](../../docs/ideas/p006-crystal-ball.md).

## Wiring
The board is s3mini 720c (USB serial D4:05:92:48:72:0C, off the p005 dock 2026-11-22), headers on.
Solder the four ring leads first: steps and checks in the
[idea note](../../docs/ideas/p006-crystal-ball.md) ("Day one"), drawing in
[p006-phase1-wiring.svg](../../docs/ideas/p006-phase1-wiring.svg), each ring pad marked on a photo in
[p006-ring-pads.jpg](../../docs/ideas/p006-ring-pads.jpg).

| Signal | GPIO | Ring pad | Wire | Notes |
| --- | --- | --- | --- | --- |
| Power | 3V3 pin | 5V | red | never the 5V pin: at 5 V the ring wants a level shifter |
| Ground | GND pin | G | black | |
| Data | `BOARD_LED_PIN` (4) | DI | green | |
| Clock | `BOARD_LED_CLOCK_PIN` (5) | CI | yellow | ~30 cm leads; SPI clock 1 MHz |

On the ring the pads run G, 5V, DI, CI, CO, DO. Leave CO and DO bare. The two square pads by "17"
stay empty (C1, 5V to ground), and the bare mounting rings are ground.

## Power
Ring: 20 × APA102-2020 · cap 200 mA (`POWER_MAX_MA`; 150 until 2026-11-26, and 300 made the s3mini
warm) · supply: the s3mini's 3V3 pin (USB through its regulator). FastLED counts ~16 mA per channel
and the APA102-2020 takes ~10, so the real draw is ~2/3 of `ma_est`.

## Run
1. Copy `include/secrets.example.h` to `include/secrets.h` and type in the WiFi name and password
   (git ignores the file). Without it the orb still glows for a minute after power-up, then stays
   dark: it has no clock.
2. `just build p006 s3mini && just flash p006 s3mini && just watch p006 s3mini`
   (another s3mini is on the p005 dock: unplug it, or pass `--port`).
3. Expect `boot`, `leds` (n 20, driver SPI), a minute of glow, then `wifi` up, `clock` synced with
   the local time, and `fps` every 5 s with `level` (0 outside 18:00–22:00).

After the first USB flash it updates over WiFi: `just flash p006 --ota`.

## Demo rotation (`DEMO_MODE 1`, on for now)
Nine patterns take 30 s turns all day, crossfading over 3 s, ignoring the schedule; each turn logs
`pattern` (i, name, gain). `DEMO_MODE 0` goes back to the evening glow. Measured 2026-11-22, one loop
(FastLED's estimate at the 150 mA cap; since 2026-11-26 the gains are ×4/3 for the 200 mA cap, so
expect ~4/3 of each estimate):

| # | Pattern | Looks like | Gain | mA est |
| --- | --- | --- | --- | --- |
| 1 | glow | amber, rose, honey crossfading over 6 min | 96 | 150 (cap trims) |
| 2 | breathe | whole ring in and out every 8 s | 96 | 67-145 |
| 3 | ember | coals, deep red to orange | 146 | 139-150 |
| 4 | orbit | one warm light circling every 15 s, long tail | 255 | ~95 |
| 5 | tide | amber and rose lights circling opposite ways, meeting | 255 | 142-150 |
| 6 | lava | orange blobs on deep purple | 146 | 70-99 |
| 7 | aurora | green to teal and violet | 160 | 57-71 |
| 8 | twinkle | stars fading in and out | 255 | 114-150 |
| 9 | drift | soft rainbow turning once a minute | 80 | 140 |

## Phase 2 plan (layout B, revised 2026-12-02)
Target (Miles, 2026-12-02):
- **In the pot, only the ring,** on a printed LED holder that sits on the pot's floor. Its 4-wire
  lead runs down through the drain hole and along a channel in a **printed coaster** the pot sits
  on; the coaster also closes the drain hole from below.
- **In a box behind the pot, everything else:** **two 18650s in parallel** (two 1-cell holders),
  the s3mini, and a protoboard with all the circuits. On the box: **one on/off switch** that cuts
  the cells from everything, and **one button**, its job decided later.
- **One connector, at the box.** The ring's lead (~35–40 cm) ends in it, and the box has a short
  tail. The box is the part most likely to be reused (new firmware, other LEDs), so its tail
  follows the lab's 4-pin lead ([docs/decisions.md](../../docs/decisions.md), 2026-12-02).
- **Unhoused first:** on the bench until the circuit and parts are proven; the prints come after.
  The 2026-11-24 box in [cad/](cad/README.md) has no switch, button or tail hole, so it gets
  redone then.

No charging in place: both cells come out together and charge together in Miles's 18650 charger.
Two in parallel: ~7–10 days per charge at today's brightness, against ~3–5 for one (estimate,
idea note's grill). Drawing with the buy list:
[p006-phase2-wiring.svg](../../docs/ideas/p006-phase2-wiring.svg); why this shape: the idea note's
"Design review" and the 2026-12-02 grill.

**One switch.** The ON/OFF on the box is the only switch you touch. The **automatic ring cutoff**
(Q1 and Q2, on the protoboard; called the "ring switch" before 2026-12-02) is the S3 turning the
ring's power on only while it glows. A dark APA102 ring still draws ~10–14 mA, so without the
cutoff it would waste 7–10% of a cell a day, and the lead under the pot would carry power all day.
It is fitted from the start.

**The 4-wire lead** (the lab's standard, decisions.md 2026-12-02)
| Pin | Signal | Box side | Ring pad | Wire |
| --- | --- | --- | --- | --- |
| 1 | + (the cells, after the switch, Q3, the ring cutoff and F1) | F1 | 5V | red |
| 2 | clock | GPIO 5 | CI | yellow |
| 3 | data | GPIO 4 | DI | green |
| 4 | ground | GND | G | black |

- Connector: **JST SM 4-pin**, the latching inline connector on APA102 strips, ~3 A. The 3-pin
  version is on hand (`jst-sm-3pin-01..20`), and `crimper-icrimp-01` crimps its pins.
- The box tail (~6 cm) has the half with hidden contacts, since its pin 1 is live; the ring's lead
  ends in the half with pins. Pigtail colors vary by seller: the pin number is what counts; write
  the real colors here when they arrive, and tag both halves.
- ~40 cm in all, one join: fine at 1 MHz (30 cm of loose wire works today), and 300 mA loses ~30 mV.
- Thread the ring's wires through the LED holder, the drain hole and the coaster first, then
  solder the pigtail's pin half onto the end and heat-shrink it. Strain relief at both ends, since
  the latch holds harder than the ring's pads: the coaster's channel grips the lead, and a tie
  inside the box hole holds the tail.

**Wiring checklist** (bench first, then the protoboard; * = proposed pin, not in board.h yet)
1. Both holders the same way round, + marked. Both **−** leads (black) → ground.
2. Both **+** leads (red) joined → the **power switch**; the switch's other lug (red) → **Q3**
   drain. Q3 gate → ground; Q3 source is the **+ bus**.
3. + bus → **D1** (1N5817, its band toward the s3mini) → s3mini **5V** pin. s3mini **GND** →
   ground.
4. Cell sense: + bus → R4 100k → **GPIO 1** * → R5 100k → ground; 100 nF across R5.
5. Ring cutoff: + bus → Q1 source; R1 100k from + bus to Q1 gate; Q2 drain → Q1 gate, Q2 source →
   ground, Q2 gate → **GPIO 2** *; R3 100k from Q2 gate to ground.
6. Q1 drain → **F1** (resettable fuse, 0.5 A hold) → the tail's pin 1.
7. Button: one leg (white) → **GPIO 9** *, the other (black) → ground. No resistor: the S3's own
   pull-up holds it high, and a press reads low.
8. Box tail (~6 cm, hidden-contact half): F1 → pin 1 red, **GPIO 5** → pin 2 yellow, **GPIO 4** →
   pin 3 green, ground → pin 4 black.
9. Ring lead (~35–40 cm, pin half at the box end): ring **5V** → pin 1, **CI** → pin 2, **DI** →
   pin 3, **G** → pin 4; CO and DO stay bare.
10. Only if WiFi resets show up on low cells: ≤220 µF across the s3mini's 5V and GND (not the
    1000 µF on hand: it can trip the cells' protection at switch-on).

On the protoboard: Q3, D1, the divider, the ring cutoff, F1, the tail's solder points, and female
header sockets for the s3mini so it unplugs (the dual-row strips on hand work, one row each). The
switch and the button sit on the box wall, on short wires.

**USB:** the s3mini's 5V pin is USB's power line, with no diode on the board. D1 is that diode:
the cells feed the s3mini, but USB's 5 V can never reach the cells, switch on or off. With the
switch off and USB in, only the s3mini runs (the ring stays dark; the divider reads ~0 V). Habit on
the bench anyway: switch off, then plug in. Updates go over WiFi, and switching on opens the OTA
window. D1 drops ~0.2–0.35 V, so near the 3.5 V cut the S3 runs at ~3.0–3.2 V, inside its
3.0–3.6 V range (the bench measures it).

**Two cells in parallel, the rules** (the 18650 plan, 2026-11-09, item 3)
1. A matched pair: same model and age, both healthy (resting 3.0–4.2 V, and the self-discharge
   check in "Facts from Miles").
2. Out together, charged together to full, in together. A full cell next to a half-empty one
   pushes amps into it the moment both are in, switch or not.
3. Both the same way round. One backwards shorts the other cell through the holders' leads; Q3
   cannot stop that (the good cell powers it), so only the cells' own short protection trips.

### Left alone on a shelf (asked 2026-12-02)
| Hazard | What stops it |
| --- | --- |
| Overcharge | nothing charges in the box: the cells charge out of it, in the 18650 charger. USB cannot reach them (D1). Backstop: each cell's own overcharge cut (~4.25–4.3 V) |
| Over-discharge | firmware warn at ~3.65 V, cut at ~3.5 V with the ring cutoff off and the S3 asleep (below). Backstop: each cell's own cut at ~2.5 V |
| A pinched or shorted lead | the lead lies in the coaster's channel, not under the concrete; it carries power only while glowing (ring cutoff); F1 opens at ~1 A; a hard short also trips the cells' protection |
| A cell in backwards | Q3 keeps the board and ring safe. One of the pair backwards shorts the other: the cells' protection trips. Both holders marked the same way round |
| Heat | nothing in the box runs warm: ~0.1 A per cell while glowing, about 1/30 of a cell's rating, and the s3mini's regulator no longer carries the ring |
| A tired or damaged cell | no circuit fixes this one: a matched pair that passes the self-discharge check, or a new name-brand pair |
| Charging | the riskiest hour, and outside the box: charge while someone is home, on a hard surface, in the 18650 charger |

With these, the orb on the shelf is in line with a flashlight or a power bank left on a shelf,
without the power bank's charging circuit.

**Buy now**
| # | Part | Why | Check on the listing |
| --- | --- | --- | --- |
| 1 | 18650 holder, **1 cell, open**, wire leads or PCB pins, **×2** | two cells in parallel, one holder each, leads joined (the cart's pick is a 10-pack); the switch, not the holder, turns them off | 1 cell only: 2-slot holders are often wired in **series** (7.4 V), which would kill the ring (5.5 V max) and the s3mini's regulator (6 V max). Must fit **protected** cells, ~70 mm: the listing says "protected" or "button top", or gives 70 mm+ inside |
| 2 | AO3401A P-FET (SOT-23), SOT-23 to DIP adapter boards | Q3: a cell put in backwards stays harmless. Q1: the ring cutoff | packs are cheap; spares cover a slip of the iron |
| 3 | 2N7000 N-FET (TO-92) | Q2, drives Q1 from GPIO 2 | |
| 4 | 100k resistors, 1/4 W metal film | R1, R3 (ring cutoff), R4, R5 (cell sense) | |
| 5 | 100 nF ceramic capacitors | across R5: a steady cell reading | |
| 6 | **Power switch:** mini toggle, ON-OFF (SPST, or SPDT using two lugs), panel mount, ~6 mm thread | the one switch, on the box, in the + line between the holders and Q3 | rated 2 A or more (peak draw stays under 1 A); not a tiny PCB slide switch, often 0.3–0.5 A |
| 7 | **JST SM 4-pin pigtail pairs**, 20–22 AWG | the box tail and the ring lead's end; spares for the box's next LEDs | **4-pin** (the ones on hand are 3-pin); "pairs" = both halves |
| 8 | **1N5817 Schottky diode** (DO-41) | D1: USB never reaches the cells | 1 A, 20 V; the lowest drop of the 1N581x family |
| 9 | **Resettable fuse (PTC)**, 0.5 A hold, radial | F1: the ring lead opens at ~1 A if pinched or shorted; guards the box when it drives other LEDs | "0.5 A hold, ~1 A trip", 6 V or more |

Items 1–5 and a 74AHCT125 pack sat in the Amazon cart on 2026-11-24, not ordered (shopping notes:
`docs/ideas/p006-phase2-shopping.md` on branch `claude/p006-shopping-f4c716`); 6–9 are new.

**Maybe:** 74AHCT125 (in the cart; only if the data flickers on a full cell); a panel-mount
momentary button (with the box: a tactile from `switches-tact-kit-01` does the bench); AM312 PIR
(if presence goes that way); a capacitor ≤220 µF (if WiFi resets on low cells); a new matched
pair of name-brand protected 18650s, if the spares' age or history is unknown.

**On hand, no buy:** the cells and 18650 chargers; 10 × 5×7 cm protoboards (Nov 6 order, not in
stock.yaml yet); tactile buttons; female header strips; silicone wire in red, black, green,
yellow, white and blue; heat-shrink, crimper, multimeter, felt; the A1 mini and PLA.

### Not running the cell too low (asked 2026-11-23)
Three layers, the first doing the work:
| Layer | Trips at | What it does | Left drawing |
| --- | --- | --- | --- |
| 1. Firmware, reading the divider | ~3.65 V warn, ~3.5 V cut | warn: in the evening window, a short dim red pulse (~2 s, every ~30 s) instead of the glow, so you swap the cells (Miles ok, 2026-11-23). Cut: the ring cutoff off, S3 in deep sleep until the switch goes off and on | ~1 mA (the s3mini's own RGB LED and regulator idle; the divider ~20 µA) |
| 2. Automatic ring cutoff | with layer 1 | without it the dark ring keeps drawing (~14 mA by the datasheet at 5 V), and layer 1 only saves the S3 | — |
| 3. The cells' own protection | ~2.5 V (typical; the wrap or datasheet gives it) | cuts the cell off entirely; a backstop, not the plan | µA |

3.5 V is also where the s3mini's regulator starts to sag in WiFi bursts, so the cut costs little
charge. Below 3.5 V a cell has ~5% left: at ~1 mA after the cut, roughly a week before layer 3
trips (estimate). A cell left in after that is still recoverable; most chargers wake a tripped
protected cell. Switched off, nothing draws: switch off when the orb is put away.

**Build, bench first** (unhoused until the circuit and parts are proven)
1. Phase 1b, once the parts come: the cells, holders, switch and Q3 on the breadboard feeding only
   the ring, the s3mini still on laptop USB, grounds joined. Answers brightness, color and data on
   a full cell, and the dark draw.
2. The whole checklist on the breadboard, the s3mini on the cells (USB out), the ring through its
   ~40 cm lead and the box tail; the button on a tactile from the kit.
3. The protoboard, then a soak of a few days on the bench.
4. Then the prints, in [cad/](cad/README.md), three parts (Miles's split, 2026-12-02):
   - **LED holder**, inside the pot on its floor: the post's seat holds the ring just under the
     hook's tip, a hole lets the lead down the drain hole. Today's
     [post](cad/stl/p006-plug_post.stl) (ring faces 26, 30 or 34 mm up; `ring_z` sets any other)
     becomes a free-standing holder instead of plugging into the drain-hole plug.
   - **Coaster**, under the pot, replacing the feet: the pot sits flat on it, the lead lies in a
     channel from the drain hole to the edge (gripped, so a tug pulls the coaster, not the ring's
     pads), and a boss closes the drain hole from below. Needs the pot's bottom measured.
   - **Box** ([box](cad/stl/p006-box.stl) + [lid](cad/stl/p006-lid.stl) are the 2026-11-24
     version): redone for two holders, the switch, the button, the tail hole and the protoboard.
5. Light into the orb, [optics.md](optics.md): no lens; white paper inside the pot (+42% light, more even); a clear-PETG cap only if the dots show.

**Measure** (the prototype answers these)
| What | How | Decides |
| --- | --- | --- |
| Ring height under the orb | ring in the pot on laptop USB, orb on; try the 26, 30 and 34 mm posts | the post's length (`ring_z`) |
| The pot's bottom diameter | tape measure | the ring tail's length (connector just past the edge) |
| Holders, cells, switch, protoboard, drain hole; the pot's bottom (flat or a foot ring, its diameter) | calipers, once the parts arrive | the box's size: [cad/README.md](cad/README.md) "Measure" |
| Ring dark draw | phase 1b, multimeter in series on red | what the ring cutoff saves; the days-per-charge estimate |
| The S3's 3V3 pin at a 3.5 V cell, WiFi on | bench, multimeter (behind D1) | stays ≥3.0 V, or the cut moves up to ~3.6 V |
| Brightness, color and data on a full cell | phase 1b, a fresh 4.2 V cell | `GLOW_BRIGHTNESS` and `POWER_MAX_MA`; whether the 74AHCT125 is needed |
| s3mini deep-sleep draw | bench, multimeter in series | runtime; whether ~1 mA holds |
| Days per charge | first two weeks on the pair | warn and cut voltages, charge interval |

**Facts from Miles**
1. Cells: how many, brand/mAh on the wrap, resting voltage of each (3.0–4.2 V keep; under 2.5 V,
   dented or swollen: recycle), and which two make a matched pair. Self-discharge check: charge
   both to 4.2 V, rest a week, and each should still read ~4.1 V or more; one that drops faster,
   or warms in the charger, is out. ~~Length~~: ~70 mm, protected (2026-11-23).
2. ~~Filament for the A1 mini~~: two new PLAs on hand, Polymaker Panchroma Matte and eSUN PLA+
   (2026-11-24); the 2023 PETG is probably damp, with no dryer. Not in stock.yaml.
3. For presence: an ecobee sensor in the living room? Home Assistant running? Hours a day people
   are there?
4. Schedule: still 18:00–22:00, every day?

**Decisions**
1. Presence: PIR, ecobee via Home Assistant, or stay on the clock.
2. ~~Charge interval~~: two cells in parallel for ~a week or more (Miles, 2026-12-02); the bench
   measures the real figure.
3. Which patterns stay from the demo.
4. Brightness on the cells against days per charge (after the measurements).
5. ~~Box behind the pot or inside~~: one printed box behind the pot (Miles, 2026-11-24).
6. ~~Switch, button, leads~~: one on/off switch that cuts the cells, one button for later, and
   one connector at the box, the ring's lead along a printed coaster's channel (Miles, 2026-12-02).
7. The button's job (later).

**Firmware, no parts**
1. Cell readout, warn (red pulse) and cut, with a margin so it does not flap at the edge. A
   reading near 0 V means USB with the switch off: no cells, so no warning.
2. Ring cutoff on and off; DI and CI held low while the ring is off.
3. Deep sleep between glows, waking on the RTC timer; NTP once a day on a short wake. Today's
   firmware keeps WiFi on all day (~50–100 mA, estimated): two to four days on the pair.
4. An OTA window: WiFi and OTA for ~5 min after power-up, so switching off and on opens it. Once
   the board sleeps, nothing else can reach it.
5. `DEMO_MODE 0` with the chosen pattern(s); `POWER_VOLTS` ~3.7 on the cells.
6. Presence, once decided.
7. The button on GPIO 9 *: internal pull-up, debounced, a `button` event (short and long press).
   GPIO 9 can wake the S3 from deep sleep, so a press can reach a sleeping orb. Its job later.

**Admin (Miles's ok)**
1. Add the cells and chargers to `inventory/stock.yaml`, and 720c's move from p005 to p006.
2. A GPIO 5 row in `boards/s3mini/pinout.md` (the clock pin, verified with the ring).
3. GPIO 1 (cell sense), GPIO 2 (ring on) and GPIO 9 (button) named in `boards/s3mini/board.h`,
   before the firmware.

**Order of work:** parts arrive → phase 1b (cells to the ring only, board still on laptop USB) →
the whole circuit on the breadboard → protoboard and a bench soak → LED holder, coaster and box
printed → phase 2 in the pot.

## Open issues
- [x] First light 2026-11-22: BGR is right (amber, all 20 even).
- [ ] Too dim under the orb on 3V3. 2026-11-26: 200 mA brighter but "not bright", nothing warm; 300 mA
      made the s3mini warm (Miles), so back to 200, the most the 3V3 regulator gives. More light waits for
      the cell (phase 1b), or the 5V pin with a level shifter (3.3 V data is under the ring's spec at 5 V).
- [ ] The ring stays powered when dark (~14 mA idle by the datasheet): the automatic ring cutoff (phase 2,
      fitted from the start) fixes it; 1b measures the draw.
- [ ] 720c once went silent on the radio after ~19 h in p005, cause not found (docs/lessons.md,
      2026-10-27). Watch for WiFi dropping over days.
- [ ] p005's flash image from 720c is saved at `.hil/s3mini-720c-p005-backup.bin` (git ignores it);
      `just flash p005 s3mini` also puts p005 back.
- [ ] NTP needs WiFi at power-up; if the network is down, the orb waits dark and logs `err` `ntp`.
