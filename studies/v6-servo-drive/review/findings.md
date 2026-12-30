# Review of the single-servo leg drive

Dimensions in mm. X points out along the leg, Y along its hinge, Z up from the outside floor. Repeat at 0, 120 and 240 degrees.

**Verdict: the legs swing clear, but the drive is not ready to print.** It cannot be assembled as drawn, nothing holds the legs shut, and the lock pins will probably not engage.

Geometry comes from `exports/Astros V5 routing.zip`, with the brake ring and release pin ignored for V6. There is no V6 export here, so compare V6 with these numbers before using them.

## Must fix before printing

| # | Problem | Evidence | Change |
|---|---|---|---|
| 1 | **Hinge axles cannot be fitted.** | CAD: the axle is 12 long and must slide 12 along Y. The bore wall stops it after about 2.5. The wall has no hole. | Drill Ø2.1 through the wall on the +Y side, on the line X28, Z10.5. It comes out 29 degrees round from the leg. Slide the axle in and plug the hole. |
| 2 | **Nothing holds the legs shut with power off.** | CAD: the stowed pin socket is filled in. Cords can only pull open. A leg passes Ø66 after only 2.3 degrees. | Magnet catch on each leg, see "Stow catch". |
| 3 | **Lock pins will probably not engage.** | Estimate: 0.2 to 1.9 mN of magnet pull, against 9.5 to 12.4 mN of rubbing from the cross keeper. | Spring behind the pin, with a smaller cup than proposed. See "Lock pin". |
| 4 | **The leg stop needs better accuracy than a print gives.** | CAD: 0.10 of stop height moves the leg 1.0 degree. The whole lock window is ±1.01 degrees. | Print the socket undersize. Drill it to Ø1.6 through the pin guide with the leg pressed on its stop. |
| 5 | **The drum is trapped and its horn screw cannot be reached.** | CAD: the drum is Ø16. The cradle opening is 13 wide and starts at Z10.4. The floor under the drum is solid. | Make servo, cradle and drum one cassette, see "Cassette". |
| 6 | **Nothing holds the servo up or down.** | CAD: the cradle is an open 33 x 13 frame with no ledge or screw. It stands on one foot, X-26 to -22, Y±6.5. | Add ledges and two screws for the servo ears. Add a second foot at X11 to 13, Y-8.5 to -5. It clears the cords by 6.3 and the drum by 4.1. |
| 7 | **A slack cord can drop off the drum.** | CAD: the drum below the cord is plain Ø14.6, with no lower lip. The edge is 1.4 below the cord and the floor 1.7 below that. | Lower lip Ø16, Z3.0 to 5.2. The standalone script drum has a lip. The V5 part does not. |
| 8 | **Stiff cords cannot share an error.** | One long cord leaves its leg 1.2 degrees short for every 0.1. One jammed leg stops all three. | A spring or stretchy link in every cord, plus a little extra servo travel. |
| 9 | **Cords cannot be adjusted.** | Both ends are glued. | Tie off at the hub port (X31.7, Z14.2). It faces out through the slot, so it can be reached from outside with the legs stowed. |
| 10 | **Servo may open the legs at power-up.** | A common default pulse of 1500 µs is about 90 degrees. Full opening needs 84.6. | Switch servo power with a transistor that is off by default. Send the stowed pulse before turning it on. |
| 11 | **No master switch opening.** | CAD: none in the shell or lid. The school requires easy access. | Add a recessed switch, for example at 60 degrees, about Z95. Check it against the electronics. |

## Checks on the torque agent's claims

| Claim | Result |
|---|---|
| 1. Nothing holds the legs stowed; 20 g sideways opens them | **Agree.** The moment is 4.55 N mm. Straight along the can, 20 g gives almost none, because the leg's centre of mass is directly above the hinge. The school's 20 g is a launch figure, so 20 g sideways is a cautious assumption. |
| 2. Magnet cannot pull the pin across 2.8 | **Agree on the size: at most about 0.002 N.** Rubbing from the cross keeper alone is about five times more, even at 1 g. This is an estimate, not a test. |
| 3. 0.083 of cord error uses the whole lock window | **The sum is right, but it is not the main problem.** With stretch in each cord and extra travel, every leg reaches its stop. The printed stop then sets the angle (item 4). |
| 4. Room for a Ø2.5 floor pin | **Yes.** There is 1.7 below the drum, and the drum bore is already Ø2.5 from Z4.2 to 7.4. **But it takes the horn screw's space.** A pin with only 0.05 clearance each side will also bind if the cradle is slightly off. Use the cassette layout below. |

## Fit of the proposed fixes

- **Lock pin.** A Ø4.5 cup running to Y-10.9 **hits the wall by 0.08** (corner at R30.28, bore R30.20). Keep Ø4.5 to Y-10.3, then turn it down to Ø4.0 back to Y-10.9. That leaves 0.15. The pocket to Y-10.2 is fine. The longer cup stays 7.2 from every leg. The small end of the spring must be wider than Ø1.8 or it falls into the Ø1.76 reset hole.
- **Stow catch.** Z42 is the wrong height: the hard arm ends there and the soft pad begins. **Use Z40**, where the lever is 29.5 and the minimum hold is 0.31 N. Reuse the V5 bridge shape (X24.2 to 25.2, Z38 to 42) on all three legs. It clears the swing by 0.3 and the servo by 12. Put a Ø2 x 1 magnet in the bridge and one in the arm, about 0.7 apart, for an estimated 0.35 N. Measure it. Avoid printed side nibs: they need a 0.2 squeeze on each side of a stiff arm, so the force would be hard to predict.
- **Drum springs.** OD 2.4 x 4.0 fits in plan. In a Ø2.6 pocket it is 6.8 from the shaft axis at its outer corner, inside the R7.3 drum, and 1.3 from a Ø2.8 centre bore. The walls above and below are only **0.3**, which is too thin to print well. Open the pocket downwards and close it with the new lower lip as a glued plate.
- **Nylon link instead.** The straight path in the drum is 6.15 long. A 5.0 link leaves 1.15 for both knots, so it probably does not fit.
- **Removing the hinge springs.** They fit inside a thinned part of the axle. The axle is only **Ø1.14** from about Y-5 to 2.5, in a Ø2.0 arm bore. Without the springs the leg would have 0.43 of play all round. **Fit a plain Ø2.0 axle as well** and ream the arm bore to no more than Ø2.05. At Ø2.1 the foot can lean enough to rub the slot, unless the slot is widened to 7.2.

## Cassette

1. Screw the horn to the servo first.
2. Extend the drum down to Z3.0. Use a Ø4.2 pocket for the screw head at Z5.4 to 7.4, and the floor pin bore below it at Z3.0 to 5.4.
3. Key the drum to the horn. Join drum, servo and cradle on the bench with the cords already attached to the drum.
4. Lower the cassette into the can. Bare cradle and servo clear the shell by 0.5 and the lock parts by 0.97 on the way down.
5. Screw it down through the floor, into both cradle feet.
6. Push the Ø2.5 floor pin up from below, through a hole drilled using the drum bore as the guide. Glue it to the floor only. A Ø5 collar up to Z2.8 stops the drum dropping.
7. Lay the cords round the fairleads, out to the hubs, and tension them from outside.

I did not test the Ø4.2 pocket and the drum springs together. The springs leave only about 0.6 of wall beside that pocket.

## Swing clearance

All three legs swept together, 0 to 135 degrees. **Nothing clashes.** The only contact is the planned stop at 135.

| Pair | Smallest gap | Where |
|---|---:|---|
| Arm to lock pin, pin held back 0.2 | 0.20 | all the way |
| Arm to fork cheeks | 0.30 each side | all the way |
| Pad to slot edge | 0.40 each side | stowed |
| Taut cord to leg stop | 0.89 | X28, Z5.8 |
| Cord to cord | 0.99 | on the drum, at 135 degrees |
| Arm to pin seat | 3.00 | near the hinge |
| Arm to pin cup | 3.50 | near the hinge |
| Arm to fairlead | 3.99 | X23.8, Z8.8 |
| Cord to cradle and servo | 4.40 | drum side |
| Arm to cradle | 10.4 | |
| Arm to drum | 15.3 | |
| Leg to another leg's cord | 16.3 | |
| Leg to leg | 37.7 | |

- **One leg stuck at 0, 45 or 90 degrees:** the others still clear it by 37.7, and all cords by at least 16.3. A stuck leg is a cord problem (item 8), not a clash.
- **Print error on the 0.3 gap:** the arm jams in the fork if all four faces are 0.15 oversize. The slot jams at 0.20. Aim for 0.1 or better, or widen the fork to 6.8 and the slot to 7.2.
- **Loose hinges matter more.** A sideways lean of only 0.65 degrees makes the foot rub the slot. That is about 0.07 of play across the 6 mm hub.
- **Slack cords were not swept.** A loose cord could be pinched between the arm and its stop, because the gap there is only 0.89.

Steps: every 1 degree, 0.25 for the shell wall on leg 1, 15 for the constant fork gap, 3 for stuck legs and for cords against fixed parts.

## Base rings

Either ring can be used. Neither affects the swing.

| Ring, 3.6 deep + 0.1 glue | Smallest leg gap | Touches at | Height |
|---|---:|---:|---:|
| Dish | 2.17 at 135 degrees | 146.5 degrees | 114.7 |
| Cup with six ribs | 2.17 at 135 degrees | 146.5 degrees | 114.7 |

- Nothing passes through the floor today. The cassette screws and floor pin will.
- **Dish:** its Ø24 hole leaves the floor pin reachable, but it covers the cradle screws at X-24 and X12. Add a screwdriver hole at each one.
- **Ribbed cup:** the cradle screws stay reachable if they sit off the ribs, but the ribs cross over the floor pin. Add a Ø8 hole at the centre.
- Without these holes, a bonded ring makes the drive impossible to service.

## Failure modes, worst first

| Failure | Likely? | Effect | Cheap fix |
|---|---|---|---|
| Pin does not seat | Very | Leg folds on landing | Items 3 and 4. Check each pin by eye after every test. |
| Legs open in the launcher | Likely | Can jams in the tube | Item 2 |
| Servo moves at power-up | Likely | Same | Item 10. Arm only after launch is detected. |
| Unequal cords | Likely | One leg short of its lock | Items 8 and 9 |
| Slack cord off the drum, or trapped | Possible | Leg stuck, others stall | Item 7. The Ø0.4 cord can also wedge beside the hub: the gap is 0.3 each side, or 0.6 if the leg sits to one side. |
| Horn or drum slips | Possible | All three legs fail | Horn screw, keyed drum, collar on the floor pin |
| Brownout | Possible | Electronics restart mid-opening | 470 µF or more at the servo. Save "opened" so a restart does not repeat it. |
| Cord snaps | Unlikely | One leg stays folded | Ø0.4 braided line, smooth port edges, pull test |

## School limits

- **Ø66:** passes on paper only. The folded cords reach Ø65.80, which leaves 0.1 each side. A 0.3 deep cord groove in each hub brings them to R32.6. Keep it clear of the magnet pocket, where the wall is only 0.57.
- **115:** 111 without a ring, 114.7 with one.
- **Mass:** estimated 283.2 g, or 286.1 with the ribbed ring and 290.4 with the dish. All need ballast to reach 300 g. Nothing has been weighed.
- **20 g:** not shown for the leg catch, servo mounting or lock pins.
- **No pyrotechnics:** passes.
- **Battery:** only reachable by taking the lid off. Neither the battery nor the lid fastening is in the CAD.

## Lower priority

- The pin reset beads can be reached straight down the bore, but only with the electronics out. There is no straight path through the leg slot. Bead 3 is 0.97 from the cradle.
- The workbook lists an SG92R and the CAD says SG90. Choose one and measure it. The CAD servo is a plain 33 x 13 x 28 box.
- The axle has no end stop on the +Y side. The plug from item 1 can provide it.

## Measured, estimated and assumed

- **Measured from the V5 STL:** clearances, axle path, lift paths, bores, diameters, the leg stop and the solid floor.
- **Rebuilt from script dimensions because they are not in the STL:** cross keepers, servo lead saddle, cords in moved positions, and the magnet bridge.
- **Estimated:** magnet forces, friction and masses.
- **Assumed:** rigid parts, no hinge play in the main sweep, Ø3.8 horn screw head, 1500 µs default pulse.
- Nothing was built or bench tested.

Scripts: `sweep.py`, `access.py`, `fixes.py`, `probe.py`, using `mesh.py` and `tri.cs`.
