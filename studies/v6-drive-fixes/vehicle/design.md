# V6 mass, servo and power: the choice

**Update, 30 Dec:** the spine, parachute attachment, switch opening and lid fixing now exist. See `../core/design.md`. The steel strip there is **31 mm**, not the length given below, because the dish ring and real part masses are now counted.

Tags: **[M]** measured from the CAD export, **[S]** sourced (links in `parts.md`), **[T]** team file, **[C]** calculated, **[A]** assumed. Nothing has been weighed or bench tested. Sums: `mass_v6.py`, `size_v6.py`, `check_space_v6.py`. Lengths in mm.

**Status: checked and corrected 29 Dec 2026, using the other jobs' designs of that evening. See "Checked" at the end.**

## The answer

1. **V6 comes to about 281 g [C], so it is 19 g too light.** The likely range is 265 to 296 g. If every guess is low or high together it is 221 to 340 g.
2. **Add one steel strip, cut to length after you weigh the finished can.** Aim for 325 g. At 281 g the strip is 25 x 5 x 43 and weighs 44 g with its screws.
3. **Use a genuine SG92R servo on the 5 V boost board.** It has 2.95 times the worst torque in the torque study [C]. Its catalogue torque is not proved, so test yours. It is already in the workbook at £4.
4. **Leave out the carbon tape and the lid magnets.** That saves 38 g and £15.98.
5. **Money is very tight.** Best guess £385 of £400, before the catch, lock, link hardware and support jobs add their parts. The high guess is £415, which is over the limit. Borrow cord, rod, screws and filament from school.

**The biggest gap:** the strip needs a spine to bolt to, and no spine is in the CAD we read. Decide the spine first.

## Ballast: what we compared

| Idea | Good | Bad | Result |
|---|---|---|---|
| **Steel strip bolted to the spine** | One cheap part. A hacksaw sets the mass. Sits low, opposite the battery | Needs a spine or plate with two holes | **Chosen** |
| Large washer glued under the floor | Lowest place, no cutting | If the glue fails, 41 g of steel falls from the sky | Rejected, unsafe |
| 50 wide washer inside, above the servo | Off the shelf | Blocks the 62 long battery, which must stand upright | Rejected |
| 2000 mAh battery | More running time | Only +11 g, £10, and it hits the draft catch bracket | Rejected as things stand |
| Dish ring under the floor | May help landing | Only +7.2 g | Fine as an extra, not enough alone |
| Keep lid magnets and carbon tape | Gets to 319 g with no strip | Carbon fibre conducts, so it can weaken radio and GPS. 23 g of magnets sits high up. The can still needs a proper lid fixing | Rejected |

## The strip

| Item | Value |
|---|---|
| Material | Mild steel flat bar, 25 x 5, 0.981 g per mm [C] |
| Length | (325 - weighed mass - 2) / 0.981, but never under 31. Over 80, see "Two strips". Tolerance ±1 |
| Place | X -12.5 to 12.5, Y -14.5 to -9.5, bottom at Z22 |
| Holes | Two Ø3.2, 8 and 23 from the top end, on the centre line. If the strip is shorter than 43, move it up so the lower hole is at Z42 or higher. Then no screw head can touch the servo |
| Fixing | Two **M3 x 16** screws with lock nuts, through a 3 thick plate. (M3 x 12 only just reaches the end of a 4 tall lock nut) |
| Battery | Opposite side: 35 x 5 x 62, upright, **X -13.5 to 21.5**, Y 9.5 to 15, Z22 to 84. Strap plus foam |

**The battery is 4 off centre on purpose.** Centred, it leaves only 0.03 to the catch job's bracket on leg 02. Moved over, it clears it by 1.7.

**Fit [M]**, against the V5 export and the draft catch brackets, smallest gaps:

| Space | Cradle | Catch bracket | Servo box | Shell | Nearest folded leg |
|---|---:|---:|---:|---:|---:|
| Strip, 80 long | 1.9 | 2.6 | 3.0 | 6.7 | 6.7 |
| Battery | 1.9 | 1.7 | 3.0 | 4.0 | 5.9 |

The spine, wiring, plates, other boards and screw heads are not in the CAD, so check those by hand. Run `check_space_v6.py` again if the bracket changes.

| Weighed, everything fitted | Do this |
|---|---|
| Under 246 g | First check that nothing is missing. Then use two strips, below |
| 246 to 292 g | One strip, using the formula |
| 293 to 307 g | One 31 long strip (ends at 325 to 339 g) |
| 308 to 342 g | Nothing |
| Over 342 g | Take mass out |

**Two strips.** Work out the total length from the formula. Cut one piece 31 long. The other piece is the rest, up to 80. Bolt the 31 piece on the outside of the long one, top ends level, with **M3 x 20** screws. The bottom of the short piece must be at **Z47 or higher**. A full-length second strip would hit the draft catch bracket on leg 03. [C]

Worst case with a 1 g scale error, 1 mm cut error and 4 % bar error [A]: a 325 g target ends at 320 to 330 g. A 31 long strip on a 307 g can ends at 343 g at most.

## Balance point

With the strip and packed parachute: X 0.0, Y -0.7, **Z66** [C]. The guessed heights could move it from Z59 to Z74. On its legs with the parachute out it is about Z62. Earlier studies used Z55, so tell anyone running flow or stability work. Tipping on flat ground starts at about 17 to 20 degrees [C]. Measure the real balance point on a ruler edge.

## Servo and power

- Peak torque needed: 86.5 N mm in the bad case (`v6_no_ring.txt`). We want twice that, 173.
- **The other jobs' designs raise the load.** The new lock pin rubs, and the catch is tuned to 42 to 46 g. The catch job puts the peak at 101 N mm. A servo that just passes 173 at 4.2 V gives 206 at 5 V, which is still 2.0 times that. A typical SG92R gives 2.5 times. [C]
- So 173 at 4.2 V is enough **only with the 5 V board**. The catch job asks for 202: that is the torque needed at the voltage you fly, and 206 meets it.
- **Do not run the servo straight from the battery.** At 3.5 V [A] it would need to test at 242 N mm at 4.2 V, and the SG92R's catalogue figure is only 215.
- Normal opening should draw only about 0.55 A from the battery. [C, current taken as proportional to torque]
- **A stall is the problem.** Stall current is 0.65 A, measured by a seller who does not give the voltage [S]. The boost board can give 1.0 A [S]. The battery then supplies about 1.2 A, or 1.7 A in the bad case [C]. Its maximum is 1.2 A [S]. So there is no margin. Three guards: links that snap if a leg jams, the servo signal cut 2 s after the open command, and the radio silent while the servo moves.
- Switch the servo's power with a transistor that starts off. The independent review found the servo could jump and open the legs at power-up.
- Feed the flight computer from the battery, not from the servo's 5 V. **This is not proved.** A 1.7 A stall could pull a part-used battery below the 3.4 V or so that the board needs [C on A]. Bench test 2 checks it. In case it does restart, save the log and an "opened" flag before moving the servo.
- This needs a Y lead after the master switch. **Never plug USB into both boards at once**, because both contain chargers.
- Average current is about 204 mA, 303 mA in the bad case [C from S and A]. A 1200 mAh battery then runs 4.7 h or 3.2 h. The rule is 3 h, so the bad case has almost no margin. Test it.

**Never run the servo with all three legs held shut.** The cords would see about 11 N each and every link could break. The code must not open the legs inside the rocket.

## Clashes between other jobs, for the team to settle

Read from their `design.md` files on 29 Dec. They may still change.

1. **A weak link could snap in a normal opening.** The catch job's top limit gives 4.5 N in each cord. The cords job accepts links from 5.0 N. That is only **1.1 times**, and nothing at all if a catch magnet ends up 0.15 closer. Its 460 g proof load is also 4.5 N. The catch cannot go much lower, because it needs 37 g to hold. So we suggest the cords job raises its lowest break load to about **6.0 N** (612 g, 1.3 times) and keeps 8.0 N as the top. A slightly thicker line may be needed.
2. **What are the arms made of?** The lock job asks for PA6-GF. The catch job and this mass table use PETG. The mass hardly changes, but the catch margin drops to 1.9 times and more nylon must be bought.
3. **Mass and money.** Their notes suggest about 6 g more in total (brackets and magnets 2.4, lock 2, cradle 1, links under 1). That makes about 287 g, and the strip formula deals with it. Their parts are not fully priced, and the £14.83 left will probably not cover them with postage.

## Build order

Print and weigh parts. Assemble everything, including the parachute and wiring. The servo, cradle and drum go in first. The drum slides in on the battery's side, so the battery must be out. The strip and battery go in after them with the spine. Weigh. **Cut the strip with a teacher present, bar clamped in a vice, goggles on.** Drill, then deburr. Cover its edges with tape so it cannot cut the battery. Bolt it on. Weigh again. Write real weights in `WEIGHED` at the top of `mass_v6.py` and run it again.

## How it could fail

| Failure | What to do |
|---|---|
| Strip comes loose and hits the battery | Lock nuts, not plain nuts. Tug test at **20 times the strip's own mass with screws**: 0.9 kg for 43 long, 1.6 kg for 80 long |
| Spine tears at the screws in a hard landing | At 340 g: 74 N per screw for a 43 strip, 134 N for an 80 strip. That is 8 to 15 MPa in a 3 thick printed plate [C]. Low, but acrylic can crack: use printed plate |
| Servo is a weak copy | Test 1 in `bench_tests.md`. A weak copy reaches only 1.42 times the load even at 5 V, and only 1.2 times with the lock pin and catch fitted |
| Final parts are heavier than planned | Cut the strip last |
| The aluminium core is never made | Can is about 229 g without core and plates. Use a printed frame of about 20 g and a strip about 76 long |
| Flight computer restarts during a stall | Test 2. Log and "opened" flag saved first |

## What is assumed

- All workbook masses. The 40 g core and 12 g plates are "to buy" and are not in any CAD we read.
- Heights of electronics, core and packed parachute.
- Printed parts weigh 92 to 102 % of solid (best guess 97 %).
- The V5 export stands in for V6. Its drum, cradle and lock parts are placeholders, 5.0 g in total.
- Stall torque rises in proportion to voltage.
- Transistor board 1 g, Y lead 2 g, battery strap and foam 1 g.

## Decisions and gaps for the team

- **Nobody has designed the V6 parachute attachment.** It must carry 50 N into the shell, not into a push-fit lid.
- There is no opening for the master switch, and no lid fixing, in the CAD (independent review). The school rules ask for an easy-to-reach switch **and** battery.
- Which spine will be made, and where can it take two holes?
- CATCH: ____ g  LOCK: ____ g  LINK: ____ g  SUPPORT: ____ g (type them into `JOB_PARTS` in `mass_v6.py`).

## Checked

Second check, 29 Dec 2026. Two separately written scripts now agree on mass, strip, clearance and money. That checks the arithmetic, not the guesses going into it.

**Confirmed**

- Mass method, steel strip idea, servo choice, 173 N mm pass mark, coupon sizes, arm gap table, tipping angles.
- The older "17 g light" figure included the brake ring.
- Strip space clears everything in the V5 export and the draft catch brackets.

**Corrected**

| Was | Now |
|---|---|
| Battery centred at X ±17.5 | Moved 4 to X -13.5 to 21.5. It was 0.03 from the catch bracket |
| Second strip doubled in thickness | Short outer piece above Z47. Doubling it hit the bracket |
| Three parts missing from the mass table | Transistor board, Y lead, strap and foam added. 276.8 g became 280.8 g |
| 1 kg tug test for any strip | 20 times the strip's own mass |
| M3 x 12 screws | M3 x 16, or M3 x 20 for two strips |
| Steel bar £10.80 | £14.40 with VAT, plus delivery |
| Nylon link line, one postage charge | Fluorocarbon as the cords job chose, up to three postage charges. Best total £377 became £385 |
| Catch limits 32 to 42 g | The catch job's 42 to 46 g |
| Servo straight from the battery, pass mark 208 | Not allowed. It would need 242 |
| SG90 as a backup | Dropped. It would fail our own test 1. The backup is a second SG92R |
| Stall current measured at 4.2 V | Measured at 5 V, as flown, with a limit at the battery too |
| Descent judged from a window drop | A quarter-mass drop that does reach steady speed |
| Battery pulled by a cord, dummy battery "powering" the logger, no limit on the foam stop, person holding the parachute test | All fixed in `bench_tests.md` |

**Still not proved**

- Every electronics, core and parachute mass. No spine, parachute anchor, switch opening or lid fixing exists in the CAD.
- The SG92R's 2.5 kg cm. No independent test was found.
- Battery behaviour in a stall, and the 3 hour run.
- Landing. The lock test copies about 5 g. `buildability.md` estimates 100 to 340 g.
- Prices tagged [A], and stock.
