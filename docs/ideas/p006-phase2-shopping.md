# p006 phase 2 shopping

## Cart, 2026-12-05 (spec revised 2026-12-02 and 2026-12-05)

Source list: `projects/p006-crystal-ball/README.md`, "Phase 2 plan", table "Buy now" (10 parts),
with the fixes from `docs/ideas/p006-phase2-review.md` folded in. Bought so far: the holders
only. Nothing below is on hand (`inventory/stock.yaml` has no toggle switch, JST SM 4-pin, diode or
fuse; the JST SM on hand is 3-pin).

Amazon now refuses the agent's browser and automated fetches, so the five new picks were chosen
from listing titles in search results: **prices, ratings and stock are unseen**. Check each one
in the cart against the "Check" column.

| # | Part (spec) | Status | Pick | Price | Check |
| --- | --- | --- | --- | --- | --- |
| 1 | 18650 holder, 1 cell, open, ×2 | **bought** | HiLetgo 10 pcs, [B00LSG5BKO](https://www.amazon.com/dp/B00LSG5BKO) | $7.99 | measure on arrival (box CAD) |
| 2 | AO3401A P-FET + SOT-23 adapters (Q1, Q3) | in cart since 11-24 | Bridgold 100 pcs, [B09WN8WP8M](https://www.amazon.com/dp/B09WN8WP8M); DIY-Module 50 adapters, [B0F593FC3F](https://www.amazon.com/dp/B0F593FC3F) | $7.99 + $7.99 | — |
| 3 | 2N7000 N-FET, TO-92 (Q2) | in cart since 11-24 | whiteeeen 10 pcs, [B09G4B6V5N](https://www.amazon.com/dp/B09G4B6V5N) | $5.99 | — |
| 4 | Resistors, 1/4 W metal film, 1%: **100k** (R1, R3, R4, R5) and **100 Ω** (R6, R7) | in cart since 11-24 | ELEGOO 525 pcs, 17 values, [B072BL2VX1](https://www.amazon.com/dp/B072BL2VX1) | $9.99 | both values in one kit (the spec: "a small 1% assortment covers both"); the lid lists 100 Ω and 100K |
| 5 | 100 nF ceramic (across R5) | in cart since 11-24 | 100 pcs 104 monolithic, [B0G49C758F](https://www.amazon.com/dp/B0G49C758F) | $5.98 | — |
| 6 | Power switch: mini toggle ON-OFF, panel mount, ~6 mm thread, ≥2 A | **add** | Twidec 8 pcs MTS-101-X SPST, 20 cm wires already soldered on, [B07SVWYKG1](https://www.amazon.com/dp/B07SVWYKG1) | unseen | MTS-101 (2 pins, ON-OFF), 5 A at 125 VAC, 6 mm hole. Not a PCB slide switch. The first pick, TWTADE [B07RS9ZSNX](https://www.amazon.com/dp/B07RS9ZSNX), was unavailable on 2026-12-05. Next if this one is too: Taiss 10 pcs [B09KPFJWTW](https://www.amazon.com/dp/B09KPFJWTW), or a 4-pack [B0CGW2B2WJ](https://www.amazon.com/dp/B0CGW2B2WJ) |
| 7 | JST SM 4-pin pigtail pairs, **22 AWG** | **add** | BTF-LIGHTING 10 pairs, 4-pin JST SM, 22 AWG, ~15 cm, [B0D6R1QD2Z](https://www.amazon.com/dp/B0D6R1QD2Z) | unseen | **4 wires** (not the "4PIN with 3 wires" CCT version), 22 AWG, male + female |
| 8 | 1N5817 Schottky, DO-41 (D1) | **add** | BOJACK 125 pcs, [B07Q5H1SLY](https://www.amazon.com/dp/B07Q5H1SLY) | ~$12 (amazon.ca) | 1 A, 20 V; ships from Amazon |
| 9 | Resettable fuse **Bourns MF-R050**, radial (F1) | **add** | Aexit 10 pcs, 60 V 0.5 A radial PPTC, [B07969FY8X](https://www.amazon.com/dp/B07969FY8X) | unseen | same spec, not the Bourns part: 0.5 A hold, 60 V, radial leads. Meter one cold on arrival: 0.41–0.77 Ω matches the MF-R050; a bit higher still works, with a little more drop. The Bourns 50-pack ([B07V21194L](https://www.amazon.com/dp/B07V21194L)) is ~$60, and the single piece (B005T5BO74) has no offers. Next: 10 pcs JK60-050 [B0D737ZR6D](https://www.amazon.com/dp/B0D737ZR6D); the genuine Bourns MF-R050 is ~$0.50 each at DigiKey or Mouser, plus shipping |
| 10 | 3 A very-fast axial fuse, wire leads, ×2 + spares (F2, F3) | **add** | Littelfuse PICO II 263, 3 A, 5 pcs, [B00EN2FVZA](https://www.amazon.com/dp/B00EN2FVZA) | unseen | 3 A, very fast, axial. If it shows no offer: 10 pcs Littelfuse Pico 3 A, [B0130DKSOQ](https://www.amazon.com/dp/B0130DKSOQ) |

What each part does in p006 (names as in the README's wiring checklist):
| Part | Uses | Job |
| --- | --- | --- |
| AO3401A | 2 | **Q3**, the reverse guard: a cell put in backwards leaves it off, so nothing sees reverse voltage. **Q1**, the automatic ring cutoff: powers the ring only while it glows (a dark ring still draws ~10–14 mA) |
| SOT-23 adapters | 2 | the AO3401A is a tiny surface-mount part; the adapter gives it 2.54 mm legs for the breadboard and protoboard |
| 2N7000 | 1 | **Q2**: lets GPIO 2 (3.3 V) switch Q1 on and off |
| 100k resistors | 4 | **R1** holds Q1 off; **R3** holds Q2 off while the S3 sleeps or boots; **R4 + R5** halve the cell voltage so GPIO 1 can read it |
| 100 Ω resistors | 2 | **R6, R7** in the clock and data lines at the box: tame ringing on the ~40 cm lead, and limit the current if a live plug touches GPIO 4 or 5 |
| 100 nF capacitor | 1 | across R5: a steady cell reading |
| Toggle switch | 1 | the box's on/off: cuts both cells from everything |
| JST SM 4-pin pair | 1 | the one connector between box and ring: the box's ~6 cm tail gets the hidden-contact half (its pin 1 is live), the ring's lead gets the pin half. Spares follow the lab's 4-pin lead |
| 1N5817 | 1 | **D1**, from the + bus to the s3mini's 5V pin: the cells feed the s3mini, and USB's 5 V can never reach the cells |
| MF-R050 | 1 | **F1**, in the ring's + line: trips on a pinched or shorted ring lead, then resets itself |
| 3 A pico fuse | 2 | **F2, F3**, one in each holder's red lead: blow if one cell goes in backwards (~20–40 A) or something shorts inside the box. One-time, so a blown one means a fault to find |

Already in the cart from 11-24 and **not in the spec**:
- EDGELEC 100 × 100k ([B07HDG9K8P](https://www.amazon.com/dp/B07HDG9K8P), $5.49): **remove**,
  the ELEGOO kit has both values.
- Bridgold 10 × SN74AHCT125N ([B08R6BCSYC](https://www.amazon.com/dp/B08R6BCSYC), $7.99):
  **remove** (Miles, 2026-12-05). Not for p006 (rated 4.5–5.5 V, the cells give 3.0–4.2 V); buy
  it with the first 5 V strip project that needs it. p006's own fallback shifter, the SN74LV1T34,
  stays a maybe: buy it only if 1b flickers.

Known so far: $37.94 for items 2–5 (prices from 11-24), plus the five new lines.

**Add the five new parts in one click** (Amazon asks to confirm, then adds them to the cart):
<https://www.amazon.com/gp/aws/cart/add.html?ASIN.1=B07SVWYKG1&Quantity.1=1&ASIN.2=B0D6R1QD2Z&Quantity.2=1&ASIN.3=B07Q5H1SLY&Quantity.3=1&ASIN.4=B07969FY8X&Quantity.4=1&ASIN.5=B00EN2FVZA&Quantity.5=1>

If the 11-24 items are gone from the cart, this one adds all ten lines (items 2–10):
<https://www.amazon.com/gp/aws/cart/add.html?ASIN.1=B09WN8WP8M&Quantity.1=1&ASIN.2=B0F593FC3F&Quantity.2=1&ASIN.3=B09G4B6V5N&Quantity.3=1&ASIN.4=B072BL2VX1&Quantity.4=1&ASIN.5=B0G49C758F&Quantity.5=1&ASIN.6=B07SVWYKG1&Quantity.6=1&ASIN.7=B0D6R1QD2Z&Quantity.7=1&ASIN.8=B07Q5H1SLY&Quantity.8=1&ASIN.9=B07969FY8X&Quantity.9=1&ASIN.10=B00EN2FVZA&Quantity.10=1>

More fallbacks seen in search, unchecked (the toggle's and F1's are in the table): JST ALAMSCN
20 pairs 22 AWG ([B09BHTY9PL](https://www.amazon.com/dp/B09BHTY9PL)), smseace 25 pairs 22 AWG
([B088NP3K6N](https://www.amazon.com/dp/B088NP3K6N)); 1N5817 HUABAN 20 pcs
([B08MDYNDGW](https://www.amazon.com/dp/B08MDYNDGW)). If the fuses are missing or pricey on
Amazon, both are stock parts at DigiKey and Mouser (MF-R050; Littelfuse 0263003.MXL).

## First pass (2026-11-24)

Status then: picks in the Amazon cart, not ordered. Prices, ratings and stock checked live on
amazon.com on 2026-11-24; they move.

### Picks

| # | Part | Pick (link by ASIN) | Price | Qty | Why |
| --- | --- | --- | --- | --- | --- |
| 1 | 18650 holder, 1 cell, open | HiLetgo 10pcs 18650 battery clip with leads, [B00LSG5BKO](https://www.amazon.com/dp/B00LSG5BKO) | $7.99 | 1 pack (10) | 1 slot, red/black leads, springs at both ends. The only listing with a review that confirms a protected cell: "tight", a 69.2 mm protected cell went in and came out without tools. ~1,090 ratings, 4.4. Ships from Amazon |
| 2a | AO3401A P-FET, SOT-23 | Bridgold 100pcs AO3401 (A19T), [B09WN8WP8M](https://www.amazon.com/dp/B09WN8WP8M) | $7.99 | 1 pack (100) | ships from Amazon, 4.8 (11); listing gives −30 V, −4.2 A, RDS(on) < 50 mΩ |
| 2b | SOT-23 to DIP adapters | DIY-Module 50pcs SOT23-3 to SIP3, [B0F593FC3F](https://www.amazon.com/dp/B0F593FC3F) | $7.99 | 1 pack (50) | 3-pin SOT-23 to 2.54 mm, 4.9 (14), ships from Amazon, arrives Nov 25. No headers: use the 40-pin strips in `dupont-kit-01` |
| 3 | 2N7000 N-FET, TO-92 | whiteeeen 2N7000 10pcs, [B09G4B6V5N](https://www.amazon.com/dp/B09G4B6V5N) | $5.99 | 1 pack (10) | 10 is plenty for Q2 plus spares; 4.8 (13), ships from Amazon |
| 4 | 100 kΩ resistors, 1/4 W metal film, 1% | EDGELEC 100pcs 100K ohm, [B07HDG9K8P](https://www.amazon.com/dp/B07HDG9K8P) | $5.49 | 1 pack (100) | p006's only value: R1, R3, R4, R5 are all 100k. 4.6 (79), ships from Amazon. Replaced the ELEGOO 525-piece kit, where only 25 of the 525 were 100k |
| 5 | 100 nF ceramic capacitor | 100 pcs 0.1 µF (104) monolithic, 5.08 mm, [B0G49C758F](https://www.amazon.com/dp/B0G49C758F) | $5.98 | 1 pack (100) | only one value is used (across R5); 4.9 (17), ships from Amazon, arrives Nov 25. Replaced the $12.99 kit in the stress test |
| 6 | 74AHCT125 level shifter, DIP-14 | Bridgold 10pcs SN74AHCT125N, [B08R6BCSYC](https://www.amazon.com/dp/B08R6BCSYC) | $7.99 | 1 pack (10) | not for p006 unless the data level flickers on a full cell: for M3 and M4 (see "After p006"). 4.7 (96), ships from Amazon, same seller as the AO3401s. Added 2026-11-24 after the reuse review |

**Cart subtotal: $49.42 for 7 items** (before tax; all ships from Amazon, free shipping): $41.43
for p006 plus $7.99 for the level shifters. The first pass was $67.92; the stress test below
took out $26.49.

### Alternatives looked at

| # | Alternative | Price | Why not |
| --- | --- | --- | --- |
| 1 | Art&Beauty 8 pcs "button top" holder, [B07KD9JLH3](https://www.amazon.com/dp/B07KD9JLH3) | $6.69 | a review: "will not work if your 18650 has a protection circuit" |
| 1 | Diitao 8 pcs clip holder, PCB pins, [B0B8ZBJLSJ](https://www.amazon.com/dp/B0B8ZBJLSJ) | $8.99 | listed 77 × 20.8 × 14.95 mm (low walls), but "fit 18650 flat tops": built for 65 mm cells; 10 ratings |
| 1 | DORHEA 15 pcs with wire, [B098SS1XYG](https://www.amazon.com/dp/B098SS1XYG) | $5.99 | same style as the pick, no word on protected cells |
| 2a | Todiys 100 pcs AO3401, [B08RHFLH1K](https://www.amazon.com/dp/B08RHFLH1K) | — | currently unavailable; "random part number" in the listing |
| 2b | Tegg 50 pcs SOT23-3 to SIP3, [B0HFHMZQL4](https://www.amazon.com/dp/B0HFHMZQL4) | $7.59 | no ratings yet, arrives Nov 28 |
| 2b | NGCG 20 pcs, [B0D25RJQ1H](https://www.amazon.com/dp/B0D25RJQ1H) | $6.99 | seller doesn't ship to the delivery address |
| 3 | BOJACK 2N7000 100 pcs, [B0831RFJ1B](https://www.amazon.com/dp/B0831RFJ1B) | $9.99 | 4.2 (157); 100 pieces are more than needed |
| 4 | ELEGOO 525 pcs, 17 values, [B072BL2VX1](https://www.amazon.com/dp/B072BL2VX1) | $9.99 | first pick: 4.7 (~2,540), but only 25 of the 525 are 100k; the rest are a guess at future needs |
| 4 | Chanzon 100 × 100k, [B08QRSQB18](https://www.amazon.com/dp/B08QRSQB18) | $5.49 | same price as the pick, 4.1 (23), 12 left |
| 4 | 100 × 100k, [B0FKTMKGPM](https://www.amazon.com/dp/B0FKTMKGPM) | $2.99 | doesn't ship to the delivery address, no ratings |
| 4 | TsingYiStar 760 pcs, 38 values, [B0BFRNTVZF](https://www.amazon.com/dp/B0BFRNTVZF) | $8.49 | more values (incl. 100 kΩ), 4.3 (31), 15 left |
| 5 | BOJACK 600 pcs, 15 values 10 pF–100 nF, [B07P8N8BW9](https://www.amazon.com/dp/B07P8N8BW9) | $12.99 | first pick: 575 ratings, 4.7, but only 100 nF is used and it arrives Nov 30–Dec 1 |
| 5 | wellchild 270 pcs, 24 values 10 pF–10 µF, [B0HLK8D8TT](https://www.amazon.com/dp/B0HLK8D8TT) | $8.99 | arrives Nov 28, includes 1–10 µF, but only 2 ratings |
| dropped | LAMPVPATH 12 pcs 2 × 8 cm, [B07JFBSGK3](https://www.amazon.com/dp/B07JFBSGK3) | $6.99 | was in the first pass; dropped, 5 × 7 cm boards are on hand |
| dropped | ELEGOO 32 pcs, 5 sizes incl. 2 × 8 cm, [B072Z7Y19F](https://www.amazon.com/dp/B072Z7Y19F) | $11.99 | 4.8 (2,077), but arrives Dec 1–4 and has fewer 2 × 8 boards |
| dropped | Eagles 10 pcs 2 × 8 cm, [B09LYW7VZZ](https://www.amazon.com/dp/B09LYW7VZZ) | $11.99 | seller doesn't ship to the delivery address |
| dropped | LEGLO 12 black adhesive felt sheets, [B07BF7VMW1](https://www.amazon.com/dp/B07BF7VMW1) | $7.99 | was in the first pass; dropped, felt is on hand |
| 6 | TAODAN 10 pcs, [B0DKW64GQP](https://www.amazon.com/dp/B0DKW64GQP) | $7.99 | same price, 4.2 from 3 ratings, 5 left |
| 6 | 10 pcs, Shenzhen Ruidisheng, [B0HFCFVQRD](https://www.amazon.com/dp/B0HFCFVQRD) | $6.99 | $1 less, no ratings |
| 6 | Juried Engineering 5 or 10 pcs, [B08FHD994N](https://www.amazon.com/dp/B08FHD994N) / [B08FHCQSBW](https://www.amazon.com/dp/B08FHCQSBW) | $19.98 / $24.98 | doesn't ship to the delivery address; 2–3× the price |
| 6 | Adafruit ADA1787 (1 chip), [B00XW2L39K](https://www.amazon.com/dp/B00XW2L39K) | — | currently unavailable |
| 6 | 5 with DIP sockets, [B0HBD2RCPM](https://www.amazon.com/dp/B0HBD2RCPM) | $8.99 | arrives Jan 2–18 |

### Stress test (2026-11-24)

Everything on Amazon comes in packs, so each line costs $6–10 however few parts it holds; the
parts on the perfboard are worth about $2. Line by line:

| Line | Verdict | Checked |
| --- | --- | --- |
| Felt | **dropped**: felt is on hand | −$7.99 |
| Caps | **swapped**: the 15-value kit for a 100 nF-only pack, faster too | −$7.01 |
| Perfboard | **dropped**: 10 × 5 × 7 cm double-sided FR4 boards arrived 2026-11-07 (not in `stock.yaml` yet); score and snap one to ~2 × 4 cm | −$6.99 |
| Resistors | **swapped** (second pass): the 525-piece kit for 100 × 100k, p006's only value. The first pass kept the kit because the one 100k pack it checked ([B07DHGY3VG](https://www.amazon.com/dp/B07DHGY3VG), $10.58) didn't ship; EDGELEC does | −$4.50 |
| AO3401A | keep: a 20-pack ([B097NHPV3H](https://www.amazon.com/dp/B097NHPV3H)) is unavailable; an AO3400/AO3401 pack ([B0HKNS1N79](https://www.amazon.com/dp/B0HKNS1N79), $12.63) doesn't ship to the delivery address | — |
| Adapters | keep: soldering SOT-23 straight onto 2.54 mm perfboard saves $7.99 but is fiddly, and one of the two FETs is the reverse-polarity guard | — |
| 2N7000, holder | keep: cheapest that fits; the holder is the only one with a protected-cell review | — |

### After p006: what the packs leave the lab

p006 uses 11 parts out of ~370. The rest becomes general bench stock, and it only gets
reused if it's in `inventory/stock.yaml`: add each pack there on arrival, with the count p006
used in its notes.

| Pack | p006 uses | Left | Later in this lab | Limits |
| --- | --- | --- | --- | --- |
| 18650 holders | 1 | 9 | every battery piece runs on the same protected cells and chargers; wire two in parallel for twice the run time; a cell on the bench to test LEDs at 3.0–4.2 V | no switch, no cover, no protection: protected cells only; parallel only for cells at the same voltage |
| AO3401A P-FET | 2 | 98 | a reverse-polarity guard on every battery input; a high-side switch that cuts a ring, strip or sensor during deep sleep (one per load) | SOT-23 runs hot: up to ~2 A per FET. The 5 A chandelier (M4) uses the NOYITO modules (`mosfet-dual-01..02`) |
| SOT-23 adapters | 2 | 48 | any SOT-23-3 part on a breadboard or perfboard, so a battery switch can be tried on the breadboard before soldering; later parts too (AO3400, BSS138, an LDO) | 3-pin parts only |
| 2N7000 N-FET | 1 | 9 | the gate driver under each AO3401A switch; switching small loads up to 200 mA (a buzzer, an indicator LED); 3.3↔5 V I²C level shifting for a 5 V sensor | gate threshold up to 3 V, so marginal from 3.3 V (BSS138 is the usual I²C shifter); **not for LED data**: too slow at 800 kHz. That job is the 74AHCT125's |
| 100 kΩ resistors | 4 | 96 | gate pull-ups and pull-downs for every FET switch (two per switch); a cell-sense divider on every battery piece; button pull-downs (any value from 10k to 100k works there) | one value: no 220–470 Ω for LED data lines (the template says "330 Ω inline"), no 4.7 kΩ I²C pull-ups. Buy those with the project that needs them (M3 is first) |
| 100 nF ceramic | 1 | 99 | one next to every IC's supply pin (a 74AHCT125, a fuel gauge, any I²C breakout on perfboard); 10 kΩ + 100 nF button debounce; ADC filtering as in p006 | no µF values: an LDO or boost converter later needs 1–10 µF ceramics. The 1000 µF electrolytics (`cap-1000uf-01..10`) cover strip inputs |

What this means for the cart (superseded on 2026-12-05: the spec now needs 100 Ω too, so the
ELEGOO kit is back and the 100k-only pack goes; two holders, not one):
- **Resistors swapped** for a 100k-only pack: the kit's other 500 pieces were a guess at
  future needs. When a project needs another value, buy it with that project.
- **Everything else stays.** Each line has uses beyond p006. Swapping the cap kit lost nothing: the
  dropped BOJACK kit also stopped at 100 nF, and its pF values are for RF and crystal circuits,
  which the lab doesn't build.
- **The real gap is the 74AHCT125.** It's a maybe for p006, but M3 (p001-matrix-audio) and M4
  (p002-wheel-chandelier) both drive 5 V WS2812s, which need a level shifter (AGENTS.md §5).
  The only shifter on hand is soldered onto the OctoWS2811 with the Teensy, and the 74HC125 bag
  can't take 3.3 V inputs on a 5 V supply. **Added** (pick 6, $7.99): 10 chips, 4 channels each.
  Each needs a 100 nF cap at its VCC pin (from pick 5) and unused OE pins tied to GND.

### Holder dimensions (for the box CAD)

| Source | Length | Width | Height |
| --- | --- | --- | --- |
| Listing photo, caliper on one holder | **75.69 mm** | not shown | not shown |
| Listing "Product Dimensions" (looks like the 10-pack's bag) | 2.95 in (75 mm) | 2.36 in (60 mm) | 0.59 in (15 mm) |
| CAD defaults today | ~78 mm | ~21 mm | ~20 mm |

Length fits under the CAD's 78 mm. Width and side-wall height are not on the listing: measure one
holder (with a cell in) on arrival before the final print, and file a notch if the long walls
are over ~15.5 mm. Protected cells are a tight fit by the one review, so check that the cell
comes out without tools.

### Not bought

- Filament: both new PLAs arrived.
- Felt (sheet and pads): on hand.
- Perfboard: 10 × 5 × 7 cm double-sided FR4 boards on hand; cut one down.
- Pin headers for the adapters: `dupont-kit-01` has ten 40-pin strips.
- Maybes (AM312 PIR, a ≤220 µF capacitor): asked as one yes/no, not added. The 74AHCT125
  maybe became pick 6 for M3 and M4, then came out of the cart on 2026-12-05.
