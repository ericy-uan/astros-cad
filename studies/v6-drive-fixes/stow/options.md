# V6 stow catch: options data (no design chosen)

Written 29/12/2026. Nothing here is bench tested. Tags: **[G]** measured from the V5 export STLs or project CAD files, **[P]** from project calculation files, **[S]** sourced (link), **[C]** calculated by me, **[A]** assumed.

## 1. The requirement in numbers

| Item | Value | Basis |
|---|---|---|
| Leg mass (arm + sole + magnet) / CG from hinge | 1.605 g / 14.47 mm | [P] drive_budget.py |
| 20 g sideways moment per leg / 20 g axial | 4.55 / about 2.6 N mm | [P] |
| Holding moment needed (2x) | **9.11 N mm** | [P] results.txt |
| Same as force at Z42 (31.5 mm above hinge) | 0.289 N | [P] |
| Same as force at Z30 / Z20 | 0.47 / 0.96 N | [C] |
| Release ceiling, book SG90 (154.5 N mm stall) at 2x | 10.8-10.9 N mm = **0.344 N at Z42** | [P] v6_no_ring.txt section 7 |
| Release ceiling, SG92R (214.5 N mm) | 16.0 N mm = 0.507 N at Z42 | [P] |
| Release ceiling, weak clone SG90 (103 N mm) | 6.5 N mm = 0.207 N: **below the holding minimum, so no catch works at 2x/2x** | [P] |
| Allowed spread, hold to release | book SG90 1.19 : 1 (about +/-9 %); SG92R 1.75 : 1 (about +/-27 %) | [C] |

**Main finding:** with a book SG90 the window is about +/-9 %. None of the friction, flexure or magnet estimates below holds that untuned. It needs per-leg adjustment and a force measurement, or the SG92R, or a catch whose holding force does not set the release force (servo-released, concept E).

Things that move the numbers:
- Release force depends on the three catches in total. Their ceilings assume all three break away together.
- The drive model assumes the catch force fades to zero over 2 degrees of leg swing [A in P]. 2 degrees at Z42 is 1.1 mm of travel, mostly radially outward and slightly upward (0.55 mm per degree radial) [C]. A magnet or a long ramp may not fade like this; then re-run the torque model.
- **Mass added to the leg raises the requirement.** Extra holding moment at Z42 (2x, 20 g): 2x1 magnet +0.30, 3x1 magnet +0.66, 4x2 magnet +2.3, M2x3 grub screw +0.6, M3x4 grub screw +1.7 N mm [C, masses A]. A 4x2 magnet in the arm uses up more than the whole SG90 window. Put magnets on the shell side.
- Hinge springs that open add directly to the holding requirement (hold = 2 x (20 g moment + spring moment at 0 deg)) [C].
- School 20 g is quoted as a launch figure; landing shock is estimated at 100-340 g (buildability.md) [P]. The stow catch is not sized for that.

## 2. Geometry available (stow space: Z36 and above, near the slots)

From `Astros V5 routing.zip`, leg 01 frame [G]:
- Arm: x 25.5 to 30.5, y -3 to +3, plain rectangle up to about Z41, rounded above, top Z46.
- TPU sole: x 26 to 31.6, y +/-3, Z41.5 to 47.1.
- Shell: bore R30.15, outer R32.05. Slot half-width 3.4, top Z47.6.
- So the side gap is 0.4 mm per side and the gap above the sole is about 0.5 mm.
- Inboard of the arm (x < 25.5, Z36-46) the export holds no part. Payload and wiring are not modelled, so **check with whoever owns that volume**. A shell bracket would leave the wall at |y| > 3.4 and reach in behind the arm, about 5-7 mm of cantilever [C].

## 3. Concepts

### A. PETG (or PA6-GF) printed flexure with bump, on the shell, into an arm notch
Cantilever: k = 3EI/L^3, strain = 1.5 t d / L^2. E = 1.65 GPa [S: Prusament PETG flexural modulus 1.6-1.7 GPa, [TDS](https://cdn.shopify.com/s/files/1/1745/6181/files/PETG_TechSheet_ENG.pdf), from search extract]. All [C]:

| L x b x t, preload deflection d (mm) | Normal force N | Strain | force at d -/+0.15 | force at t -/+0.15 |
|---|---|---|---|---|
| 10 x 5 x 0.8, 0.35 | 0.37 | 0.42 % | 0.21-0.53 | 0.20-0.62 |
| 15 x 5 x 0.8, 0.7 | 0.22 | 0.37 % | 0.17-0.27 | 0.12-0.37 |
| 20 x 5 x 1.0, 0.9 | 0.23 | 0.34 % | 0.19-0.27 | 0.14-0.35 |
| 18 x 4 x 0.8, 1.0 | 0.15 | 0.37 % | 0.12-0.17 | 0.08-0.24 |

- Pull-out force = N x (tan a + mu)/(1 - mu tan a). Factor at mu 0.15/0.25/0.35: a=20 deg 0.54/0.68/0.82; a=30 deg 0.80/0.97/1.16; a=45 deg 1.35/1.67/2.08 [C]. Friction alone gives about +/-18 %. No trustworthy measured PETG-PETG mu was found [A]; [one study measures printed PETG friction](https://tribology.rs/journals/2024/2024-1/9-1546.pdf), values not read.
- 0.15 mm errors: thickness dominates (force goes as t^3). Print with the bending direction across perimeters in the XY plane so layers are not peeled [A, general practice]. 0.8 mm is two 0.4 lines.
- Creep: a loaded-while-stowed flexure relaxes. Short-term data only: printed PETG under 50 % of strength gained up to about 1 % (X) / 0.6 % (Y) strain in 5 h ([MDPI Polymers 17(15) 2075](https://www.mdpi.com/2073-4360/17/15/2075)). Stresses here are only 6-7 MPa, but **no long-term preload-retention figure for a PETG snap was found**. It can be designed with zero rest stress (bump sits in notch unbent; it bends only on release), which avoids creep loss; then d is the bump engagement.
- Fatigue: strain 0.4 % over 30 cycles is very low [A]. **No trustworthy PETG snap-fit cycle data found.**
- Temperature: PETG softens around 70 C [A; standard-grade HDT not confirmed]. PA6-GF creeps less when dry but absorbs water; no data collected, and a 0.8 mm GF beam with a 0.4 nozzle prints poorly [A].
- Tune: grub screw behind the beam or behind the notch (M3 pitch 0.5, quarter turn = 0.125 mm), file the bump, or print a set of bump heights 0.1 apart.
- Mass/price: under 0.3 g per leg, pence [A].

### A2. Music-wire cantilever (printed mount, bent wire end as the bump)
Same layout as A, with steel. E = 190 GPa [S: [MakeItFrom A228](https://www.makeitfrom.com/material-properties/ASTM-A228-SWP-A-K08500-Music-Wire)]. All [C]:

| dia x L, d (mm) | N | stress MPa | N at d -/+0.15 |
|---|---|---|---|
| 0.5 x 15, 0.7 | 0.36 | 443 | 0.29-0.44 |
| 0.5 x 20, 1.2 | 0.26 | 430 | 0.23-0.30 |
| 0.4 x 15, 1.0 | 0.21 | 510 | 0.18-0.24 |
| 0.6 x 20, 0.8 | 0.36 | 340 | 0.30-0.43 |

- Tensile strength about 2200-2600 MPa ([ASTM A228 extract](https://cdn.standards.iteh.ai/samples/96199/a4bab791d99946ecbc1334ff30d89f58/ASTM-A228-A228M-16.pdf), 0.5 mm row not read); fatigue strength 1280 MPa quoted without conditions (MakeItFrom). No creep concern at these stresses [A]. Creep is then only in the printed mount.
- Force is very insensitive to print error because d is large and the wire diameter is factory-made.
- Parts: [K&S 0.5 mm x 1 m music wire, pack of 5, about GBP 5.95](https://nexusmodels.co.uk/products/k-s-0-5mm-x-1m-music-piano-wire-5-pack-kns3940).
- Tune: bend the wire, slide the clamp (force goes as 1/L^3), or screw stop. Safety: wire ends near the cords and lines need covering.

### B. TPU 85A detent (bumps on the slot walls or a TPU pad into an arm dimple)
- NinjaFlex: tensile modulus 12 MPa, 85A, HDT 44 C at 0.45 MPa ([TDS](https://ninjatek.com/wp-content/uploads/NinjaFlex-TDS.pdf)). Compression set for another 85A (Ultrafuse) 26 % at 23 C/72 h, 52 % at 70 C/24 h, ISO 815 ([TDS](https://www.dream3d.co.uk/wp-content/uploads/2022/12/Ultrafuse_TPU_85A_TDS_EN_v2.5.pdf)).
- Meaning [C]: a bump held squashed may lose about a quarter of its squeeze in days. With 0.4 mm side gap per side, a bump must bridge 0.4 plus engagement; side-wall friction on both faces gives force 2 x mu x N.
- Force prediction: **no trustworthy method or number**. TPU friction and printed-TPU stiffness vary widely; a bump's force is highly nonlinear with 0.15 mm [A]. Test coupons only.
- Sits in the 0.4 mm slot gap, so also check sand/dirt, and that it adds no drag after 2 degrees (the slot walls stay alongside the arm through early swing) [A].
- Price: TPU already in the BOM (soles). Tune: swap inserts of different bump height.

### C. Magnets (normal pull as the arm leaves)
Force estimates: uniform-magnetisation surface-charge integral [C]. Check: 3x1 at contact gives 1.99 N against 1.86 N rated; 4x2 gives 4.85 against 4.12, so treat as +/-20 %. "Steel" means a thick, large steel face; a small grub screw will give noticeably less [A].

| gap mm | 2x1 to steel | 3x1 to steel | 4x2 to steel | 3x1 pair | 4x2 pair |
|---|---|---|---|---|---|
| 0.3 | 0.41 | 0.90 | 2.64 | 1.37 | 3.61 |
| 0.6 | 0.17 | 0.44 | 1.55 | 0.90 | 2.64 |
| 0.9 | 0.08 | 0.24 | 0.97 | 0.62 | 2.00 |
| 1.2 | 0.04 | 0.14 | 0.63 | 0.44 | 1.55 |
| 1.5 | 0.02 | 0.09 | 0.43 | 0.32 | 1.22 |
| 2.0 | 0.01 | 0.04 | 0.24 | 0.20 | 0.84 |
| 3.0 | 0.00 | 0.01 | 0.09 | 0.09 | 0.43 |

For about 0.32 N with +/-0.15 mm gap error [C]:
- 3x1 to steel, gap about 0.75: roughly +40 % / -25 %.
- 4x2 to steel, gap about 1.75: roughly +20 % / -15 %.
- 4x2 pair, gap about 3.5: roughly +/-10 % (but a magnet in the arm adds +2.3 N mm, see section 1).
- Bigger magnet at a bigger gap is less sensitive.

Other points:
- No creep, no wear if there is a non-contact gap, no friction dependence. Releases whatever the print error, provided force stays under the ceiling.
- Force decays over travel: at 4x2-to-steel, moving from 1.75 to 2.85 mm (2 degrees) still leaves about a third of the force [C]. This is close to the model's fade assumption but not equal to it.
- Tune: M3 steel grub screw in the arm as the target, or magnet on a screw in the shell. Steel in the arm adds mass (section 1); M2x3 is +0.6 N mm.
- Rated temperature 80 C. Sizes [S]: [3x1 N48, +/-0.1, about 1.9 N, EUR 0.22 each in 20s](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-3mm-1mm_S-03-01-N); [4x2 N45, +/-0.1, about 4.1 N, EUR 0.26](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-4mm-2mm_S-04-02-N) (UK delivery not confirmed); [first4magnets 4x2 N35, GBP 6.10 listing](https://www.first4magnets.com/product/4mm-dia-x-2mm-thick-n35-neodymium-magnet-038kg-pull-19727). [Grub screws, about GBP 1 per small pack](https://www.westfieldfasteners.co.uk/A2_ScrewBolt_GrubCup_M3.html): A2 stainless is **barely magnetic**, so buy plain or black steel as the target.
- Check for a magnetometer/compass on board [A]. The hub already carries a lock magnet (not my space); check they do not interact.

### D. Bought ball spring plunger
- [Vital Parts 3 mm press-fit](https://www.vital-parts.co.uk/press-fit-spring-plunger/14227-ind100): 4 N initial, 9 N full, GBP 0.66. At Z42 that is about 10x too strong [C].
- [Te-Co M3 threaded](https://catalog.te-co.com/ko/printitem/ball-plungers/ball-plungers-hexagon-socket-metric/69301x): about 1.5 N initial (UK stock/price not confirmed). Only usable near Z18-20 (about 0.96 N needed) with a shallow ramp, which is **outside the stow space** and close to the lock cup.
- **No plunger with 0.2-0.5 N was found.** Home-made version (2 mm ball + small spring): a [3 mm OD, 0.32 wire spring, 0.19 N/mm](https://www.flexosprings.com/stock-springs/compression-springs/m063306) preloaded 2 mm gives 0.38 N [C] (price not found). More parts, about 7 mm radial depth needed.

### E. Servo-released positive latch (force does not set release torque)
The holding latch is positive (pin or hook), so creep and print error hardly affect the holding force.
- E1 lanyard from the drum: the servo first turns the unused way or through a dead band while a second thread pulls a pin or hook at Z42, then drives the leg cords. V6 command is about 87.5 deg of about 160 available [P], so there is spare angle, but drum and cord path belong to **cords**, and V6 currently has no lost motion. A single-direction drum cannot retract slack cords harmlessly without a check that they do not jump the drum.
- E2 central ring or cam lifted by the drum releasing three hooks: the drum is at Z5.8 and the hooks at Z42, so it needs about 36 mm of pushrods. Several parts.
- E3 second micro servo: simplest to reason about, but +9 g, about GBP 4, one more PWM channel.
- Hook pull force: a few tenths of a newton at most if the hook face is square [A]; 2x20 g load on the hook is only about 0.29 N.
- A jammed latch keeps a leg shut. The break link lets the other legs open [P].
- Manual reset: needs the hook sprung back, so it brings a small flexure or spring anyway.

### F. Closing spring or over-centre spring at the hinge
- Plain closing spring or elastic of 9.11 N mm: it acts through the whole 135 deg, so it adds to the drive load everywhere. The adverse peak (86.5 N mm, with 12.4 N mm of catch in it [C]) would rise by at least the spring's 3-leg torque. The project scan already showed even 0.5 N mm/rad closing springs raising the peak [P]. **Poor on these numbers.**
- Over-centre (tension spring whose line crosses the hinge part-way): holds closed and pushes open near 135 deg. Arm length must be about 3.6 mm for 2.5 N [C]. The hinge zone is used by the lock pin and drum, so it is **not inside the stow space**. Closing moment before the crossover still loads the servo.
- Torsion springs: the 0.3 mm side gap cannot take ordinary coils (project note) [P]. No suitable stock UK part with a price was found.
- Bands and elastic lose tension in storage [A; no data collected].

## 4. Hinge springs, last few degrees, holding on the stop

Data only:
- [P] V6 torque notes say **use no hinge springs**; all legs get home under cord pull in every non-jam case. The CAD export still contains Torsion spring A/B/C [G]; their real moment is not specified.
- [P] Gravity on a leg at 135 deg is 0.16 N mm (helps if upright, opposes if inverted) [C]. Air load from `hinge.csv` **opposes** opening at 135 deg: 1.23 N mm at 15 m/s nominal, about 2.2 with the 1.8 adverse factor; 2.47 at 90 deg nominal.
- [C] While powered, the servo command goes past the taut angle (87.5 deg vs 84.6 taut, 6 N/mm link). About 2.9 deg x 7.5 mm = 0.38 mm of link stretch, about 1.9 N, about **9 N mm holding each leg on its stop**, about 4x the adverse air load. A 0.08 mm cord length error and 1 deg dead band reduce this.
- Unpowered after opening: only servo gear friction and the lock pin resist folding. **No measured SG90 unpowered backdrive torque was found** ([forum question only](https://forum.pololu.com/t/how-to-calculate-the-back-driven-torque-of-a-servo/11701)). Treat it as zero; the lock pin must hold.
- If an opening assist is wanted anyway, every 1 N mm of opening spring adds 2 N mm to the required catch force [C], which closes the book-SG90 window.

## 5. Tolerance, price, testing

- Desktop FDM accuracy is typically about +/-0.1 to 0.3 mm ([review](https://iris.unitn.it/retrieve/aaecc8a0-0420-472b-9a40-4d43d7df5e0b/Material%20Design%20%20%20Processing%20Communications%20-%202026%20-%20Gebre%20-%20Influence%20of%20Geometry%20and%20Size%20on%20Precision%20and%20Accuracy%20in.pdf), from search extract). So 0.15 may be optimistic for an untuned feature.
- Servos [S]: [SG92R GBP 4 at Pi Hut](https://thepihut.com/products/servo-motor-sg92r-micro) (sale price); [SG90 GBP 4](https://thepihut.com/products/towerpro-servo-motor-sg90-digital). Moving to the SG92R is the cheapest way to widen the window, if servo ownership agrees. Its stall figure is still a catalogue value.
- All concepts are well under GBP 10 for three legs [A].
- Force measurement for any concept: pull the arm at Z42 radially with thread over a pulley and add coins or water. 0.289 N = 29.5 g; 0.344 N = 35 g; 0.507 N = 52 g [C]. Kitchen scales with 0.1 g steps also work [A]. Repeat after 30 cycles and after a week stowed.

## 6. Comparison (facts, no choice)

| | A printed flexure | A2 wire | B TPU | C magnet | D plunger | E servo latch | F spring |
|---|---|---|---|---|---|---|---|
| Force spread from 0.15 mm | large (+/-25-60 %) | small-medium (+/-13-22 %) | unknown | medium (+/-10-40 %) | medium | little effect | small |
| Creep risk | low only if unstressed at rest | very low | high | none | very low | low | medium |
| Friction dependence | yes | yes | strong | none | yes | little | none |
| Added parts per leg | 0-1 | 1 + mount | 0-1 | 2 (magnet, screw) | 1-3 | 2 or more plus linkage | 1-2 |
| Fits stow space | yes | yes | yes | yes | not with parts found | needs cords space | no |
| Tunable after printing | screw/file/reprint | bend/slide | swap insert | screw | screw depth | not needed | limited |

## 7. Not found / not verified

- PETG or PA6-GF long-term creep or relaxation for a printed snap; PETG snap-fit cycle life; PA6-GF data.
- Any predictive data for a printed TPU detent.
- A bought plunger in the 0.2-0.5 N range.
- SG90 unpowered backdrive torque.
- Real pull of a small magnet on a grub screw (measure it).
- Most web figures above come from search extracts, not full datasheet reading; confirm before relying on them.

## Notes on other people's space
- E needs the drum/cord path (**cords**). D near Z18 would crowd the **lock** cup. F needs the hinge area (**lock**/**support**). Nothing has been taken.
- The inboard volume behind the arm at Z36-46 is not in the CAD export; confirm it is free before adding a bracket.
