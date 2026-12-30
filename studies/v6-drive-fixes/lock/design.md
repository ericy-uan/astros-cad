# V6 leg lock: a spring pin in the shell

Sizes in mm, in the frame of leg 01 (X out along the leg, Y along the hinge, Z up from the outside floor). Tags: **[M]** measured from the V5 STL export, **[C]** calculated, **[S]** sourced, **[A]** assumed. Nothing has been built, bench tested or run in Onshape.

## The answer

- **The magnet does not lock the legs.** The gap from pin to magnet is 2.8 [M]. The pull is a few thousandths of a newton at most (best estimate 0.002 N), and rubbing from the cross keeper is about 0.010 N [C]. The keeper alone beats the magnet.
- **New lock:** one plain steel pin, 2 x 10, with a small spring behind it, in a blind hole printed into the shell. The pin rubs on the solid side of the leg hub. When the leg is open, a socket lines up and the spring pushes the pin in.
- **Reset:** push a 1 mm rod in from the other side of the can. It pushes the pin back.
- **Parts:** 8 loose parts per leg become 2. The old pin, seat, cup, cross keeper, keeper spring, bushing, magnet and plug all go.
- **Strength:** fine at 5 g shared by three legs. **5 g on one leg and 20 g shared are borderline**: the plastic is expected to mark and may give way. **20 g on one leg breaks it.** [C]
- **The school's 20 g is a launch load.** The legs are folded then and this lock carries nothing. Landing is the hard case.

## Why this one won

| Idea | Good | Bad | Result |
|---|---|---|---|
| **Pin and spring in a hole printed into the shell** | 2 parts per leg. Reset from outside. About 3x the working area of the old lock [C] | Spring must be wound by hand | **Chosen** |
| Spring behind the existing pin and cup | Smallest change | Still needs a glued cup. No way to reset it. Crushes at about 1.7 g on one leg [C] | Rejected |
| Printed snap latch on the cheek | No bought parts | Its 2 mm nib sees about 58 MPa at 20 g shared. Printed PETG gives way near 47 | Rejected |
| Pawl that drops into a notch on the hub | 37% less force. Strongest | Pivot, pawl and spring for each leg, in space near the cords and fairlead | Backup if tests show the pin is too weak |
| Bought spring plunger | Ready made | About £8 to £12 each, soft 1.0 to 1.5 pin, heavy rubbing, no reset | Rejected |
| Bigger magnet, or servo holding the legs | None | Too weak, or it snaps the cord link | Rejected |

**Cross keeper:** not needed. A landing load pushes sideways on a straight pin, so nothing pushes it out. The spring holds twice the pin's own weight at 20 g [C]. A sharper sideways knock can move the pin, but throwing it right out takes a sideways speed change of about 3 m/s, ignoring friction [C].

## Sizes

| Feature | Size | Allowed | Notes |
|---|---|---|---|
| Pin | 2.0 dia x 10, steel, hardened if you can get it | length +0 / -0.2 | Take 0.3 off the corner of one end and leave the end flat. That end faces the leg |
| Hole in shell | 2.1 dia, Y-3.3 to -15.4, at X26 Z12.5 | +0.05 / -0 dia, depth ±0.2 | Print, then clean with a 2.1 drill |
| Corner block | X23.6 to the wall, Y-6 to the wall, floor to Z14.9 | ±0.2 | Part of the shell. A pad also brings the edge of **both** cheeks in to X23.6 |
| Socket in arm | 2.3 dia x 4.5 deep, 0.3 lead-in | +0.1 / -0 dia, depth ±0.2 | Lines up at 133.5 degrees, **1.5 before the stop** |
| Thicker hub round socket | 4.6 dia, Y-3 to -0.9 | ±0.2 | Wall goes from 0.52 to 1.15 |
| Rod hole through arm | 1.3 dia | ±0.1 | The pin cannot pass it |
| Reset hole, far cheek and wall | 2.2 dia, along X26 Z12.5 on the +Y side | +0.1 / -0 | The pin is also fitted through it |
| Hinge pin hole in the wall | 2.1 dia, along X28 Z10.5 on the +Y side | +0.1 / -0 | Without it the hinge pin cannot be fitted [M] |
| Spring | 0.15 wire, 1.85 outside, 13 coils, 8 long | 1.75 to 1.90 outside, **8.0 to 8.5 long**, up to 1.95 squashed | 0.52 N pushed back, 0.10 N locked [C] |

**Check each spring on a kitchen scale:** at least 8 g when 6.9 long, and no more than 66 g when 2.4 long. A 7.5 long spring can be too weak to hold the pin at 20 g.

**All holes must be drilled, not just printed.** If a hole prints 0.3 small, the pin will not go in at all.

**Will it drop in?** With a **total** hole error of 0.1 in both directions, the stop 1 degree out and 0.05 of hinge play, there is still 0.025 to spare [C]. The old pin misses by 0.18 in the same case. This is thin. If shell and arm are each 0.1 out the same way it misses by 0.12, and if the stop is 0.2 too high it misses by 0.01. These errors do not change once a part is printed, so the 20 openings in "Fit it" find them. Opening the socket to 2.4 wins back 0.05. Setting the socket early makes the difference: if it is wrong, the leg locks up to 2.3 degrees short of the stop, not failing to lock at all.

**Can it drop in early?** Not enough to stop the leg. The hub is solid under the pin until the socket arrives [M], and the socket has room for the leg to carry on to its stop: the pin fits anywhere from 129.4 to 137.6 degrees [C].

**Price of the loose fit:** a locked leg can normally rock back about 5.6 degrees, or 3.5 mm at the foot. The worst case is 8.1 degrees, or 5.2 mm [C].

## Print, buy, make

- **Shell:** PETG, upright as now, **solid** round the block and both cheeks. The block stands on the floor, so it needs no support. Adds about 2 g in total.
- **Arms:** PA6-GF, flat on their side with the socket facing up. **Keep them dry.** Soaked nylon loses half its strength.
- **Pins:** 2 x 10 hardened dowel (DIN 6325). [Fusion Fixings](https://www.fusionfixings.co.uk/products/2-x-10mm-dowel-pin-hardened-ground-steel-self-colour-din-6325.oembed) lists it but showed no stock; its 2 x 8 is about £0.25 to £0.35. You can also cut pins from soft 2 mm silver steel. It would start to bend at about 12 g on one leg [C, strength of 500 MPa assumed], after the plastic has already failed ([2 mm silver steel, about £0.73](https://www.thomas-graham.co.uk/industrial-supplies/fasteners-and-fixings/keysilver-steel/silver-steel-metric.551ssm02)).
- **Springs:** I found no ready made match. Wind them from 0.15 mm piano wire ([Boley sells 5 m](https://www.boley.de/en/shop/1906.spring-steel-wires/538801.spring-steel-wire)) round a rod of about 1.3 to 1.4. Make spares and keep the ones that fit the table. Wear eye protection.
- **Reset rod:** 1.0 mm steel wire, 45 long, with a loop at one end. Mark it 15.7, 17.2 and 21.7 from the tip.
- **Drills:** 1.3, 2.1, 2.2, 2.3 in a hand pin vice.

## Fit it

1. Leg out. From outside, run the 2.2 drill through the wall and far cheek. Then run the 2.1 drill through to the blind hole and stop 34 from the outside of the wall.
2. Clean the arm socket to 2.3 x 4.5 and the rod hole to 1.3.
3. Thread the spring on the reset rod and slide it into the blind hole. Then push the pin in through the reset hole, chamfered end last. No oil or grease: it can make the pin stick.
4. Push the pin back with the rod. Slide a thin strip of drinks can (0.1) over the pin end to hold it. Take the rod out.
5. Fit the arm. Slide the hinge pin (12 long or less) in from the +Y side through its wall hole. The arm must swing freely: if it rubs, file its sides, because the 0.3 gap can close when both parts print fat. Pull the strip out.
6. Open the leg 20 times. It must lock every time. If it misses, open the socket to 2.4.
7. Put tape over the holes to keep grit out and stop the hinge pin sliding back. The arm now stops the pin falling out.

**Is it locked?** Slide the rod in gently. About **17.2** = locked. About 21.7 = the pin has not dropped. About 15.7 = the rod is hitting the side of the arm, so the leg is not open. Check by trying to fold the leg by hand too.

**Reset**
1. Send the servo to stowed, so the cords are slack.
2. Take the weight off the legs. Push the rod in until the pin stops moving.
3. Lift the foot about 7 to 9 (11 to 14 degrees) and hold it there. Pull the rod out. With less lift the pin drops straight back in.
4. Fold the leg. Do the other two.

## Strength

A pin held on one side tips a little, so only about 40% of its length really works. The sums allow for that. The old 63 MPa figure did not: the same load gives about 170 MPa in the old socket.

| Landing | Force on pin | Arm socket: first peak / all yielded | Shell hole: first peak / all yielded | Thin web in cheek, average | Result [C] |
|---|---|---|---|---|---|
| 5 g, three legs | 45 N | 24 / 14 MPa | 20 / 12 MPa | 10 | Fine |
| 5 g, one leg | 149 N | 78 / 47 | 66 / 40 | 34 | **Borderline.** Hole edge marks. Likely fails if the arm is soaked |
| 20 g, three legs | 181 N | 96 / 57 | 81 / 49 | 41 | **Borderline.** Local crushing expected, may fail |
| 20 g, one leg | 595 N | 314 / 188 | 265 / 159 | 135 | **Fails** |

- **First peak** is the pressure at the hole edge before anything gives. **All yielded** is the average once the whole hole is crushing. Damage starts somewhere between the two.
- Compare with 47 MPa for PETG (30 across the layers), 80 for dry PA6-GF and 40 soaked [S, `options.md`].

| Part | Edge starts to mark | Whole hole gives way |
|---|---|---|
| Shell hole, PETG 47 | 3.5 g one leg, 11.6 g shared | 5.9 g one leg (5.3 worst fit), 19.4 g shared |
| Shell hole, PETG 30 | 2.3 g, 7.4 g | not used: crushing is not pulling layers apart |
| Arm, PA6-GF dry | 5.1 g, 16.7 g | 8.5 g, 27.9 g |
| Arm, PA6-GF soaked | 2.6 g, 8.4 g | 4.2 g, 13.9 g |
| Arm, PETG | 3.0 g, 9.8 g | 5.0 g, 16.4 g |

**Two thin webs matter as much as the holes** (`check_web.py`, a rough 2D estimate):
- **Cheek:** 0.78 is left between the lock hole and the hinge hole. At 5 g on one leg it averages 34 MPa, which is over the 30 MPa layer strength.
- **Arm:** 0.63 is left between the socket and the 2.1 hinge bore. At 5 g on one leg it is somewhere from 28 to 70 MPa, and at 20 g shared 34 to 85, against 80 dry.

`buildability.md` estimates landings at 100 to 340 g. Expect a hard landing to damage a leg whichever lock is used. Take spare arms.

## How it can fail

| Problem | What happens | Do this |
|---|---|---|
| Grit or a rough hole | Pin sticks, leg not locked | Clean, tape the holes, use the rod check |
| Weak or lost spring | Same | Pin should pop in by itself. Keep spares |
| Leg stops more than 5.5 degrees short | Socket never lines up | Servo must drive a little past open |
| Hard landing | Hole goes oval, leg sags, then breaks | Look for ovals and cracks between the two holes. Reprint |
| Sharp sideways knock with no load on the leg | Pin jumps back, then the spring returns it if the leg has not moved | Knock test below |
| Pin bent by a hard landing | Jams | Roll it on a flat plate after every landing. Replace if it wobbles |
| Wall at the end of the spring hole is thin (0.87) | Drill breaks through | Tape a depth mark on the drill |

## What it costs the servo

The pin presses on the leg, so it adds drag: +3.5 N mm normally and up to +9.8 in the worst case. The worst peak goes from 86.5 to 96.3 N mm. That leaves SG92R 2.23x, book SG90 1.60x, weak clone 1.07x at 4.2 V [C]. Only the SG92R passes the study's 2x rule. Twice this peak is 193 N mm. The catch adds more, so use the catch job's limit: **reject any servo under 202 N mm at 4.2 V**. A gritty hole could add 16 instead of 9.8.

## Assumed, and for other jobs

- V6 arms, cheeks and old lock parts match the V5 export. **Check this first.**
- Friction 0.20 normal and 0.35 worst. Foot 24.5 from the hinge.
- **Hinge pin:** the corner block closes the -Y end, so the hinge pin must go in from the +Y side. This feature cuts that wall hole, and skips it if it is already there. V6 also needs a plain 2.0 hinge pin, which the catch feature makes.
- **Space used outside the lock area:** the block runs down to the floor and back to the wall (Z2.5 to 8, Y-12 to -19). The STL shows it empty at all three legs [M]. The nearest swinging arm is 3.0 away. The far cheek pad (X23.6 to 24.6, Y3.3 to 6) is 3.1 from the folded cord and 3.8 from the fairlead [M].
- **Cords job:** the thicker hub passes 0.70 from the folded cord [M]. Keep knots away from Y-0.9 to -3 on the hub.

## Test before flying

1. One printed corner and one arm: 50 lock and reset cycles. All must lock.
2. Load the foot to 5 N, 10 N, 17 N (about 1.75 kg, the 5 g one-leg load), then 21 N (20 g shared). After each, look for ovals and for cracks between the lock hole and the hinge hole. **This test decides the strength, not the sums.** A small mark near 12 N is expected. If a web cracks or the foot gains more than 2 mm of play by 17 N, move to the hub-notch pawl.
3. Repeat 20 openings with 0.1 of shim on the stop. If any miss, open the socket to 2.4.
4. Lock the leg, unload it, and knock the can sideways along the pin. Drop it 0.3 m onto foam, on that side. The rod must still read 17.2.

## Checked

By the checking lead, 29 Dec 2026, against the V5 STL and with separate sums.

**Confirmed**
- Magnet cannot pull the pin in: gap 2.8 [M], pull a few mN at most [C].
- Layout, wall of 0.87 behind the spring hole, no clash with any part in the STL, solid hub under the pin until the socket arrives [M].
- Pin forces, servo drag, socket window, reset path, and that 20 g on one leg fails [C].

**Corrected**
- Strength was quoted only for a fully crushed hole. The first peaks are about 1.6 times higher, so 5 g on one leg is borderline, not good.
- Free play: the worst case, 8.1 degrees, was missing.
- Spring length: 7.5 is no longer allowed. A scale check was added.
- Arm to block gap: 3.0, not 3.2.
- Far cheek had only 0.4 beside the reset hole. It now has a pad, giving 1.3.
- Hinge pin hole is now cut by default.
- Reset needs 11 to 14 degrees of lift, not "a few". The rod check has a third reading.
- Script: the cross keeper filter also caught the pin capture on leg 01. The limit is now 11. Pocket fills went from 1.12 to 1.15 radius to avoid slivers.

**Still unproven**
- Nothing has been compiled, printed or tested. The V6 model was not measured.
- Real strength of the holes and the two thin webs.
- Drop-in when several errors add up. Only the 20 openings show it.
- Whether the pin stays in on a hard side impact.
- Whether hand wound springs meet the scale check, and stock of 2 x 10 dowels.

## Files

- `AstrosLockPin.fs`: feature "Astros V6 lock pin". Place it after the routing feature and before anything that poses the legs. Not compiled yet.
- `lock_sizing.py` and `.txt`: the sums. `check_space.py` and `.txt`: the fit check on the STLs. `check_web.py` and `.txt`: the thin webs. `check_numbers.py` and `check_fit*.py`: the independent checks, made before these corrections.
