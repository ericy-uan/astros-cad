# V6 stow catch: what holds the legs folded with the power off

**Decision: a pair of small magnets per leg, one in the arm and one in a printed bracket behind it. They never touch. Take the hinge springs out. Fly the SG92R servo on the 5 V board, not an SG90.**

Tags: [M] measured from the V5 part files, [C] calculated in `stow_sizing.py`, [S] sourced (links at the end), [J] from another V6 job, [A] assumed. Nothing has been printed, pulled or compiled in Onshape. Lengths in mm.

**Changed in checking (29 Dec):** five bracket skins instead of three, roomier magnet pockets and glue gap, hold needed is 0.402 N instead of 0.361, and the pull test in the finished can now takes hinge friction off. See "Checked".

## How it works

1. A small U-shaped bracket is glued inside the can, behind each folded leg. The leg folds into the U and rests on its flat face, so the bracket is also the "fully folded" stop.
2. A 4 x 2 magnet sits in the bracket. A 3 x 1 magnet sits in the leg. They pull towards each other through a thin plastic skin and some tape.
3. When the servo winds the cords, each leg is pulled off its magnet. After 6 degrees only about 13% of the pull is left.
4. To reset, push the leg shut. It clicks home by itself.

## Why magnets won

The catch must hold hard enough, but still let go for the servo. So the question is: **how much does the force change** when a print is 0.15 out, or after a week in storage? With an SG92R the strongest catch allowed is only 1.18 times the weakest allowed at 4.2 V, or 1.47 times at 5 V. [C]

| Idea | Strongest / weakest as printed [C] | Main problem | Result |
|---|---:|---|---|
| **Magnet pair** | **1.27** | Must be tuned once per leg | **Won.** No friction, wear or creep in the force itself |
| Printed PETG bump on a springy strip | 3.7 | Friction alone can change it by 1.46, even after tuning | Rejected |
| 0.5 steel wire spring | 1.9 | Same friction problem, and sharp ends near cords | Runner-up |
| TPU 85A bump | 1.35 before print error | Loses about 26% of its squeeze in 3 days [S] | Rejected |
| Pin pulled out by the servo | does not matter | More parts, needs the drum and cord space, and a stuck pin keeps the leg shut | Only if the magnets fail the tests |

The magnets' own strength can also be about 20% out, which is why every leg is tuned.

## How strong

Pull of the **magnet alone**, at Z40, straight outwards:

| | Pull |
|---|---|
| Needed for 2 x 20 g, worst direction: PA6-GF arm, steel clamp screw | **0.402 N** (41 g) |
| Same with a PETG arm | 0.384 N (39 g) |
| PA6-GF arm with a nylon clamp screw | 0.349 N (36 g) |
| **Accept on every leg** | **0.41 to 0.45 N = 42 to 46 g. Aim for 44 or more** |
| After a further 0.15 mm change either way | 0.364 to 0.509 N |
| Most an SG92R can pull off with 2 x spare | 0.476 N at 4.2 V, 0.593 N at 5 V |
| Most a book SG90 can pull off with 2 x spare | 0.306 N at 4.2 V, 0.389 N at 5 V: **below what we need** |

All [C]. The PA6-GF arm is what the lock job asks for, so use the first row.

**How much spare on 20 g?**

| PA6-GF arm, steel screw | Spare [C] |
|---|---:|
| Tuned, 42 to 46 g | 2.04 to 2.24 x |
| Tuned to 42 g, but 40 C on the day | 1.94 x |
| Tuned to 42 g, then the gap grows 0.15 | **1.81 x** |
| Both | **1.73 x** |

So a tuned catch meets the 2 x rule. A catch that has drifted **still holds 20 g but misses 2 x**. That is why you test it again just before the flight. A nylon M2 clamp screw would put the drifted case back to 2.09 x, if the cords job finds it grips well enough.

**Will it still let go?** Bad-case friction, lock pin drag included, with the cords job's drum and hub sizes:

| Catch | Peak servo load | SG92R spare at 4.2 V / 5 V | Force in each cord | Weakest good link (6.0 N) has |
|---|---:|---:|---:|---:|
| Bottom of the band, 0.41 N | 96 N mm | 2.24 / 2.67 x | 4.31 N | 1.39 x |
| Top of the band, 0.45 N | 103 N mm | 2.09 / 2.49 x | 4.62 N | 1.30 x |
| Same, then 0.15 closer | 113 N mm | 1.90 / 2.26 x | 5.09 N | 1.18 x |
| Never tuned, strongest print | 134 N mm | 1.60 / 1.90 x | 6.04 N | **0.99 x** |

- Even an untuned catch lets go with an SG92R, but it could snap a good link. **Never fly untuned.**
- The servo must stall at **206 N mm or more at the voltage you fly**. That is 173 at 4.2 V if you fly the 5 V board (vehicle job).
- A book SG90 gets 1.51 x at 4.2 V. A weak copy gets 1.00 x and may stall with the legs shut.
- 20 g along the can hardly loads the catch, because the leg's weight sits almost directly above its hinge. [M]

## Hinge springs: remove them

An opening spring fights the catch all through storage. Every 1 N mm of spring needs 2 N mm more catch, and there is little room for that. A closing spring would load the servo for the whole swing.

- **Last few degrees:** the cords do this. The cords job turns the servo to 94.5 degrees, which stretches the weak links and presses each leg on its stop with 3.7 N mm or more in the bad case. [C, J]
- **After power off:** only the lock pin holds the leg open. Do not count on the servo gears or this catch.
- **The hinge pin must change too.** The old pin is thinned to 1.1 where the spring sat. With the spring gone the leg would rattle by 0.45. Fit a plain 2.0 steel pin, 12 long, and drill the arm 2.1. The feature does both. The pin goes in from the +Y side, through the wall hole the lock job cuts.

## Sizes

| Part | Size | Tolerance |
|---|---|---|
| Shell magnet | dia 4 x 2, N45 (N35 also works, with a thinner skin) | +/-0.1 |
| Arm magnet | dia 3 x 1, N48 | +/-0.1 |
| Magnet height | Z40, on the leg centre line | +/-0.5 (5% weaker at 0.5 off) |
| Skin in front of the shell magnet | **1.6 drawn. Print 1.2, 1.4, 1.6, 1.8 and 2.0** | +/-0.15, then tune |
| Arm magnet below the arm face | 0.2 | +/-0.1. It must never stick out |
| Trim tape on the bracket face | 0.10 drawn, 0 to 0.2 in use | up to 4 layers of about 0.05 |
| **Total gap, magnet to magnet** | **1.90** | set by the pull test |
| Bracket | 14 wide, 6.4 high (Z36.8 to 43.2), 4.0 thick behind the arm, 0.53 g | +/-0.2 |
| Glue gap, feet to shell | 0.3 | sand the feet if they rub |
| Gap each side of the arm | 0.6 | at least 0.3 |
| Bracket pocket / arm pocket | dia 4.4 x 2.4 / dia 3.3 x 1.2 | magnet must drop in |
| Hinge pin / arm bore | 2.0 / 2.1 | drill the bore |

**Clearances** [M, `check_fit.py`, 0 to 135 degrees, all three legs]:

| Bracket to | Gap | If both parts print 0.15 fat |
|---|---:|---:|
| Arm and pad, sides | 0.60 | 0.30 |
| Cord clamp screw head (closest at 3.5 degrees) | 0.70 | about 0.40 |
| Battery, bracket 02 (vehicle job's present position) | 1.81 | 1.66 |
| Same with the 2.0 skin | 1.44 | about 1.3 |
| Steel strip, bracket 03 | 2.60 | 2.45 |
| Servo lead saddle, leg 01 | 1.6 (1.2 with the 2.0 skin) | - |
| Servo box | over 8 | - |

The bracket slides in from the top of the can without hitting anything in the part files. The plastic between the arm pocket and the socket for the pad is 0.71 thick, so check the slicer fills it. Nothing is added outside the can.

## Buy

| Item | Need | Price seen [S, check it] |
|---|---|---|
| 4 x 2 disc magnets | 3 + spares | EUR 0.26 each, or a GBP 6.10 pack (N35) |
| 3 x 1 disc magnets | 3 + spares | EUR 0.22 each |
| 2.0 steel rod | 3 x 12 long | not looked up |
| Thin tape (about 0.05), epoxy | have | - |

Any grade from N35 up can be used, because each leg is tuned. N35 for both is about 25% weaker, so you would use the 1.2 or 1.4 skin.

## Print and build

1. Print the brackets in PETG standing up, U-shape flat on the bed, 4 walls, no supports. **First print one of each skin (1.2, 1.4, 1.6, 1.8, 2.0)** by changing one number in the feature. Then print more of the ones you need.
2. Print the arms with the pocket. The magnets should drop in. If they are tight, scrape the **sides** of the pocket. Do not run a drill to the bottom: its point would thin the skin.
3. **Mark the magnets.** Stack them all in one column and put a dot on the top face of each. Every dot faces the middle of the can. If a leg pushes away, one magnet is the wrong way round.
4. Glue the arm magnet in, 0.2 below the face. Check with a ruler edge. Glue the shell magnet in from the back, pressed right against the skin.
5. **Tune on the bench, before gluing brackets into the can.** Fix the bracket and a loose 2.0 hinge pin to a board, so the leg lies on the tape and nothing rubs its sides. Leave the lock pin out. Fit the pad, clamp screw and link. Turn the board over so the leg would fall open. Hang a cup from the leg at Z40 and add water until it lets go. Weigh the cup and water, and add 1 g for the leg.
   - Start with the thickest skin that is still **too strong**.
   - Add tape to the bracket face. Each layer takes off about 4%. If it needs more than 4 layers, use the next skin.
   - Stop at 42 to 46 g, 44 or more if you can. Label the bracket and leg as a pair.
6. Sand the shell bore and the bracket feet. Fold the leg and let the bracket click onto it. Centre it with card each side, set Z40, and check that the leg does not stick out past a 66 ring. Epoxy the feet to the wall. Keep glue out of the slot.
7. Set the cord lengths **after** this, because the tape sets the folded angle.

## Test in the finished can

The hinge and the lock pin rub, and that **adds 5 to 14 g to the reading** [C]. A reading of 42 g could hide a magnet of only 28 g. So measure the rubbing and take it off:

1. Battery and steel strip fitted, cords slack. Lay the can so this leg's hinge pin points up and down. Pull straight out at Z40 with a thread over a smooth rod.
2. **Drag:** start with the leg about 20 degrees open, where the magnet does nothing. Note the grams that just move it.
3. **Total:** start with the leg folded. Note the grams that open it.
4. **Catch = total minus drag.** It must be 42 to 46 g. If the drag is over 14 g, clean the hinge first.
5. Do 10 pulls per leg, then 30 open and close cycles, then a week folded. Test again on the morning of the flight.

**Reset:** servo back to the stowed command first, push the lock pins back, then push each leg shut until it clicks. Cords cannot push, so a cord that is still wound will pull the leg open.

**Tune later:** open the leg and add or peel tape through the slot.

## How it can fail

| What | Sign | What to do |
|---|---|---|
| Grit or steel dust on a magnet | Leg sits proud, weak pull | Wipe both faces before every flight |
| Tape peels or wears | Reading creeps up | Change the tape, test again |
| Bracket comes unglued | Leg loose, bracket stuck to the leg | Pull each bracket with 1 kg after the glue sets |
| Arm magnet comes out | Leg does not click | Tug test, more epoxy |
| Leg pushed in too hard | Cracked bracket | Push gently. 30 N gives about 0.7 MPa on the glue and 6 to 11 MPa in the plastic [C] |
| Weak copy servo | Stalls with legs shut | Test the servo first |
| Wires or plates behind the bracket | Bracket will not fit | Keep X20 to X30 clear at Z36 to 44 beside each leg |
| **Magnets upset the compass** | Heading wrong, and jumps when the legs open | See below |

**Compass:** if the electronics use one, tell whoever owns it. On the can's centre line the six magnets add about 190 uT at Z75 and 53 at Z95. The Earth gives about 50. It changes by about 40 uT at Z75 when the legs open. [C, rough] Calibrating with the legs folded will not fix it after they open. Put the sensor as high as you can, or do not use the heading.

## Assumed, not known

- Magnet pull is good to about 20%. Two different methods agree [C], but only the cup of water decides.
- Steel M2 x 4 screw 0.20 g. Weigh a finished leg: PA6-GF with the steel screw should be about 1.9 g, PETG about 1.8.
- Friction, air load, lock pin drag and link strength come from the other jobs.
- The SG92R's catalogue torque, and that torque rises in step with voltage.
- V6 has the same arms and shell as the V5 export. Spine, wires and boards are not in the CAD.
- 20 g is the launch figure. Being knocked about on the ground can be far worse and may open a leg.

## The CAD feature

`AstrosStowCatch.fs`, "Astros V6 stow catch". Put it after "Astros V5 cable and pin routing", with the legs folded, before any feature that poses the legs. Best after the cord link and lock features too, so its check can see the clamp screws. It adds 3 brackets and 6 magnets, cuts 3 arm pockets, removes the 3 hinge springs and makes the hinge pins straight. Each has a switch. It gives an error if a part is missing. The drawn 0.10 gap between arm and bracket is the tape.

If the old V5 brake release bridge is still on leg 01 (about X24 to 25, Z38 to 42), delete it. It sits where bracket 01 goes.

## Checked

By two checkers and then the checking lead, 29 Dec 2026, by calculation and from the STL files. **None of it is a bench test.**

**Confirmed**
- Magnet pull 0.428 N at a 1.90 gap, +13 / -11% for 0.15, 4% per tape layer (two different methods, three separate scripts).
- Worst direction for 20 g is sideways. Along the can it is almost nothing.
- Servo and cord figures match the cords job's own table.
- Every point used to find a part is inside the right body. Brackets, magnets and pockets clear everything in the export from 0 to 135 degrees, and the brackets can be slid in.
- Removing the springs, and the comparison with bumps, wire and TPU.

**Corrected**

| Was | Now |
|---|---|
| Needs 0.361 N, screw taken as 0.15 g, PETG arm | 0.402 N, with a 0.20 g screw and the PA6-GF arm the lock job wants. The band is still enough, by 2% |
| "Still 2.0 x after 0.15 of drift" | 1.81 x (PA6-GF) or 1.90 x (PETG), and less when warm |
| Three skins, 1.2 to 1.6 | Could not tune about 1 case in 5. Five skins, 1.2 to 2.0, cover every case tried |
| Pockets 0.2 over size, glue gap 0.1 | A print 0.15 fat would not take the magnets or fit the wall. Now 0.4 and 0.3 over, glue gap 0.3 |
| - | That fat print also drops the pull to 0.365 N with no tape. The 1.4 skin brings it back to 0.428 N |
| "Every reading in the can 42 to 46 g" | Hinge and lock pin drag must be taken off first |
| "Move the battery 2 mm" | The vehicle job has already moved it. The gap is 1.81 |
| Drill the pockets clean | Scrape the sides only |
| Old 87.5 degree servo command | The cords job's 94.5 |
| Compass not mentioned | Warning added |
| Feature did not check the clamp screw | It does now, at 0, 3.5, 45, 90 and 135 degrees |

**Still unproven**
- The real pull of any magnet pair, and whether it stays put over 30 cycles, a week folded, or a warm day.
- Hinge friction and lock pin drag, and so every servo and cord figure.
- That the team's SG92R gives its catalogue torque.
- Glue strength on PETG, and what a hard knock does.
- That `AstrosStowCatch.fs` compiles. It was read line by line and checked for brackets, names, defaults and limits only.

## Files

- `AstrosStowCatch.fs`: the feature. `stow_sizing.py` and `.txt`: final numbers. `check_fit.py` and `.txt`: final fit check, which reads its sizes from the feature.
- `check_numbers.*`, `check_fit_checker*`, `options.md`: history. They test or discuss the first version.

## Sources

- Magnets: [4 x 2 N45](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-4mm-2mm_S-04-02-N), [3 x 1 N48](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-3mm-1mm_S-03-01-N), [4 x 2 N35 UK](https://www.first4magnets.com/product/4mm-dia-x-2mm-thick-n35-neodymium-magnet-038kg-pull-19727). Sizes, grades and prices were read from these pages by a checker. UK delivery was not checked.
- TPU squeeze loss: [Ultrafuse TPU 85A data sheet](https://www.dream3d.co.uk/wp-content/uploads/2022/12/Ultrafuse_TPU_85A_TDS_EN_v2.5.pdf)
