# p006 optics: lens, diffuser or reflector? (2026-11-26)

**Verdict: no lens. First line the pot with white paper. Add a frosted clear-PETG cap only if the
20 LED dots show through the orb.**
- A ray trace of the pot ([cad/optics_trace.py](cad/optics_trace.py), table below) puts 43% of
  the bare ring's light on the visible orb. Most of the rest is absorbed by the grey concrete.
- A white paper liner on the pot's wall raises that to 61%, or 67% with two sheets. That is about
  the jump from brightness 72 to 100, at the same current.
- The liner also lights the dim band just above the rim 3.5× brighter, so the orb glows more
  evenly. It is free.
- A lens would put more light in, but aims it at the orb's top: a ±30° beam leaves the lower half
  dark, and ±15° makes a hotspot 9× the average. A 0.4 mm FDM print can't make a real lens
  anyway.
- A frosted cap hides the dots but loses 11–26% of the light, and it barely changes the spread.
- The clear PETG on hand is good enough for a cap, damp or not. Nothing to buy.

## 1. What "ideal" means (from the project docs)
| Want | Where it is written |
| --- | --- |
| More light into the orb: the scarce thing | README open issue: too dim at brightness 48. At 72, the 150 mA cap already trims it |
| An even glow, top not dark | idea note, "Big orb, small ring": "the prototype shows whether the top goes dark" |
| LED dots hardly show | HIL checklist step 3; idea note: "probably needs no diffuser" |
| Nothing visible but the orb and pot | idea note, goal draft |
| No light on the shelf | already met: the plug is solid under its socket, the pot is opaque, and the orb sits on the rim. Nothing here changes that |

## 2. Ray trace: share of LED light on the visible orb, and how evenly
The model: the ring at `ring_z` 30; LEDs with a 120° beam (APA102-2020 datasheet: Lambertian);
pot r 41 × 83 mm, grey reflectance 0.3 (assumed); orb 170 mm on the rim; white reflectance 0.8.

Bands give the irradiance on the inside of the visible glass, relative to its average (1.00 is
even), from the top down to the rim. The model's check passed: a Lambertian source at the orb's
bottom gives 1.00 in every band, the integrating-sphere result. Light that leaves a white cavity
is close to Lambertian, which is why the liner evens the glow as well as adding light.

| Option | On orb | Top 0–30° | 30–60° | 60–90° | 90–120° | 120°–rim |
| --- | --- | --- | --- | --- | --- | --- |
| Bare ring (today) | 43% | 1.54 | 1.47 | 1.41 | 0.71 | **0.19** |
| Lens ±30°, perfect | 99% | 2.28 | 2.35 | 1.42 | 0 | 0 |
| Lens ±15°, perfect | 100% | **8.88** | 1.87 | 0 | 0 | 0 |
| Printed lens ±30°, 40% lost | 60% | 2.26 | 2.36 | 1.42 | 0 | 0 |
| White collar around the ring, 45° | 52% | 1.53 | 1.47 | 1.38 | 0.72 | 0.22 |
| Foil collar, 45° | 49% | 1.36 | 1.54 | 1.47 | 0.64 | 0.20 |
| **Paper liner, wall to 5 mm under the rim** | **61%** | 1.28 | 1.30 | 1.29 | 0.81 | **0.47** |
| Same, two sheets (0.9) | 67% | 1.24 | 1.26 | 1.26 | 0.85 | 0.52 |
| Same, thin white PLA (0.7) | 56% | 1.31 | 1.32 | 1.32 | 0.79 | 0.42 |
| Liner to only 50 mm up | 47% | 1.45 | 1.42 | 1.40 | 0.74 | 0.24 |
| Liner + white collar | 66% | 1.30 | 1.34 | 1.28 | 0.81 | 0.44 |
| Thin frosted cap, no liner | 36% | 1.41 | 1.43 | 1.37 | 0.79 | 0.22 |
| Liner + thin cap (passes 85%) | 54% | 1.19 | 1.24 | 1.25 | 0.89 | 0.50 |
| Liner + thick cap (passes 65%) | 45% | 1.20 | 1.23 | 1.24 | 0.89 | 0.54 |

- Pot grey 0.2–0.4 moves the bare figure to 41–46%. Posts 26/30/34 give 40/43/47%. Orb size
  barely matters.
- The dark band sits just above the rim. The glass that gets the most light is the bottom cap
  inside the pot's mouth, and nobody sees it. The ring's direct light enters within ~40° of
  vertical and lands on the upper two thirds.
- The model ignores the chips, which scatter some light back down. The real contrast is softer
  than 0.19, but it runs the same way.
- The liner must reach almost to the rim: the wall's top does most of the work.
- Matte white beats foil. Foil adds nothing as a collar, and a mirror wall would show 20 mirrored
  dots.

## 3. What clear FDM can do optically (0.4 mm nozzle)
- **Layer lines, gaps between lines and trapped air scatter light.** Clear FDM prints come out
  translucent, not transparent. That makes a good diffuser and a poor lens.
- **A true lens or TIR cone needs optical surfaces.** Sanding alone never gets there. A resin or
  epoxy coat such as XTC-3D comes closest, with mixed results. Even a perfect lens aims the light
  wrong here (table above).

| Goal | Settings |
| --- | --- |
| As clear as FDM gets | 100% infill, aligned rectilinear, every layer in one direction; 1 wall; few top and bottom layers; 20–40 mm/s; nozzle at the top of its range; fan off; ~0.5 mm lines; dry filament; smooth plate. Single-wall vase mode gives the clearest thin shell. Then wet-sand and clear-coat or epoxy |
| Diffuser (what the cap wants) | the stock PETG profile. The textured plate frosts the bed face. Cooler, faster and more fan make a more opaque part, which diffuses more but loses more light |

**PLA or PETG:** PETG. It is clearer, and natural PLA warms the colour. PLA softens at 55–60 °C,
which is irrelevant at the ring's ~0.5 W. PETG takes up moisture faster.

## 4. Shapes
| Shape | Verdict | Why |
| --- | --- | --- |
| Lens or TIR cone aiming up | no | concentrates light on the top (hotspot) and needs a finish FDM can't give; the hook hangs 8 mm above the ring, where the beam would go |
| Light pipe into the glass hook | no | the hook is already a clear glass rod, and aiming at it is what a lens does |
| Frosted cap over the ring, clear PETG | only if the dots show | turns 20 points into a soft ring of light; costs 11–26% of the light; spread unchanged |
| Reflector collar, white PLA | not worth printing | +20% alone, no help with the dark band, +5 points on top of the liner |
| White liner on the pot's wall | **yes, first** | +42% light, and the band above the rim 3.5× brighter; costs nothing |

## 5. Filament
- **The clear PETG on hand works for the caps.** Damp PETG pops, strings and traps bubbles.
  Bubbles only add diffusion, and strings on a 3 g hidden part are cosmetic. Damp filament would
  ruin a lens, but there is no lens.
- **If it pops hard or prints brittle:** it needs drying (Bambu: 65 °C for 8 h in a forced-air
  oven). With no dryer, buy one only when PETG becomes a regular material, not for this test.
- **If it is the 2023 refill:** it needs a Bambu reusable spool to feed (an emptied one works).
- **The liner needs no filament.** Use white printer paper, or white card or a white
  polypropylene folder to make it last. The ring stays under 0.5 W, so heat is no issue. A
  printed white PLA liner would be worse: a thin wall lets light through to the grey behind it.

## 6. Test plan (about 20 minutes; steps 1–3 print nothing)
Set-up:
- Ring on its post in the pot, orb on, room dim.
- One pattern for every photo (glow is the steadiest).
- Phone on a fixed stand, no flash, exposure locked (iPhone: press and hold on the orb until
  "AE/AF LOCK").
- Two views for each step: **side**, at orb height, and **top**, from ~50 cm above the orb.

1. **Baseline:** both photos.
2. **Paper liner:**
   1. Cut a strip of printer paper 279 × 75 mm: the long edge of a letter sheet. The pot's
      inside is ~258 mm around, so the strip overlaps.
   2. Roll it and drop it in, so it springs open against the wall.
   3. Its top edge must stay a few mm below the glass, so the orb still rests on the rim.
   4. Take both photos. Expect a brighter orb, with the band just above the rim no longer darker
      than the top.
   5. Optional: a second strip inside the first.
3. **Dots:** in the top photo, can you see 20 points through the glass?
   - No: keep the paper (or white card) and stop here; the caps are not needed.
   - Yes: go to step 4.
4. **Caps:**
   1. Print the coupon plate below (~10 g).
   2. Drop each cap on the seat: the notches go over the ring's tabs.
   3. Lower the orb slowly. The hook must not touch the cap; the model leaves 2 mm at the 30 mm
      post.
   4. Take both photos for each cap.
   5. Keep the thinnest cap that hides the dots; each thicker cap dims the orb a little more.
5. **Write it down:** the README status line, and `docs/lessons.md` if anything surprised you.

## 7. Coupons: [cad/p006_optics.scad](cad/p006_optics.scad)
![a cap lifted off the seat](cad/png/optics-seat.png)
- **Plate:** [p006-optics_coupons.stl](cad/stl/p006-optics_coupons.stl), three caps, ~10 g of
  PETG.
- **Thicknesses:** disc 0.6, 1.2 and 1.8 mm, with 1, 2 and 3 notches on the lip to tell them
  apart. A 3 mm air gap over the LEDs blurs their 3.8 mm spacing.
- **Fit:** the skirt stands on the seat ledge and the arms, notched over the tabs; a lip over the
  seat plate keeps it centred. The ring and seat parameters are copies of `p006_parts.scad`'s,
  with the same names and defaults.
- **Hook check:** the model stops if a cap's top comes within `hook_clr` (2 mm) of the hook tip
  (`hook_tip` 38). At the 34 mm post, no cap fits.
- **Previews:** [coupons](cad/png/optics-coupons.png), [section with the paper liner](cad/png/optics-section.png).
- **Print settings** (Bambu Studio, A1 mini):
  - Filament: the spool's PETG preset ("Bambu PETG Basic" or "Generic PETG").
  - Process: "0.20mm Standard @BBL A1M", no supports, no brim.
  - Plate: textured PEI, disc face down as exported. That face comes out frosted, and it faces
    the orb.
  - Let the plate cool before flexing the caps off.

## Sources
- Clear FDM settings: [MatterHackers](https://www.matterhackers.com/about/how-to-3d-print-clear-filament-for-better-transparency), [QIDI](https://qidi3d.com/blogs/guides/tips-for-3d-printing-with-transparent-filaments), [Flashforge PETG guide](https://wiki.flashforge.com/resource/pictures/filament/petg_usage_guide.pdf); FDM is only semi-translucent: [Formlabs](https://formlabs.com/eu/blog/3d-printing-transparent-parts-techniques-for-finishing-clear-resin/)
- Lenses and finishing: [MIT thesis on clear FDM](https://dspace.mit.edu/handle/1721.1/144942) (only a resin coat made it clear), [UCSD](https://knit.ucsd.edu/digital/2017/10/05/transparent-3d-prints) (sanding is not enough), [XTC-3D](https://www.smooth-on.com/products/xtc-3d/), [taulman t-glase + XTC-3D](https://3dprint.com/29292/taulman-hacks-clear-t-glase-3d-printing-material/)
- Diffusers: [Bambu forum, LED diffuser](https://forum.bambulab.com/t/led-diffuser-using-transparent-pc/185469) (thin is better; cooler and faster is more opaque), [MakerWorld diffuser](https://makerworld.com/en/models/1965637-photography-led-light-diffuser) (clear PETG shifts the colour least), [QIDI lamp shades](https://qidi3d.com/blogs/print-lab/translucent-filaments-heat-safe-lampshades) (PLA 55–60 °C)
- LED beam: [APA102-2020 datasheet](https://static.rapidonline.com/pdf/75-1191_v1.pdf) (2θ½ = 120°). Even light from a Lambertian source on a sphere: [Labsphere](https://labsphere.com/wp-content/uploads/2021/09/Integrating-Sphere-Theory-and-Applications.pdf), [Wikipedia](https://en.wikipedia.org/wiki/Integrating_sphere)
- Grey concrete reflects much less than white: [LBNL, Levinson and Akbari](https://www.osti.gov/biblio/817626)
- Wet PETG: [Polymaker wiki](https://wiki.polymaker.com/printing-tips/common-printing-issues/wet-filament), [MatterHackers](https://www.matterhackers.com/about/wet-filament-heres-how-to-fix-it), [Polymaker on modern PETG](https://polymaker.com/why-modern-petg-handles-drying-and-moisture-better-than-the-petg-you-remember/), [Bambu drying](https://wiki.bambulab.com/en/filament-acc/filament/petg-hf-unfinished-drying) (65 °C, 8 h)
