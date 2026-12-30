# Leg open lock: options and data (no design chosen)

29 Dec 2026. Nothing here was bench tested or checked in Onshape. Tags: **M** measured from the V5 STL export (`measure.py`, `measure2.py` in this folder; V6 arm and shell assumed unchanged), **S** sourced, **C** calculated, **A** assumed.

## 1. Magnet claim: confirmed

| Item | Value | Tag |
|---|---|---|
| Pin, export pose | y -9.3 to -3.0 (head -9.3 to -8.5), tip flush with arm face | M |
| Magnet Ø2 x 1 in socket B | y -0.2 to 0.8 | M |
| Tip to magnet gap | **2.8 mm** | M |
| Pull, Br 1.38 T, B = 0.0175 T at 2.8 mm | 0.2 to 1.9 mN (`results.txt`); a generous long-rod estimate gives about 5 mN | C |
| Pin weight | 1.2 mN (15.4 mm3 steel) | M, C |
| Friction from the cross keeper on the pin head | 9.5 to 12.4 mN (keeper spring 27-35 mN x 0.35) | C, A (note in `review/access.py`) |

Pull is below the friction, and at 1-5 g gravity or acceleration along the pin also beats it. The magnet cannot be relied on, and nothing else pushes the pin. **The legs do not lock in V5/V6 as modelled.** Once the pin is in, the magnet gap closes to 0.8 mm, but it never gets there.

Without a lock the only closing resistance is the cord: 128 N mm / 4.7 mm = 27 N at 5 g equal share (C), above the 4.5-8 N nylon link. Unpowered SG90 backdrive torque: no trustworthy number found. A hinge spring would need 130-500 N mm: not credible in this space (A).

## 2. Geometry that any lock must fit (M)

- Socket B: Ø1.6, at 2.83 mm from the hinge, face at y -3. Hub radius 4.5 (ligament outside the hole 0.87).
- Stow side (socket A) is **already blank**: solid face y -3 to -0.2 with the plug behind it. The plug does no mechanical work.
- A probe along the pin axis, legs 0 to 119 deg, meets solid face at every 1 deg. The first missing face is at 120 deg, which is socket B arriving. A flat pin with 0.05 clearance can only fully enter within about +/-1 deg of 135.
- Cheek between pin and arm: y -6.0 to -3.3 (2.7 long), hole about Ø1.6. Arm side gap 0.3. So the pin is in shear with almost no overhang.
- Cup pocket ends y -9.5. Withdrawn head back face is at -9.3: **only 0.2 mm for a spring**; 2.2 mm when engaged. No part vertices found at x22-31, y -16 to -10.3, z8-18; bore wall at y -15.3 (outer -18.6). The lock region allows y -12.
- +y side of the station (y 6 to 12, z 2.6-18): no parts found.
- Open leg: sole contact x 48.4-54.3, lever **20-26 mm** from hinge. Stop top Z4.71, contact about 7 mm from hinge. Ground load tries to close the leg, so the stop takes none of it and the lock takes all of it.
- Open leg inside the bore is only the round hub; the flat inner face of the arm starts at about r32.4. A catch inside the can cannot hook over the arm beam; it has to act on the hub (hole or notch).

## 3. Loads (C)

Lever 24.5 (A, matches `results.txt`). Mass 0.32 kg for equal share, 0.35 kg for one leg. Pin at r 2.83.

| Case | Foot N | Hinge N mm | Force at r2.83 N | Force at r4.5 N | Ø1.5 shear / bearing (L 2.0) MPa | Ø2 shear / bearing MPa |
|---|---|---|---|---|---|---|
| 5 g, equal | 5.2 | 128 | 45 | 28 | 26 / 15 | 14 / 11 |
| 20 g, equal | 20.9 | 512 | 181 | 114 | 102 / 60 (63 with L 1.9) | 58 / 45 |
| 5 g, one leg | 17.2 | 420 | 149 | 93 | 84 / 50 | 47 / 37 |
| 20 g, one leg | 68.7 | 1680 | 594 | 374 | 336 / 198 | 189 / 149 |

- **20 g on one leg is beyond the printed parts whatever the lock is.** Arm beam 6 wide x 5: about 57-67 MPa bending. Hinge axle Ø2 in two 2.7 cheeks: about 55 MPa bearing at ~600 N.
- 20 g is the school's launch figure, not a landing figure. `buildability.md` puts landing at about 100 g (soft) to 340 g (hard). No lock here survives that rigidly; something will yield or break first (A).

## 4. Tolerance and early drop (C)

- 1 deg at r2.83 = 0.049 mm. Present 0.05 radial clearance = +/-1.0 deg window and about that much play.
- To accept +/-0.1 mm **and** 1 deg needs about 0.15 mm tangential allowance (about +/-3 deg of leg play). A radial slot only absorbs radial error.
- Cord 0.08 mm long = leg 1 deg short; 1 deg servo dead band = 1.3 deg leg. The servo should over-travel into the stop (link compliance).
- Ways to get both: match-drill socket B through the cheek hole with the leg held on its stop (also removes print error); or lead-in chamfer on the hole plus 0.3 chamfer on the pin, keeping at least 1.2 cylindrical engagement (a cone under load can cam the pin out).
- FDM holes print undersize; one user measured about 0.27 mm in PETG ([Bambu forum](https://forum.bambulab.com/t/improving-dimensional-accuracy-on-bambu-lab-h2d-with-petg-hf/159931?page=3), single printer). Drill or ream all pin holes.

## 5. Concepts

### A. Spring behind the existing pin
Pin rides on the blank hub face and drops into socket B.
- Space: deepen the pocket from y -9.5 to about -10.8 and move the cup back to no further than -12. Spring solid about 1.2.
- Example spring (C, not a bought part): stainless wire 0.2, mean Ø2.6, 4 active coils, OD 2.8, G 69 GPa: **0.20 N/mm**, free 4.0; 0.5 N at 1.5 long (withdrawn), 0.1 N at 3.5 (engaged); shear about 450 MPa. A conical spring goes flatter (solid about 0.3); `results.txt` proposes wire 0.15, 0.31/0.10 N, 647 MPa.
- Face friction 0.3 x 0.5 N x 2.83 = 0.4 N mm (A for mu). 20 g on the pin = 24 mN, so it holds with power off.
- Early drop: socket B is the only opening on the path (M).
- Strength: table above, Ø1.5 or Ø2 at r2.83. Ø2 leaves 0.6-0.7 ligament and needs larger holes and a new head.
- Parts per leg: pin, spring, cup, seat. **Removes** magnet, plug, cross keeper, keeper spring, bushing, keeper barrel.
- Cross keeper: with a spring it is not needed to hold a straight pin in shear. If kept, it becomes a positive anti-backout lock (drops 0.65 behind the head) but must also be released at reset.
- **Reset by hand is the weak point**: the pin must be pulled toward -y, inside the can. Options (none checked): thread tied to the head and led out through a small wall hole; a long pin tail to a recessed wall hole used as pull tab and "locked" indicator (check r33: at x26, |y| must stay under 20.3); reach through the slot with a hooked wire.

### B. Printed snap latch (cheek tongue with nib into the hub)
- Room: cheek 2.7 thick, about x24.5-31.7, up to about z18 (M). Cantilever 8-10 long.
- Strain 1.5 t y / L^2 with t 1.0, y 0.8: 1.2 % (L 10), 1.9 % (L 8). Force (b 4, E 1.5 GPa) about 1.2 N at L 10. Formula: cantilever snap guides ([Fictiv](https://www.fictiv.com/articles/how-to-design-snap-fit-components), after the Bayer/Covestro guide).
- Nib strength: Ø2 printed nib at 181 N = 58 MPa shear, above printed PETG. **A printed nib cannot take 20 g**, and 5 g one-leg (149 N, 47 MPa) is marginal.
- A tongue running vertically in the upright-printed shell bends across layers (weakest, about 2.5 % at yield). Run it in the layer plane.
- Variant: printed tongue used only as the spring, carrying a steel pin.
- A barb on the floor stop or wall cannot reach over the open arm inside the can (section 2). A catch outside r32 breaks the stowed envelope unless recessed in the arm (not examined).
- Creep: no load in service until landing, but a tongue held deflected for a long stow creeps. Stow it unloaded.

### C. Music wire spring latch
Wire as the spring (on a pin, or a bent end that drops into a hole or notch).
- Cantilever L 12, deflection 0.8, E 200 GPa (C): Ø0.5: 1.1 N/mm, 830 MPa; Ø0.6: 2.2 N/mm, 1000 MPa.
- Strength of music wire: about 1800-2450 MPa (S, sources disagree: [McMaster](https://mcmaster.com/spring-temper-steel-wire), [MakeItFrom](https://www.makeitfrom.com/material-properties/ASTM-A228-SWP-A-K08500-Music-Wire)).
- Price: K&S 0.5 mm, 5 x 1 m, about £5.95 ([ksmetals.uk](https://ksmetals.uk/products/kns3940)).
- Thin wire itself cannot carry the closing load in bending; the load must go wire-in-shear close to a support, or through a separate pin. Forming is by hand and repeatability is unknown. It could replace the coil in A (leaf pressing the pin head), which avoids buying a small spring.

### D. Rigid pawl into a notch on the hub rim (metal or printed pawl, spring loaded)
- Radius 4.5 instead of 2.83: **37 % less force**, and the wide tooth has more area.
- Tooth 4 wide x 1.5 (C): shear 19 MPa (20 g equal), 62 MPa (20 g one leg); face 1.2 deep: 24 / 78 MPa. Pivot Ø1.5 in both cheeks at 114 N: about 32 MPa double shear, 14 MPa cheek bearing.
- Notch position: hub material that faces inward-down when folded (about 225 deg from +x), outside the cord wrap (about -90 to +45 deg), faces up at 135. Leave the cord track at y 0 whole.
- Backlash can be taken out: a sloped back face on the notch (under about 8 deg, self holding, A) wedges up play and tolerates the stop position.
- Sketch only: strut anchored inward near (20, z17), tip rides the arm inner face x25.5 while folded and swings about 30 deg into the notch. **Space at x18-25, y +/-3 is outside the lock region (y -5 to -12)**: needs agreement, and a CAD sweep against cords, cup and servo.
- Reset: the open slot above the hub is reachable, push the pawl back with a small screwdriver. Easiest reset of the concepts, not checked in CAD.
- Parts per leg: pawl, pivot pin, spring. Removes all of pin, cup, seat, keeper, magnet, plug.

### E. Bought spring plunger replacing pin, cup and spring

| Part | Pin Ø | Stroke | Force N | Length | Price |
|---|---|---|---|---|---|
| [Halder 22060.0403](https://www.halder.com/PM/Standard-Parts/Machine-and-Fixture-Elements/Spring-Plungers/Spring-Plungers-with-internal-hexagon/22060.0403) M3 stainless | 1.0 | 1.0 | about 2.5-3 | 12, 0.9 g | not found |
| [Halder 22060.0404](https://cdn.shopify.com/s/files/1/0585/4419/3741/files/DS_22060_0404__en.pdf) M4 | 1.5 | 1.5 | 4.5-16 | 15, 1.1 g | not found |
| [Essentra 20254124](https://essentracomponents.com/en-gb/p/spring-plungers-pin-hex-socket) M4 (from search listing) | 1.5 | 1.5 | not read | 15 | about £7.51-11.55 |

- Could screw in from outside through the wall (tip y -3, 15 long, back end about -18, inside the wall): engagement adjustable, no cup or glue.
- Forces are high: friction on the hub at mu 0.35 is about 2.5-3 N mm (M3) to 4.5-16 N mm (M4) per leg, against a 9 N mm detent budget. M4 is likely too strong.
- Pins are 1.4305 (soft, free-machining stainless); Ø1.0 at 181 N = 230 MPa shear, printed bearing over 100 MPa. Engagement only 1.0-1.5.
- Reset still needs the pin pulled; no knob on these.

### Rejected or not data-backed
- Servo/cord holding with power off: cord force 27 N or more against a 4.5-8 N link.
- Stronger hinge spring or over-centre hinge: torque too high for the space (A).
- Stronger or closer magnet: at 0.8 mm only 20-190 mN (C, `results.txt`), and it cannot hold shear anyway.

## 6. Buyable pins and springs

| Item | Data | Price | Source |
|---|---|---|---|
| Dowel pin 2 x 8, DIN 6325 hardened | m6 | £0.35 ex VAT | [Fusion Fixings](https://fusionfixings.co.uk/products/m2-x-8mm-dowel-pin-hard-ground-din-6325) (search result; page fetch was rate limited) |
| Dowel pin 1.5, DIN 6325 | 1.5 x 5 listed | about $0.11 (US) | [Zoro](https://www.zoro.com/huyett-dowel-pin-hardened-m15-x-5mm-as-pl-dowmh-015-005/i/G9093029); no UK single-size price found |
| Silver steel 2 mm x 333 (cut pins) | soft unless hardened | £0.73 inc VAT | [Thomas Graham](https://www.thomas-graham.co.uk/industrial-supplies/fasteners-and-fixings/keysilver-steel/silver-steel-metric.551ssm02) |
| Stainless spring kit, OD from 2.41 | rates per kit sheet, not read | not found | [RS 684412](https://uk.rs-online.com/web/p/products/684412) |
| Lee Spring metric stock | 3 OD example is music wire, 6.1 free: too long | not found in GBP | [Lee Spring](https://www.leespring.com/product/compression-spring-lcm050aa02m-music-wire) |

No trustworthy UK price or rate was found for a spring matching concept A. A dowel pin has no head; the head would be a soldered or retained washer (A).

## 7. Printed material data

| Material | Data | Source |
|---|---|---|
| Prusament PETG printed, tensile yield | about 47 MPa flat, 50 on edge, 30 upright; strain at yield about 5 % flat, 2.5 % upright | [TDS](https://cdn.shopify.com/s/files/1/1745/6181/files/PETG_TechSheet_ENG.pdf); **decoded from a garbled text layer, check the PDF by eye** |
| Fiberon PA6-GF25 dry | XY 80 MPa, flex 134, modulus 5.4 GPa; Z 61 MPa | [TDS](https://fiberon.polymaker.com/wp-content/uploads/TDS_FIBERON-PA6-GF25_V1.1_EN.pdf) |
| Same, wet (4.6 % water) | XY 40 MPa, flex 48, modulus 1.8 GPa; Z 26 MPa | same. Outdoor or stored parts lose about half |
| PETG creep modulus, FFF | about 1150-1300 MPa at 80 % infill (thesis, via search summary, stress and time not read) | [CORE](https://core.ac.uk/works/169933231) |
| PETG friction | 0.13-0.21 printed on printed (search summary); no steel-pin number found | use 0.35 (A) |
| Snap fatigue, printed PETG/PA | **no trustworthy data found** | |

## 8. What still has to be settled by test
1. Drop a weighted leg on a printed hub and cheek sample: socket or notch bearing, ligament, axle.
2. Spring-pin engagement at 133, 135 and 137 deg, and after 50 cycles.
3. Whether a reset method really reaches the pin in an assembled can.
4. Friction drag of the chosen lock against the servo margin.
