# V6 drum support and servo joint: option data (no design picked)

Labels: **M** = measured from the V5 routing STL export with `measure.py` (this folder) and short probes of the same files. **S** = sourced. **C** = calculated by hand. **A** = assumed. Nothing is bench tested. The export may differ from the present Onshape model, and it is not the V6 script output.

## 1. What the present geometry does (check these first)

| Item | Value | Label |
|---|---|---|
| Drum (export part "Common shaft") | Z4.2 to 9.8; body radius 7.3 up to Z7.4; horn-slot ring r4.9 to 8.0 at Z7.4 to 9.8 | M |
| Drum flanges for the cord | None found below Z7.4 (plain r7.3). The .fs file draws lips to r8. Tell the cords job | M |
| Gap under drum to floor top Z2.5 | 1.7 | M |
| Centre bore | dia 2.5, open Z4.2 to 7.4 (torque note asks for 2.6) | M |
| Floor | solid Z0 to 2.5 under the axis | M |
| Horn insert | 15.6 x 4.8, Z7.4 to 10.0, dia 2.5 centre hole, **no spline socket**. It is a fit sample | M |
| Motor envelope | plain box X-22 to 11, Y±6.5, Z10.4 to 38.4. No boss or spline. 0.4 gap above the horn | M |
| Horn centre screw | **No room for its head.** Horn underside Z7.4 touches the drum's centre face at Z7.4; no counterbore | M |
| Drum retention | **None.** Horn slots are open at the top. Drum can drop 1.7 to the floor, leaving 0.7 of 2.4 dog engagement | M |
| Cradle floor contact | Only the end post X-26 to -22, Y±6.5 (52 mm2). The rest starts at Z10.4 | M |
| Servo seat / hold-down | **None.** Slot is 33 x 13, the full envelope, open top and bottom. No ledge under the ears, no screw holes seen, no cap | M |
| Cradle top | Z20.4. The .fs puts real ears at Z19.2 to 21.7 | M / from .fs |

So the servo joint needs work whether or not a drum support is added: a seat for the ears, a hold-down, a screw-head counterbore, and a real horn.

## 2. Is a support needed? Numbers

Loads from `v6_no_ring.txt` (C, friction and spring values assumed there): 0 N equal pulls, 3.24 N with one cord 0.08 out, 5.90 N with one jam and a 6.5 N link (4.40 N with a 5.0 N link).

- Moment at servo face: 5.9 x (10.4 - 5.8) = **27 N mm** (C).
- Bending stress on a 4.8 output shaft: 32M/(pi d^3) = **2.5 MPa** (C). The spline root is smaller: at 4.0 it is 4.3 MPa.
- Upper bushing reaction: if the face-to-bushing distance adds 3 and bushing span is 10 (both **A**): 5.9 x (4.6+3+10)/10 = **about 10 N** (C).
- For comparison, gear force at stall: 214.5 N mm on an output gear of radius 7 (**A**) = **about 31 N** on the same bearings (C). The jam load is about a third of it.
- Radial load rating: **none found** for SG90. A teardown note says it has no ball bearing: case plastic holds the top of the shaft, a pot bushing the bottom ([hackaday](https://Hackaday.io/page/2936), [Parallax forum](https://forums.parallax.com/discussion/comment/670472), anecdotal).
- Lean without support: bushing clearance 0.1 diametral over 10 span (A) gives about 0.06 at the cord plane. Cradle give is larger: **0.1 to 0.4** at the axis under 5.9 N (C, very rough: end post twist about 0.12, side walls alone up to 0.39; E = 4 GPa, G = 1 GPa assumed).
- A floating drum moves toward the tighter cord, which relieves unequal cord lengths (C, reasoning only). A rigid pin removes that, and the 3.24 N case assumes a rigid shaft.
- Nothing is near the drum in the cord plane (fairleads at r18, cradle post at r22), so lean would not hit anything (M).

Reading: strength data do not show that a support is *needed* for a one-off jam. There is no servo rating to prove it is not. A bench test decides it: hang about 600 g sideways (5.9 N) at the cord plane, run the servo, measure lean and current. Axial retention (section 1) is a separate, real need.

## 3. Concepts

Friction: PETG on steel, dry static force 8 N at 30 N load and about 20 N at 70 N, so mu about 0.27 to 0.29 ([Stoimenov et al. 2024](https://www.tribology.rs/journals/2024/2024-1/9-1546.pdf); different print and load range). Below uses 0.3; 0.4 adds a third. Plastic on plastic: no trustworthy number, 0.3 A.
Torque margin context: weak clone 103 N mm against 86.5 adverse peak = 16.5 spare (C, from torque file).

| | A. No radial support, thrust pad only | B. 2.5 steel pin in floor boss | C. Printed spigot on drum in floor boss | D. Ball bearing on pin, in drum | E. Rim guide arcs round drum |
|---|---|---|---|---|---|
| New bought parts | 0 (washer optional) | 1 pin | 0 | pin + bearing | 0 |
| Printed change | pad on floor, top Z4.0 | boss dia 6 x 1.5, blind hole, bore 2.6 | spigot dia 4, boss bore 4.3 | pocket dia 6 x 2.5 in drum base | arcs r7.5 ID, Z2.5 to 5.3 |
| Friction torque at 5.9 N (C) | about 0 radial | 2.2 N mm | 3.5 N mm (r2) | under 0.2 (A) | **12.9 N mm** (r7.3) |
| Over-constraint risk | none | yes | yes, a bit more forgiving | yes | yes |
| Main snag | cradle and bushing take side load | shares bore with screw head | only 1.5 engagement, or thin the floor | wall to anchor pockets only 0.4 | 1.1 band below cord at Z5.6; cord space is owned by others |

Thrust pad: any of B to E can include it. Gap 1.7 allows boss top Z4.0 and 0.2 end float. It must be under r2.2 or below the drum to stay in the support space.

### B detail
- Stack: blind hole 2.0 deep in floor (0.5 left, outside face not broken) + 1.5 boss = 3.5 embed. Glue-on 3.6 base ring unaffected (the dish ring is open to r12, so even a through hole would be seen under it).
- Pin bending, 1.8 lever above boss: M = 10.6 N mm, 6.9 MPa; deflection well under 0.001 (C).
- Plastic socket pressure p = F/(dL) x (4 + 6h/L) = **4.8 MPa** (C). Without the boss (L 2.0, h 3.3) 16 MPa.
- Pin engagement in drum: up to 3.2 (Z4.2 to 7.4), less whatever the screw-head counterbore takes from the top. A 2.0 deep counterbore leaves only 1.2 and the load plane (5.8) is then above the bore. **The screw head and the pin compete for this space.**
- Pin mass 2.5 x 10: 0.39 g (C).

### C detail
- Spigot root: shear 0.5 MPa, bending about 1 MPa (C). Blind floor recess of 1.0 would give 2.5 engagement and leave 1.5 floor.
- Print drum top face down so the spigot needs no support. Spigot and socket wear: irrelevant for tens of cycles (A).

### D detail
- MR63ZZ 3 x 6 x 2.5: Cr about 230 N, C0 about 73 to 74 N ([NSK](https://www.nsk.com/engineering/mr63mc3p6-apn.html), [Raptor](https://www.raptorsupplies.co.uk/pd/ezo/smr63zzp6mc3srl); variant may differ). Needs a 3 pin, not 2.5.
- MR52ZZ 2 x 5 x 2.5: about 188 N / 59 N ([Bambu](https://uk.store.bambulab.com/collections/top-selling-parts/products/micro-steel-deep-groove-ball-bearings), [SMB](https://www.smbbearings.com/firebrick/ckeditor/plugins/upload/Uploads/Documents/bearingpdfs/MR52ZZ-miniature-bearing-2x5x2.5mm.pdf)). Sources disagree.
- Plain bronze flanged bush 2 x 5 x 3, 50 N static ([RS 529-002](https://uk.rs-online.com/web/p/plain-bearings/0529002)) is another route on a 2.0 pin.

### E detail
Needs print clearance on a 14.6 circle and three arcs clear of three cords. Highest friction. Listed for completeness.

### Related non-support choice
MG90S metal-gear servo, £4.50 to £5.50 ([Flying Tech](https://www.flyingtech.co.uk/product/mg90s-metal-gear-micro-servo-9g/)). Whether it has an output ball bearing was **not confirmed**, and mass is higher (not sourced here).

## 4. Alignment and binding (B to E)

| Error source | Estimate (A unless said) |
|---|---|
| Pin or boss position on floor (printed as one with shell) | ±0.2 |
| Cradle glued to floor | ±0.25 |
| Servo body in cradle: body 11.8 to 12.1 wide (S) in 13.0 slot (M) | up to ±0.6 |
| Servo body in X | not located at all by the present cradle (M) |
| Root-sum-square | about 0.6 |

Radial clearance of 2.5 pin in 2.6 bore is 0.05. Cradle stiffness from section 2 is about 15 to 60 N/mm (C). A 0.3 error then preloads the joint by 4 to 15 N and a 0.6 error by 8 to 33 N, adding up to about 12 N mm friction on a 2.5 pin (C). So a fixed support only works if it **locates the servo**: fit pin, drum, horn and servo together, run it, then glue or clamp the servo. Or put the support and cradle in one printed part. Or give the bore 0.2 to 0.3 radial clearance, so it acts only as a jam stop (same friction when touching, no preload).

Print tolerance: small vertical holes come out undersize; no trustworthy figure for 2.5 found. Forum values of 0.1 to 0.4 are anecdotal ([Ultimaker](https://community.ultimaker.com/topic/28705-how-to-model-and-print-with-accurate-dimensions/), [Bambu forum](https://forum.bambulab.com/t/understanding-dimensional-accuracy-in-3d-printing/156219)). Drill the bore to size.

## 5. Floor at 20 g

The support itself sees only the drum (about 1 g, 0.2 N). If the unrestrained servo (about 11 g, [Kjell datasheet](https://www.kjell.com/globalassets/mediaassets/701916_87897_datasheet_en.pdf)) slid onto it: 2.2 N. A point load of 2.2 N at the centre of a 2.5 floor gives under 1 MPa (C, flat plate formula, edge support assumed). Not a concern. Ground strikes on the outside floor were not assessed.

## 6. Assembly order (from geometry)

1. Pin or boss in floor.
2. Drum onto it. With a tall pin, the drum must go in **before** the cradle and servo: there is only 0.6 between drum top (9.8) and cradle walls (10.4).
3. Screw horn to spline **on the bench** (screw from below).
4. Lower servo so the horn arms enter the drum slots; turn to index.
5. Fix servo in cradle, then thread and tension cords (cords job).

The centre screw cannot be reached in place: the floor is below it. It can only be reached by lifting the servo off the drum. A screwdriver hole through the floor would break the outside face (inside size limits under the glued ring only if the hole stays at r<12, where the dish ring is open; with that ring it is exposed, with a flat ring it would be covered).

## 7. Horn and dog joint

- Slot width 5.04, horn arm 4.8: **0.12 per side** (M).
- Rotational play: 0.12/7.8 = ±0.9 deg, **1.8 deg total** (C). At R7.5 that is 0.23 cord, about **2.8 deg of leg** (hub 4.7). Cords pull one way, so it is a fixed offset if calibrated or over-driven; it matters if the servo ever reverses. Compare lock window about ±1 deg (review script estimate).
- FDM error of 0.1 per face could make this a force fit or double it (A). Print a fit sample.
- Dog stress at 214.5 N mm: 2 dogs, mean r6.35, contact 2.9 x 2.4: 16.9 N each, **2.4 MPa**; one dog only 4.8 MPa (C). At 250 N mm add 17%.
- Horn arm root bending: about 7 MPa (C). Fine against PETG.
- Spline: 21 teeth, about 4.8 dia. A printed socket with a 0.4 nozzle will not reproduce the teeth reliably (A); nominal shear about 4 MPa (C) means little if teeth do not form. The supplied SG90 horn is the other option; its arm size, thickness and hub depth were **not found**, so measure it. Horns from one batch may not fit another servo.
- Horn screw: about 2 dia self-tapper, head up to 5 ([rcl.lt](https://rcl.lt/en/products/its285-self-tapping-screws-2x8-head-diameter-5mm-servo-sg90-20pcs), [Arduino forum](https://forum.arduino.cc/t/servo-arm-screw-mount-size/696481)); sources disagree. Allow a counterbore of about dia 4.5 to 5.5 and measure.
- Servo backlash: **no measured figure found**. Datasheet dead band ranges 1 to 10 us, about 0.1 to 1 deg (C at about 10 us per deg, A) ([Rapid](https://static.rapidonline.com/pdf/37-1330t.pdf)).

## 8. Holding the servo in the cradle

Loads: 2.2 N axial at 20 g; reaction torque up to 215 to 250 N mm about the output axis; 27 N mm tilt in a jam.

| Option | Parts | Notes |
|---|---|---|
| Ledges at Z19.2 under both ears + 2 self-tappers (supplied with servo) | 0 new | Seats, holds and locates. Ear hole spacing not sourced: measure. Screw pull-out in PA6-GF not sourced |
| Ledges + one cable tie over the case | 1 tie | No small holes; some slop |
| Ledges + printed snap or cap | 0 or 1 | Snap creep in nylon unknown |
| Glue | 0 | Blocks removal, which step 6 needs |

Ears 2.5 thick and ledges must be measured on the real servo. The .fs values (ears Z19.2 to 21.7) are nominal. Cradle stiffness would improve with a second floor post at the +X end; that is support space, but check it against the fairlead and cord paths.

## 9. Material data

| Material | Value | Source |
|---|---|---|
| Prusament PETG printed, tensile yield flat / upright-X / Z | about 47 / 50 / 30 MPa; modulus 1.5 to 1.6 GPa | [TDS](https://cdn.shopify.com/s/files/1/1745/6181/files/PETG_TechSheet_ENG.pdf) (text extraction was garbled; yield digits decoded, verify by eye) |
| PolyMide PA6-GF dry, XY | E 4431 MPa, strength 84.5 MPa | [TDS V5.1](https://cdn.shopify.com/s/files/1/0548/7299/7945/files/PolyMide_PA6_GF_TDS_V5.1.pdf) |
| PolyMide PA6-GF conditioned, XY / Z | E 2053 / 2593 MPa, strength 50.8 / 44.4 MPa | same. The cradle give in section 2 roughly doubles when damp |
| Creep and fatigue of these prints | **no trustworthy data found** | Loads here are brief and few; a cable tie or screw preload will relax by an unknown amount |

## 10. Price and supply

| Item | Price | Source |
|---|---|---|
| Steel dowel 2.5 x 10, bag of 25 (RS 270-524) | GBP price not obtained (page refused). 2.5 x 12 sibling £9.46 ex VAT/25 | [RS](https://uk.rs-online.com/web/p/products/270524) |
| Silver steel rod 2.5 x 333, cut with hand saw | £0.63 to £1.03 + carriage | [Protool](https://www.protool-ltd.co.uk/products/tm2500333), [Thomas Graham](https://www.thomas-graham.co.uk/industrial-supplies/fasteners-and-fixings/keysilver-steel/silver-steel-metric.551ssm02) |
| MR63ZZ | £1.60 ex VAT single, £1.25 at 10+ | [Wych](https://wychbearings.co.uk/mr63zz_miniature_bearing_shielded.html) |
| MR52ZZ | about £1.94 ex VAT (3+) | [Rapid](https://www.rapidonline.com/catalogue/product/50-6531) |
| Sintered bush 2 x 5 | £0.45 ex VAT at 10+ | [Rapid](https://www.rapidonline.com/catalogue/product/50-6507) |
| SG90 | about £4 | [Pi Hut](https://thepihut.com/collections/servos) |

## 11. Not done

No Onshape check, no print, no load test. Drum lift-out and insertion paths were reasoned from dimensions, not swept. The lock pin and hub hole were not touched (lock job). A horn-screw counterbore is in the drum at r<2.8 and may affect the cords job's hub anchor pockets at R4 (dia 1.2, inner edge r3.4): 0.6 wall remains at dia 5.5.
