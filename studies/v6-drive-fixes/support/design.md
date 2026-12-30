# V6 drum support and servo joint

**Decision: do not add a lower bearing. One screw clamps the drum, the servo's own horn and the servo together. The servo is screwed to ledges in its cradle. If the side pull test fails, there is a fallback bush that fits the same layout.**

Tags: [M] measured from the V5 part files, [C] calculated in `support_sizing.py`, [S] sourced, [J] from another job's file, [A] assumed. Nothing has been printed, load tested or compiled in Onshape. The V6 model itself was not measured. Units are mm.

**Changed in checking (30 Dec):** loads raised to match the cords job's stronger links, one wide front foot instead of two, no doorway, horn filed to 4.6, bench weight 1000 g, and a fallback that really fits. See "Checked".

## What was wrong

1. **The drum is loose.** The horn slot is open at both ends, so the drum can slide sideways along it. Nothing stops it dropping 1.7 either. [M] This matters more than the bending load.
2. The horn in the model is only a fit sample. It is 4.8 wide and a servo spline is about 4.8 across, so no plastic would be left around the spline. [M, A]
3. The screw head has no room and no screwdriver can reach it. [M]
4. The servo sits in a slot with no ledge or screws, so it can lift out. The cradle stands on one post at one end. [M]

## Is a lower bearing needed?

Not on these numbers. One jammed leg, typical / worst case, servo SG92R on the 5 V board [J]:

| | Value | Compare with |
|---|---|---|
| Side pull on the drum | 6.7 / 8.5 N [J] | 9.5 N, the strongest link the cords job accepts |
| Bending at the servo face | 36 / 49 N mm | |
| Stress in the servo shaft | 4.4 / 8.4 MPa | tens of MPa for solid nylon [A] |
| Force on the shaft bearing | 12 / 19 N | 29 to 36 N from its own gears at stall |
| Extra drag, jam only | 11 / 24 N mm | |
| Stall over jam torque, SG92R as catalogued | 2.27 / 1.90 | must be above 1 |
| Same, a servo that only just passes the stall test | 1.83 / 1.53 | |
| Same, book SG90 | 1.64 / 1.37 | |
| Same, **weak copy** | 1.09 / **0.91** | **can stall. Do not fly one** |

All [C] unless marked. No side load rating for an SG90 or SG92R was found, so this is a calculation, not proof. The side pull test below decides.

| Idea | Why it lost or won |
|---|---|
| **Screw clamp, no support** | **Won.** No new printed part, nothing to line up with the floor, no play in the horn joint, comes apart again |
| 2.5 steel pin in floor | Least drag if perfect (2.5 to 4.2 N mm). Out of line by 0.3 to 0.6 it drags **all the time**: 1.4 to 83 N mm, depending on how stiff the joint is (15 to 300 N/mm assumed). It also needs the same hole as the screw, so it **cannot be added later** |
| Printed spigot in a fixed floor boss | Same lining-up problem |
| Small ball bearing | Same problem, and only 0.4 of wall to the cord anchors |
| Ring round the drum | More friction, and close to the cords |
| Reviewer's cassette with floor pin | Works on paper. Needs a pin, a collar and extra floor screws, and still has to line up |
| **Bush glued in after assembly** | **The fallback.** The drum itself centres it, so it cannot be out of line. But the drum is then trapped until the bush is removed |

## The design

| Part | Dimension | Tolerance |
|---|---|---|
| Drum: screw head bore from below | dia 4.4, Z4.2 to 5.9 | drill 4.4 |
| Drum: screw hole | dia 2.2, Z5.9 to 7.4 (1.5 thick) | drill 2.2 |
| Screw, plastic thread | 2.0 x 6, head 4.0 across or less and 1.6 tall or less | must fit your servo |
| Horn supplied with the servo | trim to 15.6 long, file arms to 4.6 wide | 0 / -0.2 |
| Drum centre to servo axis | same line | within 0.15 |
| Ear ledges in cradle | top at Z20.0, 6 deep, 23.6 apart, pilot holes dia 1.6 at 28 | height +/-0.2 |
| Room over the ears | 33.8 | +0.3 / 0 |
| One front foot on cradle | 3 x 5.5, at X10 to 13, Y-8.5 to -3, down to Z2.5 | +/-0.2 |
| Floor hole on the axis | dia 6 | +0.5 / 0 |

**Measure your servo first.** Listings disagree and no trustworthy horn drawing was found. Put these in the feature before printing:

- Screw the horn on. Measure from the servo boss face to the flat outside face of the horn (3.8 assumed).
- Boss face to underside of ears (8.8 assumed).
- Ear hole spacing (28 assumed), case centre to output axis (5.5 assumed), hub diameter and arm thickness.
- Arm width near r5 and at the tip. Real arms taper. A tip under 4.6 is fine, the glue fills it.
- Depth of the screw hole in the servo shaft. The screw goes 3.9 in, so the hole must be deeper than that. If not, use a shorter screw.

Ledge height = 7.4 + first reading + second reading. If that passes Z20.4 the ledges stand above the frame, which is fine, but the lead saddle must move up.

Why one foot on the -Y side: a foot on the +Y side comes within 1.06 of cord 01 and left only 0.22 for the horn as the drum slides in. [M] One wide foot is as strong and leaves 0.50 on a straight path.

Why use the supplied horn: a 0.4 nozzle is unlikely to print the tiny teeth well [A], and small differences between servos are reported to stop printed horns fitting ([MakerWorld note](https://makerworld.com/es/models/3193033-fully-parametric-mg90s-servo-horns), about the MG90S, read from a search summary only). [S]

The cradle gains about 1.0 g. [C] The floor hole breaks the outside face but adds no height, and nothing sticks out. The **dish** base ring is open to R12, so the hole stays reachable. The **six-rib** ring crosses the centre and would block it.

## Print and buy

- Drum in PETG, horn slot facing up. The 1.5 web is then a small bridge across the 4.4 bore. **Drill both holes:** printed holes come out small.
- Cradle in PA6-GF, **upside down**, so the post and foot grow upwards. The small dip over the ears is 0.4 deep. File it flat.
- Floor hole prints with the shell, or drill it.
- Buy: 2.0 x 6 screws (a mixed small box), epoxy. The horn and ear screws come with the servo. No price was looked up for the screws.

## Assembly

1. On the bench, set the servo to its **stowed** command. Trim and file the horn until it drops into the slot with a little room all round. Roughen it and the slot.
2. Put a trace of petroleum jelly on the screw and spline. Put epoxy **only on the outer half of the arms**, away from the spline. Screw the horn to the servo through the drum.
3. Before the glue sets, turn the servo slowly over at least 160 degrees beside a fixed pointer at the drum rim. Nudge the drum until the gap changes by **0.1 or less**, one sheet of printer paper. That is 0.12 off centre at most. [C]
4. When set, **make two marks**: a paint line across horn hub and servo boss, and a dot under the drum beside the screw bore, on the side that will face leg 01.
5. Undo the screw. Drum and horn are now one part. Fit the cords to the drum (cords job).
6. Screw the servo into the cradle. Use it to place the cradle: look up through the floor hole and centre the servo shaft by eye. Glue the post and the foot. When dry, take the servo out.
7. Lower the drum beside the cradle on the battery side (near X4 Y17), horn arms along X. Slide it straight in, about 0.5 above the floor. Least gap 0.50. [M, C] Thread the cords after this.
8. Servo still at the **stowed** command. Lower it so the spline enters the horn. Fit the ear screws from above, **before** the lead saddle goes on.
9. Fit the centre screw from below. It pulls the drum up 1.7. Stop when snug. Look through the floor hole: the dot must point at leg 01. One tooth out is 17 degrees, or 0.8 at the dot. If it is out, lift the servo and try again.
10. Put a dab of PVA on the screw head and tape over the hole. Then set the cord lengths (cords job).

**To take it apart:** lead saddle off, cords off the legs, ear screws, centre screw, servo up, drum out sideways. Then set the cords again.

## Centring

The old limit of 0.05 was too strict. The cords job now sets the lengths with the legs **open**, at 93 degrees, and flies to 94.5. Being off centre then adds under 0.01 of cord error when open. It only changes the slack when stowed: 0.17 for 0.12 off centre, against at least 0.32 of slack. [C, J] So 0.15 is enough. **This is only true if the lengths are set with the drum in the can.** After any refit, set them again.

Servo play lets the drum move 0.13 to 0.41 sideways in a jam. [C, on assumed play] After the weak link snaps, that costs the other two legs 0.07 to 0.21 of cord. The cords job has 0.14 to 0.29 spare. If both are at their worst, a leg stops about 1 degree short.

## Bench tests

1. **Side pull (this decides the design).** Screw the servo and drum into a spare cradle glued to a board. Clamp the board upright, so the drum axis is level. Hang **1000 g** on a braid from the drum groove. That is just over the strongest link allowed (969 g).
   - Power it as in flight. Wind 90 degrees up and down, 10 times. Rest 30 seconds between goes.
   - **Pass:** no stall, the rim moves 0.4 or less when the weight goes on, and springs back to within 0.1 when it comes off.
   - The weight also loads the servo with 73 N mm. A real jam needs up to 110, so this does **not** replace the stall test or the jam test.
2. **Horn joint.** Hold the drum and stall the servo for 1 second, three times, both ways. The paint line must not shift.
3. **Servo hold.** Pull the servo up with 1 kg and sideways with 1 kg. Nothing may move.
4. **In the jam test** (vehicle job, test 7): the drum must not touch the floor or cradle, and the dot must not move.

**If test 1 fails:** first try a second SG92R. If that fails too, switch on "Fallback only: floor bush" **and** "Doorway", then reprint the drum, cradle and bush.

| Fallback part | Size |
|---|---|
| Tube under the drum | dia 6.3, Z2.6 to 4.2 |
| Bush | dia 10, bore 6.5 (drill it), Z0 to 4.0 |
| Floor hole | dia 10.2 |
| Doorway | X-4.5 to 7, up to Z12.4 |

Push the bush up over the tube after step 9, level with the outside of the floor. Turn the servo to and fro so the drum centres it, then glue it to the floor only. Leave 0.2 below the drum. Drag in a jam drops from 11 / 24 to 6 / 10 N mm. [C]

## How it can fail

| Failure | What happens | Guard |
|---|---|---|
| Screw comes loose | Drum drops 1.7 to the floor. About 1.2 of spline still engaged [C]. The screw can fall out | PVA and tape. Look through the hole before flight |
| Refitted one tooth out | 2.2 of cord error [C] | The dot, and set the cords again |
| Glue lets go of the horn (nylon glues badly) | Slot walls still turn the drum, at 4.6 to 9.2 MPa in a stall. The screw still clamps. Some play returns | Roughen, test 2 |
| Glue gets into the spline | Drum stuck to servo | Jelly, glue on outer arms only |
| Screw overtightened | Strips the servo shaft or cracks the web | Small driver, snug only |
| Ear screws pull out | Servo tilts. Loads are small: 10 N sideways, about 5 N up at worst [C] | Test 3 |
| Cradle glue peels | Servo moves. Peel at the foot is 0.8 MPa in a jam, 1.9 with the servo stalled. At 20 g it is 0.1, or about 0.6 sideways [C] | Sand and epoxy |
| Hard landing over 20 g | Not checked | Inspect after each flight |

## Checked

Two independent checks and a final one, by calculation or from the V5 part files. **None of it is a bench test.**

**Confirmed**
- The drum can drop 1.7. The slot is open at both ends and has 1.5 to 1.6 degrees of play, 0.20 to 0.21 of cord. [M]
- The points the feature uses each lie in the right V5 part. Drum, horn, servo, cradle and floor hole miss each other, the cords, the fairleads, the cords job's gates and drum lips, and the lock job's corner blocks. Smallest gaps: drum to cradle 0.60, drum to servo 0.60. Take 0.15 off for each printed face.
- Drum and horn can turn right round. The legs stay over 10 clear from 0 to 135 degrees.
- The servo goes in from above. A 4 mm driver fits the floor hole with 0.5 to spare.
- Heights, screw length and slot pressure.
- The cords job's feature keeps its lips inside Z4.2 to 7.4 and radius 8, so the two features work together.

**Corrected**
- **Loads were out of date.** The cords job now allows links up to 9.5 N, so 8.5 N of side pull and 110 N mm of torque, not 7.3 and 90.5.
- **Bench weight** was 600 g, below the worst case. Now 1000 g.
- **The fallback did not fit.** A floor pin needs the space used by the screw. Replaced by the bush.
- **The case against the pin was overstated.** The range is 1.4 to 83 N mm, not 6 to 80. The pin still loses, because it cannot share the hole and must be lined up.
- **Doorway removed.** The drum passes under the cradle without it. It is now an option, and wider, because the old one clipped the horn hub by 0.06.
- **Two front feet became one.** The +Y foot was 1.06 from cord 01, not 1.17, and left 0.22, not 0.5, for the horn.
- **Centring.** One pointer over 160 degrees and a 0.1 change allows 0.12 off centre, not 0.05. The limit itself was too strict, so the simple method stays.
- **Horn width** 4.8 would jam in a slot that prints at about 4.7. Now 4.6.
- **Refitting** had no index mark. Two marks and a check added.
- **Spline left** if the screw is lost: 1.2, not 1.5.
- **Feature switches** could be mixed badly. Servo and horn are now one switch, and wrong mixes give an error.
- The drawn servo is now SG92R size (23 x 12.2, 32.5 over the ears [J]).

**Still unproven**
- That the servo shaft takes the side pull. No rating exists. Test 1 decides.
- Every servo and horn size, and the depth of the screw hole.
- How well epoxy holds the horn, and screw grip in PA6-GF.
- Friction, servo bearing positions and servo play.
- That `AstrosDrumSupport.fs` compiles. It was read through and checked by script for brackets, names, defaults and limits only.
- That V6 matches the V5 export.
- The fit checks use sample points about 0.3 apart, so gaps are good to about 0.1.

## Onshape notes

- Order: "Astros V5 cable and pin routing", then the cords feature, then "Astros V6 drum support and servo joint". Legs stowed.
- The feature deletes the sample horn and the plain motor block and puts real shapes in their place. It changes the drum, cradle and shell.
- Read the notices. Expected contacts are listed as ignored. "Please look" lines name anything else that touches. The lead saddle touching the servo top is expected.
- The drawn servo lead no longer meets the servo, because the real case ends 5 sooner. Ignore it or move it.

## Files

- `AstrosDrumSupport.fs`: the feature. `support_sizing.py` and `.txt`: final numbers. `check_fit.py` and `.txt`: final fit check.
- `check_geometry.py`, `check_numbers.py`, `geometry_facts.md`, `options.md`, `measure.py`: history. They test or discuss the first version.
