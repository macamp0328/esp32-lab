# p006 bench, stage 0: on-arrival checks (~40 min, no power)

Meter: `multimeter-01` (AstroAI DM6000AR). Nothing here is powered. Write each number on paper;
send them all at the end (list at the bottom).

## A. Two AO3401s on adapters (Q1, Q3) + one spare
1. FET kit, compartment **AO3401**. Under a loupe each part reads **A19T** (a 4th letter or a
   dot may follow). Take 3. **A09T** is the AO3400, an N-FET: never in Q1 or Q3.
2. SOT-23 legs, code readable: the two legs at the **bottom** are **1 = G** (left) and
   **2 = S** (right); the lone leg at the **top** is **3 = D**.
3. Adapter: tin one pad, hold the FET with tweezers, tack that leg, then solder the other two.
4. Headers: snap a 3-pin piece off a 40-pin strip (`dupont-kit-01`). Push its long ends into a
   breadboard, lay the adapter on the short ends, solder (keeps the pins square).
5. Meter, continuity: each FET leg to the header pin it reaches. With a fine marker write
   **G S D** beside the pins and **A19T** on the adapter.
6. Meter, diode mode. First touch tweezers across G and S (empties the gate).
   - Red probe on **D**, black on **S**: **0.4–0.8 V** (the body diode). Swap the probes: **OL**.
   - The other way round (red S, black D reads 0.5 V) means an N-FET: set it aside.
7. Do the same for the other two. Label one **Q3**, one **Q1**, one spare.

## B. JST SM 4-pin pigtail: colors to pins (one pair)
1. Mate one pair. Meter continuity, wire to wire across the pair: which color on the
   hidden-contact half reaches which color on the pin half (some pairs swap colors).
2. Unmate. Look into each half's face, latch on top. Write the 4 colors left to right, and
   whether the housing has a molded **1** or triangle.
3. Don't cut or solder anything yet. I'll name pin 1 from your list (black is likely +).

## C. Fuses, cold, at room temperature
1. Meter on **Ω**. Touch the probes together: note the reading, then press **REL** (zeroes it).
2. One green **3 A pico fuse** (F2/F3 type): expect **0.0–0.1 Ω**. OL = dud.
3. One **0.5 A** resettable fuse from the PPTC kit (F1): write its printed marking, then read it
   within ~5 s of picking it up (warm fingers raise it): **0.41–0.77 Ω** good, up to ~1.0 ok,
   over 1.2 pick another.

## D. Holders, switch, leads
1. Each holder: continuity from the **red** lead to the **+** end contact. Mark **+** with the
   marker on both holders, same end.
2. Toggle: continuity between its two leads. Lever one way **0 Ω** (ON), the other **OL** (OFF).
   Flag the ON side with tape.
3. Crimp a **male Dupont pin** on each lead end that goes into the breadboard: 2 holders ×
   red + black, toggle × 2 = **6 pins**. (Or tin the ends hard; bare strands don't hold.)

## E. Cells (still out of the holders)
1. Meter on **DC V**. Each cell alone: red on +, black on −. Write both to 3 decimals.
2. Both between 3.0 and 4.2 V and **within 0.05 V** of each other: ok. If not: no pair today.
3. From the wrap: brand, mAh, "protected".

## Send back
A: A19T read on all 3, diode check ok (yes/no) · B: colors left to right on each half, which
reaches which, any pin-1 mark · C: pico Ω, PPTC marking and Ω · D: done (yes/no) · E: cell 1 V,
cell 2 V, wrap text · and **one top-down photo of the 830 board** with the s3mini on it as it
sits now, so the layout matches your board's letters and the s3mini's pin labels.
