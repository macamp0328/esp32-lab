# p006 phase 2: adversarial review of layout B (revised 2026-12-02)

Reviewed 2026-12-03 by a fresh session, against datasheets, before anything is bought. Nothing in
the plan, README, SVG, `boards/` or `inventory/` was changed: every fix below is a proposal for
Miles. Plan under review: the project README, "Phase 2 plan", and
[p006-phase2-wiring.svg](p006-phase2-wiring.svg).

**Verdict.** The topology is right: Q1 and Q3 face the right way, D1 points the right way, the
reverse guard guards, and no path lets USB or the data pins charge the cells. GPIO 1, 2 and 9 are
good picks. What is wrong sits in the margins: **2 must fix** (a fuse per cell; a meter check
before the first switch-on), **11 should fix** (mostly firmware rules and README claims, plus two
100 Ω resistors), the rest fine as is.

**How each claim is marked:** **datasheet** = a number from the linked document; **calc** =
arithmetic on datasheet numbers, shown; **rule of thumb** = common practice or an estimate, not a
spec. Resistances of cells, holders and joints are rules of thumb (~0.15 Ω for the whole pack path)
until the bench measures them.

## Findings

### Must fix

| # | Part or net | What is wrong | Why it matters | Fix | Source |
| --- | --- | --- | --- | --- | --- |
| M1 | The cells' + leads: no fuse between the cells and anything but the ring lead | Only F1 is fused, and only the ring lead sits behind it. The holder leads, the switch, Q3, D1 and the + bus lean on the cells' own protection boards. The hazard table says those trip on a short; how hard they trip depends on the cell, and the cells' brand is still unknown | A cheap protection board (DW01A + 8205A) trips at ~2.4–4.3 A per cell. A branded high-drain protected cell may trip only at **tens of amps** (Keeppower P1838C: 25–35 A, after ~0.2–0.36 ms). Two in parallel double it. (a) One cell in backwards puts both cells in series across the holder leads: 8.4 V into ~0.2–0.4 Ω, **~20–40 A**, which a branded pair may not trip on, so the thin holder leads and springs get hot in seconds. (b) A partial short in the box (the lid pinching a wire, a stray strand) at 5–20 A trips nothing. (c) A cell with an internal fault is fed by its partner (M1 does not stop a slow leak: see S10) | **F2, F3: one 3 A very-fast axial fuse in each holder's red lead, close to the holder, before the two leads join** (a "pico" fuse with wire leads, soldered like a resistor; e.g. Littelfuse 0263003). A few tens of mΩ each, ~10 mV at the glow's current. 3 A, not 2 A, so a ring-lead short (2–3 A per cell for under ~4 s) trips the resettable F1 first (2 A if the holder leads are thinner than 24 AWG; a ring short may then blow them instead, which is safe, just a fuse swap). One-time on purpose: a blown fuse means a fault to find, or a pair that wasn't matched. A single 21700 cell instead of the pair would need one fuse and none of the pair's rules | datasheet: [DW01A][dw01] (overcurrent 120–180 mV), [FS8205A][8205] (21–25 mΩ per FET), [Keeppower P1838C][kp] (OCP 25–35 A); calc: 150 mV ÷ (2 × 21 mΩ) = 3.6 A typ; [Littelfuse 263][lf263] (cold resistance: distributor listings give 0.03–0.04 Ω for the 2 A part); rule of thumb: fuse at the battery, sized for the thinnest wire |
| M2 | Wiring checklist: nothing is measured before the first switch-on | The checklist ends at soldering. The box tail's pin 1 carries the cells (up to ~1 A before F1 trips); pins 2 and 3 go straight to GPIO 5 and GPIO 4 | Pigtail colors vary by seller, and some "pairs" swap colors between halves (the README says so). One crossed wire puts the cells' 4.2 V on a 3.3 V GPIO (the chip's supply is rated to 3.6 V at most) with an amp behind it, or feeds the ring backwards: a dead S3 or a dead ring | Add step 11, switch **off**, ring lead unplugged: (a) continuity box side to ring pad through the mated pair: 1→5V, 2→CI, 3→DI, 4→G; (b) no continuity from pin 1 to 2, 3 or 4; (c) + bus to ground reads ~200 kΩ (the divider), not a short; (d) switch on, ring still unplugged: pin 1 reads 0 V (ring cutoff off), pins 2 and 3 ~0 V; (e) switch off, plug the ring in, switch on. Five minutes with `multimeter-01` | datasheet: [ESP32-S3][s3] Table 5-1 (supply pins −0.3 to 3.6 V); rule of thumb |

### Should fix

| # | Part or net | What is wrong | Why it matters | Fix | Source |
| --- | --- | --- | --- | --- | --- |
| S1 | s3mini supply at low cells (D1 + ME6217) | README: "near the 3.5 V cut the S3 runs at ~3.0–3.2 V". True with WiFi off. In a WiFi transmit burst (340 mA) D1 drops ~0.30–0.36 V and the LDO up to 0.18 V, so the 3V3 pin dips to **~3.0 V typical, ~2.85 V worst case** at a 3.5 V cell (table below) | The S3 is rated 3.0–3.6 V. The brownout reset (IDF default level 7, ~2.44 V) won't catch 2.85 V, so it runs out of spec instead of resetting: an OTA write is the likeliest thing to fail | Firmware, no parts: read the cell **first** at every boot, before the boot glow and before WiFi; no WiFi (NTP, OTA window) at or below the warn level, ~3.65 V; check the cell with the ring off or at a fixed ring level, so the reading doesn't jump with the glow. Keep the README's "Measure" row (3V3 pin at a 3.5 V cell, WiFi on). Only if it fails: a TI LM66100 ideal diode (~0.09 Ω at 3.6 V, SC-70-6) instead of D1 | datasheet: [ESP32-S3][s3] Tables 5-2, 5-7; [ME6217][me] (dropout 100 typ / 180 max mV at 300 mA); [1N5817 onsemi][d-on] and [Vishay][d-vi] (VF graph); [brownout levels][bod]; [LM66100][lm]; calc |
| S2 | F1 (PTC): part and place | "0.5 A hold" names no part. A Bourns MF-R050 is 0.41–0.77 Ω new, up to 1.17 Ω an hour after a trip, dissipates ~0.75 W while tripped, and its surface can reach ~125 °C. It stays tripped until Q1 turns off: up to 4 h, every evening, while the fault lasts. Its hold current also falls with heat (0.41 A at 40 °C) | 0.05–0.15 V lost from the ring's supply at 130 mA. A tripped PTC against a PLA wall (PLA softens at ~55–60 °C) warps the box, night after night, unattended | Buy a named part: **Bourns MF-R050** (or a same-spec radial). Mount it standing on the protoboard with ~5 mm of air to any printed wall. Firmware, optional: if the bus sags hard (a short through F1 pulls ~4–6 A) in the first seconds after Q1 turns on, turn Q1 off until the switch is cycled and log `err` `short`. MF-R075 (0.18–0.40 Ω) is the lower-drop choice if the ring's headroom matters more than a 0.5 A limit | datasheet: [Bourns MF-R][mfr] (Rev AL); [older MF-R sheet][mfr-m] (125 °C tripped surface; a university mirror); rule of thumb: PLA softening |
| S3 | Clock and data at the box (GPIO 5 → pin 2, GPIO 4 → pin 3) | No series resistors: the S3's pins drive ~40 cm of loose wire and an external, reusable connector directly | (a) On a full cell the ring wants ≥ 0.7 × 4.1 V ≈ 2.9 V for a high and gets ~3.3 V: 0.4 V of margin, which ringing on a long, unterminated clock line can eat (an APA102 counts a ring-back as an extra clock: wrong colors). (b) A hot plug with ground mating last, a powered strip, or a crossed pin drives current into the GPIO's protection diodes with nothing to limit it | **R6, R7: 100 Ω in series**, GPIO 5 → pin 2 and GPIO 4 → pin 3, at the box end (47–150 Ω all work). Firmware: GPIO 4 and 5 at the lowest drive strength. 4.2 V through 100 Ω into a held-low pin is ~40 mA at worst for a moment instead of amps | datasheet: [APA102-2020][apa] (VIH 0.7 VCC), [ESP32-S3][s3] Table 5-4; rule of thumb: series termination at the source |
| S4 | The fallback level shifter (74AHCT125, "maybe", in the cart) | Its rated supply is **4.5–5.5 V**. In p006 it would run off the cells, 3.0–4.2 V: outside its rating over the whole range | It may work on a full cell and fail as the cells drop: the one case where it would be needed | Keep the AHCT pack for M3 and M4 (5 V strips). For p006, if 1b shows flicker on a full cell: **SN74LV1T34** (single buffer, 1.6–5.5 V, VIH 1.39 V at 3.0–3.3 V; SOT-23-5, so a 5- or 6-pin SOT-23 adapter, not the 3-pin ones in the cart), one each for clock and data; or one SN74LV4T125 (TSSOP-14). TI prints no VIH between 3.6 and 4.5 V; at 4.5 V it is 2.03 V, still well under 3.3 V | datasheet: [SN74AHCT125][ahct], [SN74LV1T34][lv1t], [SN74LV4T125][lv4t] |
| S5 | Cell sense with the switch off and USB in | README and SVG: "a reading near 0 V means USB with the switch off". D1 is then reverse-biased by 5 V, and its leakage has only the 200 kΩ divider to flow through. Leakage differs ~20× by maker: Vishay's graph ~3–5 µA, onsemi's ~80–90 µA at 25 °C, more when warm | The + bus floats anywhere from ~0.5 V to ~4.5 V (calc: 3 µA × 200 kΩ = 0.6 V; with tens of µA the bus rises until D1's reverse voltage shrinks). The firmware may read "3.4 V, cut" on the bench and put itself to sleep while on USB, or read "full" | Firmware: a load test, no parts: switch the ring cutoff on for ~5 ms (dark ring, ~10–14 mA) and read again; real cells hold, leakage collapses to ~0 V, which means no cells. Bench: measure the + bus once with the switch off and USB in, and write the number in the README | datasheet: [1N5817 onsemi][d-on], [Vishay][d-vi] (IR graphs); calc |
| S6 | Firmware plan item 5: "`POWER_VOLTS` ~3.7 on the cells" | `lab_core` and FastLED take the voltage as a whole number (`uint8_t`), and FastLED's model charges every channel at 5 V (red 5 × 16 mW) | 3.7 cannot be written: it becomes 3 or 4, and the cap drops to 60% or 80% of `POWER_MAX_MA`, dimmer for no gain. `config.h`'s own comment says why 5 stays | Keep `POWER_VOLTS 5` on the cells; set brightness with `POWER_MAX_MA` alone | source: FastLED 3.10.7 `src/FastLED.h:1682` (`setMaxPowerInVoltsAndMilliamps(fl::u8 volts, …)` = volts × mA), `src/power_mgt.h:39`; `shared/lab_core/src/lab_core.h:23` |
| S7 | Plugging and unplugging the JST | No rule says when. JST SM's four contacts are the same length, so which one touches first is chance | With the switch on and the ring lit, ground can meet last: the ring's current then returns through DI and CI into GPIO 4 and 5 | Rule in the README and on the tail's tag: **plug and unplug the ring only with the switch OFF**. R6 and R7 (S3) make a slip survivable | datasheet: [JST SM][jst] (no first-mate contact listed); rule of thumb |
| S8 | Phase 1b on the bench (build step 1) | The ring runs straight off the cells through Q3, with no F1 and no cutoff; the s3mini is on laptop USB | Unplug or reset the s3mini while the ring is on the cells, and DI and CI float: noise can clock in random frames, full white included, which SparkFun says damages the ring. A probe slip has only the cells' protection (tens of amps on a branded cell) | 1b includes F1, F2 and F3. Habit: switch the cells off before unplugging, resetting or flashing the s3mini | datasheet: [LuMini hookup guide][lumini-guide] (full white damages the ring); rule of thumb |
| S9 | Box tail pin 1 used by other LEDs (the reuse case) | Q1's body diode conducts from pin 1 back into the + bus whenever pin 1 is higher than the bus | LEDs with their own 5 V supply, plugged into the tail, charge the cells at ~4.3–5 V (overcharge) with only the cells' own cut at 4.25–4.35 V to stop it | A line on the tail's tag and in decisions.md's 4-wire entry: **pin 1 is a supply output; never plug in LEDs that have their own supply** | datasheet: [AO3401A][ao] (body diode VSD 0.7 V typ), [DW01A][dw01] (overcharge 4.25–4.35 V) |
| S10 | The parallel pair, left on for months | The switch cuts the load, not the cells from each other: they are joined all the time | If one cell develops a slow internal leak, its partner keeps charging it. The protection boards trip only at amps (DW01A ~3.6 A, a branded cell tens of amps), so a slow leak is fed for weeks, warming the bad cell, unattended | No part. Charging routine: measure each cell as it comes out, and again after a day apart; a cell that ends **more than ~0.05 V below its partner** is out, and the pair is split. A row in the hazard table (below) | datasheet: [DW01A][dw01]; rule of thumb |
| S11 | README claims to correct | (a) "the datasheet prints no minimum" for the ring: it prints VCC **+4.5~+5.5 V**; SparkFun's ring schematic says 3.0–5.5 V. (b) Hazard table: "F1 opens at ~1 A". (c) "a hard short also trips the cells' protection". (d) "Q3 keeps the board and ring safe" from a reversed cell. (e) After the cut, nothing says what to do if the orb stays dark | (a) The ring runs below its LED datasheet; SparkFun's board note and phase 1 (3.3 V, working) are what make that OK. (b) An MF-R050 is only sure to trip at 1 A, at no stated speed; under 4 s at 2.5 A. (c) Through F1 a ring-lead short draws ~4–6 A, 2–3 A per cell: under most cells' trip. (d) D1 already blocks a reversed pair from the s3mini; Q3 guards the ring, the divider and the cutoff. (e) ~1 mA after the cut drains the last ~350 mAh in ~2 weeks, then the cells sit at their 2.3–2.5 V cut | Correct the wording as in the hazard section below. Add: dark for more than a week → switch off and charge; a cell that reads under 2.0 V after a long stay → recycle, don't charge | datasheet: [APA102-2020][apa], [LuMini schematic][lumini-sch], [MF-R][mfr], [DW01A][dw01] (overdischarge 2.30–2.50 V); calc; rule of thumb (under 2.0 V) |

### Fine as is

| # | Part or net | Checked | Note | Source |
| --- | --- | --- | --- | --- |
| F1 | Q3, AO3401A reverse guard | Drain to the switch, source to the + bus, gate to ground: the right way round. Right way: body diode, then channel; VGS −3.0 to −4.2 V (rated ±12 V); 47 mΩ typ at −4.5 V, 85 mΩ max at −2.5 V: under 40 mV at 0.47 A. Both cells backwards: VGS = 0, body diode reversed, off | The cart's "AO3401 (A19T)" is a second-source copy; at ≤0.5 A any of them does. Bench check: Q3 drops under 50 mV with the ring lit | datasheet: [AO3401A][ao] |
| F2 | Ring cutoff: Q1 AO3401A, Q2 2N7000, R1, R3 | High-side P-FET, driven by an N-FET: right. Q1 on: VGS = −(cell). Q2 sinks only 42 µA (4.2 V / 100 kΩ). The 2N7000's threshold is 0.8–3.0 V at 1 mA (2.1 typ), so a 3.3 V pin is ~1 mA of drive on even the worst part: 20× what it needs. R1 × Ciss (100 kΩ × 645 pF) turns Q1 off in ~0.1–0.5 ms: slow, harmless twice a day | No RDS(on) is printed at 3.3 V; a worst-case 2N7000 at a sagging 2.9 V rail is the thin case. Bench check: Q1's gate under 0.3 V with the ring on. A BSS138 (threshold ≤1.5 V) is the guaranteed swap, on a SOT-23 adapter | datasheet: [AO3401A][ao], [2N7000 (onsemi)][2n], [BSS138][bss]; calc |
| F3 | GPIO 1, 2, 9 | All on the 18-pin header (GPIO 9 is pin 7), nothing else on the board on them, not strapping pins (0, 3, 45, 46 are), **no pull-up or pull-down at or after reset**, RTC GPIOs (deep-sleep wake works on 0–21), GPIO 1 = ADC1_CH0 (works with WiFi on). The power-up glitch on GPIO 1–14 is a **low** 60 µs pulse, so on GPIO 2 it keeps the ring off. Through reset, download mode, an OTA reboot and deep sleep, GPIO 2 floats and R3 holds the ring off | In deep sleep the button needs the RTC pull-up, and the RTC peripherals must stay powered for it (IDF: internal pulls don't work with them off) | datasheet: [ESP32-S3][s3] Tables 2-1, 2-2, 2-6, 3-1; [sleep modes][sleep]; [S3-Zero schematic][zero-sch] |
| F4 | Divider R4, R5 100k and 100 nF on GPIO 1 | GPIO 1 sees 1.5–2.1 V; at 12 dB the ADC reads 0–2900 mV, ±50 mV at the pin (±100 mV on the cell). 100 nF against 50 kΩ settles in ~25 ms. 21 µA drain. Brownout or USB-only: the S3 unpowered with the bus live injects ≤25 µA through 100 kΩ, harmless | ±100 mV uncalibrated is the gap between the warn (3.65) and the cut (3.5): calibrate once against the meter **near 3.6 V**, not at 4.2 V, and average 16+ reads. Option: R4 = 150k puts 3.4–3.9 V in the 0–1600 mV range (±10 mV), at the cost of one more value | datasheet: [ESP32-S3][s3] Table 5-6; calc |
| F5 | D1, 1N5817 | Anode on the + bus, band to the 5V pin: right. Needed: on the S3-Zero, USB-C VBUS, the 5V pin and the LDO input are **one net with nothing between** (and 12.3 µF on it). Typical drop 0.23–0.33 V from 50 to 350 mA, as the README says. 1 A, 20 V, 25 A surge: plenty | Switch on and USB in: D1 sees 0.8–1.5 V reverse, and leaks ≤~0.1 mA into the cells: harmless | datasheet: [1N5817 onsemi][d-on], [Vishay][d-vi]; [S3-Zero schematic][zero-sch], [docs][zero] |
| F6 | Power switch, mini toggle | MTS-102 class: 6 A at 125 VAC, contacts ≤20 mΩ, M6 thread (6 mm hole). No DC rating printed; 4.2 V at under 1 A is far inside | "Rated 2 A or more" is fine | datasheet: [MTS series][mts]; rule of thumb (DC) |
| F7 | JST SM 4-pin, lead wire | 3 A, ≤10 mΩ per contact, wire AWG 28–22. 40 cm of 22 AWG there and back plus two contacts: ~60 mΩ, ~8 mV at 130 mA | Ask for **22 AWG** pigtails: "20 AWG" is outside JST's own range (a clone with bigger crimps, or a mislabel) | datasheet: [JST SM][jst]; calc |
| F8 | 18650 holders | Open spring holders take protected cells (Keystone's 1042 says so). The HiLetgo clip publishes no ratings; a 69.2 mm protected cell fits tight (one review) | Under 0.3 A per cell, spring contacts are fine | datasheet: [Keystone 1042][ks]; rule of thumb |
| F9 | Two cells meeting for the first time | Loop ~0.2–0.4 Ω (two cells, two protection boards, four springs): 0.05 V apart → ~0.2 A; full against empty (1.2 V) → 3–6 A, which trips a DW01-type board (the cell then reads 0 V until a charger wakes it) or blows F2/F3 | Put a number on rule 2: both within **0.05 V** on the meter before the second cell goes in | datasheet: [DW01A][dw01]; calc |
| F10 | Ring supply 3.0–4.2 V straight from the cells | Below the LED datasheet's 4.5 V; inside SparkFun's 3.0–5.5 V for the ring; phase 1 runs at 3.3 V. The cut at 3.5 V keeps the ring above ~3.3 V | Blue and green dim first as the cells fall (README corner 4); the firmware can scale | datasheet: [APA102-2020][apa], [LuMini schematic][lumini-sch] |
| F11 | Clock and data levels | Full cell: VIH ≈ 2.9 V, the S3 gives ~3.3 V (a CMOS load draws nothing). At the cut: ring ~3.4 V, VIH ≈ 2.4 V, S3 ~3.0 V. VIL 0.3 VCC ≥ 0.9 V, the S3's low ~0 V | Thinnest at full charge (0.4 V); S3 and the 1b test cover it | datasheet: [APA102-2020][apa], [ESP32-S3][s3] Table 5-4 |
| F12 | The ring's capacitor | SparkFun's ring has **one** capacitor footprint, C1 (4.7 µF 0603, "DNP", not fitted), and none per LED | Phase 1 works on 30 cm. Try 1b with the full 40 cm lead and the box tail; if colors glitch, fit C1 (SparkFun's own 4.7 µF, ≥6.3 V, X5R/X7R) before the ring goes in the pot | datasheet: [LuMini schematic][lumini-sch], [product page][lumini] ("4.7µF capacitor") |
| F13 | Heat in normal use | Q1, Q3: (0.13 A)² × 60 mΩ ≈ 1 mW. D1: ~0.3 V × ~0.1 A ≈ 30 mW. LDO: (3.9 − 3.3) V × 0.1 A ≈ 60 mW, against ~0.5 W in phase 1 | The README's "nothing in the box runs warm" holds, faults aside (S2) | calc |
| F14 | Switch-on inrush, and the "≤220 µF" rule | The s3mini's own 12.3 µF charges in microseconds. Even 1000 µF: ~15 A for ~0.25 ms, ~7.5 A per cell, under a DW01A's 32 A short limit and over in far less than its 10 ms overcurrent delay | ≤220 µF stays a fine habit; it is not a hard limit | datasheet: [DW01A][dw01], [S3-Zero schematic][zero-sch]; calc |
| F15 | Draw after the cut, ~1 mA | ME6217 100 µA typ, S3 deep sleep 7–8 µA, divider ~17 µA, the board's WS2812 on 3V3 (no datasheet figure; ~0.5–1 mA by rule of thumb) | The README's ~1 mA stands; the bench measures it | datasheet: [ME6217][me], [ESP32-S3][s3] Table 5-10; rule of thumb (WS2812) |
| F16 | Over-built? | Each part has a job no other part does. The one overlap: D1 and Q3 both keep a reversed pair from the s3mini; Q3 alone guards the ring, and costs cents | Nothing to drop. The one simpler shape: a single 21700 instead of the pair (one holder, no pair rules, one fuse), at ~70% of the run time | rule of thumb |

## Every case: switch, USB, ring lead

| Switch | USB | Ring lead | What happens | OK? |
| --- | --- | --- | --- | --- |
| off | out | any | The cells meet only each other (through F2, F3); everything else at 0 V; draw: the protection boards' ~3 µA each | yes |
| off | in | plugged | S3 on USB. D1 blocks USB, but its leakage floats the + bus to ~0.5–4.5 V (S5); Q3's body diode stops it at the open switch. The ring can't light (no current behind the bus). If the firmware drives DI or CI high, the ring is fed through its input diodes, and Q1's body diode lifts the bus | yes, with S5 and DI, CI held low |
| on | out | plugged | Normal: cells → F2, F3 → switch → Q3 → bus; bus → D1 → S3; bus → Q1 → F1 → ring | yes |
| on | in | plugged | S3 on USB (5 V beats cell − D1); the cells feed only the ring; D1 leaks ≤~0.1 mA toward the cells: harmless | yes |
| on | any | unplugged | Pin 1 live only while the ring cutoff is on; hidden contacts; pins 2 and 3 are GPIOs | yes; plug only with the switch off (S7) |
| on | any | shorted at the ring | Q1 on (evening): ~4–6 A through F1's own 0.41–0.77 Ω, 2–3 A per cell; F1 trips in under ~4 s, then holds ~0.75 W, hot, until Q1 turns off | yes, with S2's placement |
| any | any | both cells backwards | Q3 off (VGS = 0), and D1 also blocks the s3mini | yes |
| any | any | one cell backwards | Both cells in series through the holder leads, switch or not: ~20–40 A; F2, F3 open in about a millisecond (today: only the protection boards, which a branded pair may not trip at that current) | yes with M1 |
| on | — | a powered strip on the tail | Backfeeds the cells through Q1's body diode | rule (S9) |

Currents in this table: calc, with the rule-of-thumb resistances above.

## The s3mini's supply at low cells (S1)

WiFi transmit burst: S3 340 mA plus the ring ~130 mA real; pack path ~0.15 Ω (rule of thumb); D1
0.30–0.33 V typical at 0.35 A (graph), ~0.36 V worst (between the 0.32 V and 0.45 V maximums at
0.1 and 1 A); ME6217 dropout 0.10 typ / 0.18 max V at 300 mA (scaled to 340 mA).

| Cell at rest | + bus | 5V pin (typ / worst) | 3V3 pin (typ / worst) | S3 rated 3.0–3.6 V |
| --- | --- | --- | --- | --- |
| 4.2 V | 4.13 V | 3.8 / 3.77 V | 3.3 / 3.3 V | yes |
| 3.9 V | 3.83 V | 3.5 / 3.47 V | 3.3 / 3.27 V | yes |
| 3.65 V (warn) | 3.58 V | 3.25 / 3.22 V | 3.14 / 3.02 V | yes, just |
| 3.5 V (cut) | 3.43 V | 3.1 / 3.07 V | 2.99 / 2.87 V | no, in bursts |

With WiFi off (~40 mA awake) the 3V3 pin stays at ~3.2 V even at the cut. Brownout reset is at
~2.44 V by default, so nothing resets: the S3 just runs under its rating while WiFi transmits.

## The hazard table ("Left alone on a shelf"): corrections and missing rows

Corrections:
- **Over-discharge:** right. Add: after the cut the orb stays dark; dark for more than a week means
  switch off and charge. A cell under 2.0 V after a long stay is recycled, not charged.
- **A pinched or shorted lead:** "F1 opens at ~1 A" → "a hard short (~4–6 A, limited by F1's own
  resistance) trips F1 in under ~4 s; between 0.5 and 1 A it may never trip". The cells'
  protection will **not** trip on a lead short (2–3 A per cell): F1 is the only stop. A tripped
  F1 runs hot (~0.75 W) until the ring cutoff turns off: air around it (S2).
- **A cell in backwards:** "Q3 keeps the board and ring safe" → "D1 keeps the s3mini safe and Q3
  the ring". One of the pair backwards: ~20–40 A between the cells; F2 and F3 open (M1), whatever
  the cells' brand.
- **Heat:** right in normal use (F13). Add the tripped F1.
- **A tired or damaged cell:** add that in a pair a leaking cell is fed by its partner; the
  out-of-the-box check in S10 finds it.

Missing rows:

| Hazard | What stops it |
| --- | --- |
| One cell of the pair leaks inside | nothing in the circuit (the protection boards need amps); the check when the pair comes out (S10) |
| LEDs with their own supply on the box tail | a tag and a decisions.md line: pin 1 is an output (S9) |
| Plugging the ring with the switch on | the rule "switch off first" (S7); R6, R7 limit the damage |
| A firmware bug driving full white | the FastLED cap; behind it F1, slowly: full white is up to ~1.1 A (20 × 3 × 18 mA, the datasheet's maximum), right at F1's 1 A trip |
| A short inside the box | F2, F3 (M1); wires clamped where the lid closes |

## Corrected buy list

Changes only; items not named stay as in the README's "Buy now".

| # | Part | Change | Why |
| --- | --- | --- | --- |
| 4 | 100k resistors, 1% | keep; **add 2 × 100 Ω** (R6, R7) | S3. Two values now, so a small 1% metal-film assortment can replace the 100k-only pack |
| 7 | JST SM 4-pin pigtail pairs | **22 AWG** | F7: JST's range is 22–28 AWG |
| 9 | PTC | **Bourns MF-R050** (or same spec), radial | S2: a named part with known resistance and heat |
| 10 | **New: 3 A very-fast axial fuse, ×2 + spares** (e.g. Littelfuse 0263003) | F2, F3, one per holder's red lead | M1 |
| maybe | 74AHCT125 | **not for p006** (keep for M3, M4). p006's fallback: 2 × SN74LV1T34 (SOT-23-5) + 5/6-pin SOT-23 adapters | S4 |
| maybe | 4.7 µF 0603 ceramic, ≥6.3 V | only if 1b on the full 40 cm lead glitches: fit C1 | F12 |
| maybe | TI LM66100 + SC-70-6 adapter | only if the 3V3 pin fails the low-cell check | S1 |

Proposed wiring-checklist changes (Miles's yes first): in step 1, F2 and F3 in each holder's red
lead before they join; in step 8, R6 in the clock line and R7 in the data line at the box; a new
step 11 (M2); in build step 1 (phase 1b), F1, F2 and F3 fitted, and the cells switched off before
the s3mini is unplugged (S8).

## Questions only a meter or Miles can answer

Meter (`multimeter-01`), bench:
1. Continuity through the mated JST pair, pin by pin, before the first switch-on (M2).
2. Each cell's resting voltage; the pair within 0.05 V before the second goes in (F9).
3. The + bus with the switch off and USB in (S5: D1's leakage on this diode).
4. The 3V3 pin at a 3.65 V and a 3.5 V cell with WiFi on (S1; already in "Measure").
5. Q1's gate with the ring on (under 0.3 V) and Q3's drop with the ring lit (under 50 mV) (F1, F2).
6. F1's resistance, cold (ohms range) (S2).

Miles, yes or no:
1. A 3 A fuse in each cell's red lead (F2, F3), before the leads join? (M1)
2. 100 Ω in series on clock and data at the box (R6, R7)? (S3)
3. For p006 the fallback shifter becomes the SN74LV1T34; the 74AHCT125 stays for M3 and M4? (S4)
4. Firmware rules: cell read first at boot, no WiFi at or below the ~3.65 V warn, a load test
   for "no cells", `POWER_VOLTS` stays 5? (S1, S5, S6)
5. The rule "plug and unplug the ring only with the switch off", in the README and on the tag? (S7)
6. The brand and mAh printed on the cells' wraps: they set the protection boards' trip current
   (README "Facts from Miles" 1).

## Sources

Datasheets and documents read 2026-12-03:
- FETs: [AOS AO3401A, Rev 3.1][ao]; [onsemi NDS7002A/2N7000, Rev 11][2n]; [onsemi BSS138, Rev 7][bss]
- Diodes: [onsemi 1N5817–1N5819, Rev 11][d-on]; [Vishay 1N5817][d-vi]; [TI LM66100][lm]
- PTC and fuse: [Bourns MF-R, Rev AL][mfr]; [Bourns MF-R, Rev M (university mirror)][mfr-m];
  [Littelfuse 263 series][lf263]
- ESP32-S3: [datasheet v2.2][s3]; [ESP-IDF v5.5 sleep modes][sleep]; [ESP-IDF v5.5.5 brownout
  levels][bod] (its own note: "the voltage levels here are estimates")
- Board: [Waveshare ESP32-S3-Zero docs][zero]; [its schematic][zero-sch] (V2, PDF dated
  2025-12-09; an older unit may differ); [Microne ME6217, V02][me]
- Ring: [APA102-2020 (iPixel, the one SparkFun links)][apa]; [SparkFun LuMini 1 in
  schematic][lumini-sch]; [SparkFun product page][lumini]; [LuMini hookup guide (DigiKey
  mirror)][lumini-guide]
- Logic: [TI SN74AHCT125][ahct]; [TI SN74LV1T34][lv1t]; [TI SN74LV4T125][lv4t]
- Cells: [Fortune DW01A, Rev 1.7][dw01]; [FS8205A, Rev 1.2][8205]; [Keeppower P1838C][kp]
- Mechanical: [JST SM series][jst]; [MTS series toggle][mts]; [Keystone 1042][ks]
- Code: FastLED 3.10.7 `src/FastLED.h:1682`, `src/power_mgt.h:39`; `shared/lab_core/src/lab_core.h:23`

[ao]: https://www.aosmd.com/res/datasheets/AO3401A.pdf
[2n]: https://www.onsemi.com/download/data-sheet/pdf/nds7002a-d.pdf
[bss]: https://www.onsemi.com/download/data-sheet/pdf/bss138-d.pdf
[d-on]: https://www.onsemi.com/pdf/datasheet/1n5817-d.pdf
[d-vi]: https://www.vishay.com/docs/88525/1n5817.pdf
[mfr]: https://www.bourns.com/pdfs/mfr.pdf
[mfr-m]: https://www.ee.bilkent.edu.tr/~eee211/data%20sheets/PTC/BOURNS_MFR.pdf
[s3]: https://documentation.espressif.com/esp32-s3_datasheet_en.pdf
[sleep]: https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32s3/api-reference/system/sleep_modes.html
[bod]: https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_hw_support/power_supply/port/esp32s3/Kconfig.power
[zero]: https://docs.waveshare.com/ESP32-S3-Zero
[zero-sch]: https://files.waveshare.com/wiki/ESP32-S3-Zero/ESP32-S3-Zero-Sch.pdf
[me]: https://atta.szlcsc.com/upload/public/pdf/source/20170919/C81592_1505787400735977273.pdf
[apa]: https://cdn.sparkfun.com/assets/d/c/a/4/2/APA_102-2020-256-6.pdf
[lumini-sch]: https://github.com/sparkfun/LuMini_1_Inch/blob/master/Hardware/LuMini_1Inch.sch
[lumini]: https://www.sparkfun.com/products/14967
[lumini-guide]: https://www.digikey.com/en/maker/projects/lumini-ring-hookup-guide/c248eec3492d4cbab81010af823fb172
[ahct]: https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf
[lv1t]: https://www.ti.com/lit/ds/symlink/sn74lv1t34.pdf
[lv4t]: https://www.ti.com/lit/ds/symlink/sn74lv4t125.pdf
[lm]: https://www.ti.com/product/lm66100
[jst]: https://www.jst-mfg.com/product/pdf/eng/eSM.pdf
[dw01]: https://atta.szlcsc.com/upload/public/pdf/source/20160616/1466072038371.pdf
[8205]: https://atta.szlcsc.com/upload/public/pdf/source/20140228/1457706997167.pdf
[kp]: https://www.tme.eu/Document/13f2edbec820448ca54d50ac29e3dc6e/P1838Cplusmi.pdf
[mts]: https://elab.untidar.ac.id/assets/Datasheets/MTSSeries.pdf
[ks]: https://www.keyelco.com/userAssets/file/K75p29.pdf
[lf263]: https://littelfuse.com/%7E/media/electronics/datasheets/fuses/littelfuse_fuse_263_datasheet.pdf.pdf
