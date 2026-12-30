# V6 cords, weak links and length setting

**Decision: put a short weak link on the inside face of each leg, where you can see it and change it. Set all three cords together by hanging equal weights on them, then clamp each one with an M2 screw.**

Tags: [M] measured from the V5 part files, [C] calculated in `link_size.py`, [S] sourced (links at the end), [A] assumed. Nothing has been printed, pulled or compiled in Onshape. That V6 has the same parts as the V5 export is assumed. Units are mm.

**Changed in checking (29 Dec):** line 0.12 instead of 0.10, link 8.5 instead of 9, break load 6.0 to 9.5 N instead of 5.0 to 8.0, and the servo now goes 1.5 degrees further in flight than when setting. The first version could have snapped a good link in a normal opening once the new magnet catch was fitted.

## How it works

1. A braid cord is fixed in the drum. It runs through the fairlead and round the leg hub, as now.
2. At the hub it used to turn into a blind hole. Now it goes straight on, through a new sloping hole, and comes out on the **inside face of the leg**.
3. There it hooks onto an 8.5 long piece of thin fishing line: the **weak link**. It lies in a groove. It stretches a little, and snaps if a leg jams.
4. A short braid tail goes from the link to an M2 screw. The screw head clamps it. That sets the length.

The link never moves over the fairlead or drum. It turns with the leg.

## Why this one won

| Idea | Result |
|---|---|
| **Link on the leg, clamp screw next to it** | **Won.** Easy to see, set and replace with the can built. Room for the link and its knots |
| Link in the cord between drum and fairlead | Only 4.7 of clear space, including knots and stretch. Too short |
| Link inside the drum | Hidden under the servo. Cannot be changed without taking the drive out |
| Whole cord in thin line | Far too stretchy, and damp or heat changes its length |
| Spring that never breaks | 27 long, 4 across. Does not fit the 6 x 5 leg |
| Magnets | About 2.6 to 2.8 N at 3 mm size. Too weak |
| Screw clamp that slips instead of a link | Slip force changes with every tightening, and it has no stretch |

## Sizes

| Part | Size | Tolerance |
|---|---|---|
| Cord and tail | UHMWPE ("PE") braid, 0.16 to 0.20 thick | same spool for all |
| Link line | **Fluorocarbon, 0.12 thick, sold as 2.5 lb (1.13 kg)** | must pass the pull test |
| Link, hook to hook | 8.5, with a small double overhand loop at each end | +/-0.5, the clamp takes up the rest |
| Link break load, with knots | aim 7.5, accept **6.0 to 9.5 N** (612 to 969 g) | every sample |
| Link stiffness | accept 6 to 14 N/mm | |
| Sloping hole in leg | dia 1.3, centre line 4.35 from the hinge axis, 45 deg | drill 1.3, +0.1 / 0 |
| Groove | 1.6 wide, 1.2 deep, from the hole up to Z32.5 | +0.2 / 0 |
| Clamp screw | M2 x 4 pan head, head 4.0 across or less, at Z33.9 | |
| Screw pilot hole | dia 1.6, 4 deep. **Must not go through** | +0.1 / 0 |
| Fairlead gate | 1.2 post, 0.9 from the leg centre line | +/-0.2 |
| Drum lips | radius 8.0, Z4.2 to 5.1 and Z6.5 to 7.4 | +/-0.2 |
| **Servo angle while setting** | **93 deg** from stowed | set by servo pulse |
| **Servo angle in flight** | **94.5 deg** from stowed (was 87.5) | same servo, same code |
| Setting weights | three at **250 g** | within 2 g of each other |

The gate turns each fairlead into a closed eye. Without it, the loose cord in the stowed can could bow out by about 2.4 and hop off. [C] The drum in the export has no lips, so these stop the cord sliding off sideways. Both print as part of the existing pieces.

**Why not nylon?** As a precaution. One test on nylon line showed about 17% of its strength lost after 2 hours in water. Its stiffness in the range we use fell only about 7%. [S] Fluorocarbon hardly takes up water. [S] Nobody has tested damp nylon links here, so do not fly them. Dry nylon is fine for practice.

## The numbers

| Check | Typical | Bad case |
|---|---|---|
| Cord pulled in, 0 to 135 deg | 10.84 | same |
| Break load of a 0.12 link | 7.5 N | 6.4 to 9.2 N (95% range) |
| Stiffness of a 0.12 link | 8.6 N/mm | 6.4 to 12.1 |
| Pull left in each cord at 93 deg | 1.5 N | 1.0 to 2.0 N |
| **Pull left in each cord at 94.5 deg** | **2.9 N** | **2.3 to 3.5 N** (need 0.43, bad case 1.37) |
| Legs fully home, servo at | 92.5 deg | 93.1 deg with one cord 0.08 long |
| Cord that can still slip before a leg stops short | 0.21 | 0.14 |
| Servo torque held at the end | 64 N mm | 81 |
| Loose cord when stowed | 0.96 | 0.32 to 1.59 with print errors |

All [C]. The strength and stretch ranges are part sourced, part assumed. The **pull test decides**, not this table.

**Will the link survive a normal opening?** It has to pull the leg off its magnet catch. The stow job tunes that catch to 0.41 to 0.45 N. [C]

| Catch at Z40 | Cord force | Weakest good link (6.0 N) has | Servo peak | SG92R spare |
|---|---:|---:|---:|---:|
| 0.41 N, bottom of the band | 4.31 N | 1.39x | 96 N mm | 2.24x |
| **0.45 N, top of the band** | **4.62 N** | **1.30x** | **103** | **2.09x** |
| 0.45 N, then 0.15 closer | 5.09 N | 1.18x | 113 | 1.90x |
| Same, with dirty or worn hinges too | 5.86 N | 1.02x | 130 | 1.65x |
| Never tuned, strongest print | 6.04 N | **0.99x, may snap** | 134 | 1.60x |

So: **never fly an untuned catch, and keep the hinges clean.** Use an SG92R that you have measured at **206 N mm or more at 4.2 V** (twice the 103 peak). A weak SG90 copy (103) can stall with the legs shut. A book SG90 gets 1.51x, below our 2x rule.

**Is 0.08 needed, and do we get it?** The method leaves the longest and shortest cord about 0.05 apart in the middle case and 0.10 in the bad case. About 18% of builds would miss 0.08. [C on A] So 0.08 is likely but **not guaranteed**. It is no longer critical: the extra 1.5 degrees winds 0.19 more cord, so after all setting errors every cord can still lose 0.14 to 0.29 before its leg stops short.

**If a leg jams:** its link snaps and the other two still get home, for every good link and a jam anywhere from 0 to about 110 deg. [C] For a jam later than about 115 to 130 deg the link may hold, but the other two still get home. The sideways pull on the shaft reaches 8.5 N and the servo peak 110 N mm. **If all three legs jam at once, the servo stalls or all three links break.**

**Loose end:** the braid end slides back through the hole (that is why it is 1.3) and stops on the hub of the jammed leg. It is still 9.4 short of the hub's lowest point, so it cannot reach the fairlead or drum. [C] The knot must be under 1.1 wide. Check this in the jam test.

**Clearances** [M, `check_fit_checker.py`, every 5 degrees from 0 to 135]: cord to shell 1.0 (over the stop at 135 deg). Screw head to the slot walls 1.4 (about 15 deg). Link 3.1, tail 3.0. The furthest new part is at radius 31.3 when folded. With thin braid the cord round the hub reaches 32.7, inside the 33 limit. The gate only touches the floor. Take 0.15 off each gap for print growth.

**Leg strength:** the cuts raise the worst bending stress near the hinge by about 15% against a plain leg. [C] Include them in any landing test.

## Buy

| Item | Price seen |
|---|---|
| Drennan Acolyte fluorocarbon 2.5 lb, 0.12, 50 m | GBP 8.09, or 7.29 for members [S] |
| 0.19 or thinner PE braid, 150 m | GBP 15 to 28 [S, search summary]. Borrow a metre if you can |
| M2 x 4 pan head screws, pack | not looked up |

If your knots are weak (links break under 6.0 N), try the same line in 0.14, 3 lb. Added mass is under 1 g. [C, rough]

## Print

- Reprint the legs, fairleads and drum with the feature `AstrosCordLink.fs`. Legs lie on their side.
- Drill the sloping hole 1.3 from the inside face. **Stop as soon as the drill reaches the hub surface**, or it will cut a groove where the cord wraps. An undrilled hole prints too small.
- Drill the pilot 1.6. Put tape on the drill at 4 deep.
- Round every edge the cord touches with fine paper: hole ends, drum ports, hub, fairlead, gate.
- Link board: print the jig, push two 1.0 pins in. The outsides of the pins are 8.5 apart.

## Make and test the links

1. Tie a loop over one pin, then the other, with a double overhand knot. Wet the knot before pulling it tight.
2. Make at least 20 from one spool. **Break 10**, each hooked to braid loops like the real ones. Hang a bag and add water slowly. Weigh the bag. All ten must break between **612 and 969 g**.
3. Check stretch on 3 more: go from 100 g to 500 g. The link should grow by 0.28 to 0.65.
4. Hang **500 g for 10 seconds** on every link you will fly. Throw away any that slip, look damaged or end up more than 0.3 longer.
5. Break a few warm (about 40 C) as well. No warm strength figure was found.

## Fit the cords

1. On the bench, push a braid in through each drum port and out of the pocket underneath. Tie a fat double figure-eight knot, pull it up inside, and fill the pocket with epoxy. Leave 150 of braid free. When set, pull each with 1.5 kg.
2. Fit the drum. Feed each braid through its closed fairlead, round the hub and out through the sloping hole. Use a needle or a stiff wire loop.
3. Fit the servo. Open all legs by hand.
4. Tie a loop in the braid through the link, so the hook sits **3.5 to 4 beyond the hole edge** when the cord is tight. The link stretches up to 1.2 before a strong one snaps, and the knot must not reach the hole first. Tie a 100 long tail to the other end of the link.
5. Lay the tail under the loose screw, on the **left** side of the screw with the foot pointing up, the same on all three. No wraps yet.

## Set all three lengths

1. Stand the can on a jar so the open legs hang clear. Put smooth tape over each foot so the tail slides.
2. Power the servo and send it to **93 deg**. Keep it powered.
3. Hang 250 g on **all three** tails together. Each leg must sit on its stop. Tap the can and wait 1 minute.
4. Tighten the three screws. Do not twist the tail. Take the weights off. **Do not cut the tails yet.**
5. **Check:** send the servo to 85, then up 1 degree at a time. Put a paper strip between each leg and its stop, and note the angle that grips it. All three must grip **by 93, and within 1 step of each other**. If one is late, loosen all three screws and set them again.
6. Do 20 openings to 94.5, leave it a day, and repeat step 5.
7. If it still passes, tie a knot in each tail right behind the screw, add a tiny drop of superglue, and trim.
8. Push the lock pins back, send the servo to stowed and fold the legs. Each cord should be slightly loose, never tight.

Do not judge a leg by how far its link has stretched. Links differ in stiffness, so perfectly set legs can show different stretches.

Change the links after any jam or hard landing, and before the flight. A new link needs a new tail and a new setting: servo at 93, 250 g on that leg only, other two left clamped, then step 5. Store the can stowed, so the links are not stretched.

## How it can fail

| Fault | What happens | What to do |
|---|---|---|
| Catch too strong | A good link snaps and that leg stays shut | Tune the catch to 42 to 46 g. Pull test it again before flight |
| Weak knot | Same | Break 10, and the 500 g check |
| Link too strong | Late jams hold, shaft is pulled harder | Reject over 9.5 N |
| Tail slips at the screw | That leg stops short | Knot behind the head, glue, repeat step 5 |
| Braid cuts into the plastic | Cord gets longer | Round the edges, look after 20 openings |
| Braid knot jams in the hole after a break | Jam is not released, servo may stall | Knot under 1.1, jam test |
| Servo turned off too soon | Cords go loose before the pins are in | Hold 94.5 until the lock pins have dropped in |

## Checked

Two independent checks and a final one, all by calculation or from the STL files. **None of it is a bench test.**

**Confirmed**
- Cord travel 10.84, taut servo angle 83.9 deg, 93 deg winds 12.01.
- New parts clear everything else through the full swing. Points used to find the parts are inside the right bodies.
- The hole, groove and screw miss the old plug, magnet and pin. They also miss the new lock job's rod hole by 3.05 and its thicker hub by 0.25 sideways. [C]
- The exported drum has no lips. The old radial cord hole is filled without anything sticking out.
- A broken end cannot reach the drum while the servo holds.

**Corrected**
- **Link too weak.** The old 5.0 N limit was compared with 3.94 N, from an older catch. The new catch needs up to 4.62 N, or 5.09 N if it drifts. Now 0.12 line and 6.0 to 9.5 N.
- **Too little pull at the end.** The lock pin rubs, which raises the bad-case need from 0.93 to 1.37 N. Cord friction at the hole edge was also missing. With both, about 32% of cords would have been under the need at 93 deg. Flight now goes to 94.5 deg.
- **"A cord 0.3 too long is fine"** ignored setting losses. The real spare is now 0.14 to 0.29, after those losses.
- **Nylon.** The claim that damp links end at 0.8 N was wrong. The halved figure is the first bit of stretch only.
- **Screw head clearance** is 1.4, not 3.4. The drawing check now includes 15 degrees.
- **Comparing link stretches** to within 0.1 would fail good legs. Replaced by the paper test.
- **Tails were cut before the check**, so a bad leg could not be reset. Order changed.
- **Servo.** Weak copies are ruled out, not just "low margin".
- **Drawing.** The lower loop sank 0.17 into the groove floor. It now sits 0.05 above it.
- Line price 8.09, not 7.29 (member price).

**Still unproven**
- Break load, stiffness, knots, warmth, creep and clamp grip. No good creep figures were found for this line.
- All friction values, and so every cord force and servo figure.
- The jam test, including the knot going through the hole.
- That `AstrosCordLink.fs` compiles, and that parts keep their names after joining. It was read line by line and checked for brackets, names, defaults and limits only.
- That V6 matches the V5 export.

## Onshape notes

- Put "Astros V6 cord links and length setting" after "Astros V5 cable and pin routing", legs stowed. It gives a clear error if a part is missing.
- The old folded cord drawing is 0.4 thick; the new braid is 0.2 or less. If you use "Astros single servo drive", set cord diameter 0.2, drum radius 7.4 and hub radius 4.6.
- The clearance check opens the legs to 0, 15, 45, 90, 134 and 135 degrees and lists the contacts it ignores.
- After joining parts, check that the arm, fairlead and drum kept their names.

## Files

- `AstrosCordLink.fs`: the feature. `link_size.py` and `.txt`: final numbers. `check_fit_checker.py`: final fit check.
- `check_numbers.py`, `check_fit.py`, `options.md`: history. They test or discuss the first version.

## Sources

- Fluorocarbon line, sizes and price: [Angling Direct, Drennan Acolyte](https://anglingdirect.co.uk/drennan-acolyte-fishing-fluorocarbon)
- Knot keeps about 70% of strength in fluorocarbon and 85% in nylon; fluorocarbon takes up no water: [Sunline](https://fishing.sunline.co.jp/english/?p=158) (maker's figures)
- Stretch at break, 18 to 22% on thin lines: [Shimadzu test](https://shimadzu.com/an/industries/chemicals/textile/strength-testing-of-various-fi/index.html) (percent worked out here from a 200 gauge length)
- Nylon dry and wet stiffness and strength: [US patent 4459337](https://patents.google.com/patent/US4459337) (0.33 line, one product)
- Braid: price listings such as [PriceSpy](https://pricespy.co.uk/s/fishing-braid/) (search summary, check before buying)
- Magnet and spring data: see `options.md`
