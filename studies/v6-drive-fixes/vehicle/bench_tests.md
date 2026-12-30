# V6 bench tests

Ten short tests, in order. Each needs a number written down. The "Basis" column says where each pass mark comes from: **school rule**, **calculated** (a sum gave the limit, not a test) or **our choice** (change it if your teacher prefers).

**Safety for every test**

- Wear safety glasses. Tie back hair. Keep fingers out of the leg slots when power is on.
- Put a box with a towel under anything that hangs. Keep feet clear.
- Never stall the servo for more than 2 seconds. Rest it for 30 seconds.
- To turn a pull in newtons into grams, multiply by 102.

**Battery safety (lithium)**

- Charge only with a teacher in the room, on a hard surface that cannot burn. Unplug when full.
- **Never plug USB into both boards at once.** Both contain chargers.
- Never pull, squash, drill near or tie cord to the real battery or its wires. Use a dummy block of the same size and mass.
- Stop if it is dented, swollen, smells or feels hot. Tell a teacher.

| Test | Pass mark | Basis | Our result |
|---|---|---|---|
| 1 Stall torque at 4.2 V | 173 N mm or more | calculated | ____ |
| 2 Current at 5 V, as flown | servo 0.75 A or less, battery 1.2 A or less, no twitch, no resets | seller's limits, our choice | ____ |
| 3 Hinge friction | 7 g or less at Z40 | calculated | ____ |
| 4 Catch force | 42 to 46 g at Z40 | calculated, catch job | ____ |
| 5 Lock pin | 20 out of 20 per leg, holds a 1.6 kg load | our choice | ____ |
| 6 Link break load | every one 612 to 969 g | calculated, cords job | ____ |
| 7 One leg jammed | the other two open fully | needed by design | ____ |
| 8 20 g hold | nothing opens, moves or cracks | school rule, our method | ____ |
| 9 Drop and descent | no damage at 0.25 m; 10 to 15 m/s | our choice; school advice | ____ |
| 10 Parachute attachment | 50 N for 60 s | school rule, our time | ____ |

---

## 1. Servo stall torque at 4.2 V

**You need:** servo, clamp, stiff lever with a mark 25 mm from the shaft, kitchen scale (2 kg or more), bench supply at 4.2 V with a 2 A limit, voltmeter, servo tester, phone.

1. Clamp the servo so the lever is level and its 25 mm mark presses straight down on the scale.
2. Zero the scale. Check that the voltage is 4.1 to 4.3 V.
3. Film the scale and voltmeter. Tell the servo to turn 10 degrees into the scale for 1 to 2 seconds, then back off.
4. Rest 30 seconds. Do it three times.
5. Torque in N mm = grams x 0.245.

**Record:** the lowest of three readings, and the voltage while pushing.
**Pass:** 173 N mm, which is **705 g**. A good SG92R should give about 870 g. Below 705 g, do not fly it.
This mark is only right with the 5 V board. Do not run the servo straight from the battery.

## 2. Servo current and power supply

**You need:** test 1 setup with the **2 kg** scale (a good SG92R gives about 1040 g at 5 V), two current meters (INA219 sensors, or multimeters on the 10 A range), voltmeter, boost board, capacitor, transistor, Feather, real battery. **Teacher present.**

**Part A, on the bench supply.** Set 3.7 V and a 2 A limit in place of the battery.

1. Wire it as it will fly. Put one meter in the servo's red wire and one in the supply's red wire.
2. Switch on ten times. Count how many times the 5 V output starts. Watch the horn: it must not twitch.
3. Record the servo current moving freely, then in a 1 second stall. Do three stalls, 30 seconds apart.
4. Stop here if a stall takes more than 1.2 A from the supply. First turn the radio off while the servo moves and try again. If it still fails, do not use the battery. Ask your teacher.

**Part B, on the real battery.** Only if Part A passes.

1. Use a part-used battery, about 3.6 V at rest. That is harder than a full one.
2. Do three 1 second stalls, 30 seconds apart. Watch the Feather's log for restarts. Touch the battery each time. Stop if it feels warm.

**Record:** moving current, stall current at the servo and at the battery, lowest battery voltage, lowest 5 V reading, starts out of 10, twitches, restarts.
**Pass:** servo 0.75 A or less, battery 1.2 A or less, 10 starts out of 10, 0 twitches, 0 restarts, 5 V output stays above 4.75 V (our choice).
If the Feather restarts, try feeding it from the 5 V output instead, then repeat. A multimeter misses very short peaks.

## 3. Hinge friction

**You need:** one leg fitted, cord removed, catch disengaged, thread, paper clips, 0.1 g scale, smooth round rod.

1. Lay the can on its side with this leg's hinge pin pointing up and down, so gravity does not help or hinder.
2. Tie thread to the leg at Z40 (29.5 mm from the pin). The hard arm ends near Z42 and the soft pad starts, so do not pull higher. Pass it over the smooth rod and tie a small loop in the end. Do not use a cup: a paper cup can weigh more than the 2 g you are looking for. Pull straight outwards.
3. Hang clips on the loop one at a time until the leg keeps moving. Weigh the clips and thread.
4. Repeat at about 45 and 90 degrees, with the thread square to the leg.

**Record:** the biggest grams for each leg.
**Pass:** 7 g or less (2.0 N mm, the bad case in the torque sums). Aim for 2 g. If the three legs differ by more than 3 g, clean the hinges (our choice).
The rod adds a little friction of its own, so the true value is slightly lower.

## 4. Catch force

Numbers from `stow/design.md`, 29 Dec. If that file changes, use the file. Tune the catches on the bench first, as it says.

**You need:** catches fitted, battery and steel strip in place (steel can change a magnet's pull), cords slack, thread, cup, water, dropper, 0.1 g scale.

1. Lay the can on its side with the test leg underneath, so it would fall open.
2. Hang the cup from the leg at Z40. Add water slowly until the catch lets go.
3. Weigh the cup and water. Add 1 g for the leg's own weight. Then **take off the drag** of the hinge and lock pin: swap the arm magnet for a non-magnetic dummy of the same mass, repeat steps 1 and 2, and subtract that reading. The drag is about 5 g, or up to 14 g with dirty hinges (calculated), so it can hide a weak magnet.
4. Do ten releases for each leg.

**Record:** lowest and highest grams for each leg, and the drag you took off.
**Pass:** every release between **42 and 46 g** (0.41 to 0.45 N). Do it again after 30 open and close cycles, and after a week folded.
Below 41 g a leg may open at twice 20 g (PA6-GF arm, steel screw). Above 46 g the cords pull harder and a link could snap.
Confirmed by the catch job, 29 Dec: 42 to 46 g with the drag taken off. Never fly a leg whose catch has not been tuned.

## 5. Lock pin seating

**You need:** complete can, two people, 1.3 kg of weight (a water bottle), flat board.

1. Open the legs with the servo. Slide the reset rod in gently: it stops at about 17 mm if locked, about 22 mm if not (lock job).
2. Do 20 openings: 7 upright, 7 on its side, 6 upside down. Reset using the lock job's steps.
3. Stand the can on its open feet. Rest the board and bottle on top and steady it with loose hands. The total is about 1.6 kg, which copies a 5 g load shared by three legs.
4. Hold 10 seconds.

**Record:** seated pins out of 20 for each leg, and any leg that folds.
**Pass:** 20 out of 20 on all three legs, and no leg folds.
**This does not prove the pin survives a landing.** We chose 5 g because it is safe to do by hand. `buildability.md` estimates 100 to 340 g for a real landing.
The old V5 pin is expected to **fail**: sums say its magnet is too weak to pull it in. Test the new spring pin.
Also do the lock job's own test on a spare corner and arm: 17 N, then 21 N, on one foot.
**LOCK job, confirm or change:** load ____.

## 6. Link break load

Numbers from `cords/design.md`, 29 Dec. If that file changes, use the file.

**You need:** at least 20 links tied exactly like the flight ones, hook, empty bottle or bag, jug, scale, box with a towel.

1. Hang a link from the hook, with the bottle just above the towel.
2. Pour in water slowly until the link breaks. Weigh the bottle and water. Do **ten** links.
3. Then hang **500 g for 10 seconds** on every link you will fly. Throw away any that slip or look damaged.

**Record:** all ten break weights and where each broke.
**Pass:** all ten between **612 and 969 g** (6.0 to 9.5 N). One bad link fails the batch: change the knot or line and start again.
**Why:** a normal opening may pull 4.6 N (470 g) on each link, or 5.1 N (520 g) if the catch drifts (calculated). Links that break below 612 g could snap in a normal opening.
Confirmed by the link job, 29 Dec: 0.12 mm fluorocarbon, 2.5 lb, 8.5 mm from hook to hook, proof load 500 g. Knots are in `cords/design.md`.

## 7. One leg jammed

**You need:** complete can, spare links, strong tape or a small clamp, phone on slow motion.

1. Hold one leg shut. Run the opening command once. **Never hold all three legs shut:** every link could break.
2. Film where the broken end goes.
3. Fit a new link. Repeat with the leg held at about 45 and 90 degrees. Then do the same for the other two legs.

**Record:** angle reached by each free leg, whether the link broke, peak current.
**Pass:** both free legs reach their stops and lock, every time. No loose cord catches the drum.
If a leg jams after about 110 degrees, the link may not break. That is expected if the other two still open.
**SUPPORT job, confirm:** the drum must not rub or lift during a jam. Limit ____.

## 8. 20 g hold

"20 g" means each part feels 20 times its weight. It is the school's launch limit.

**You need:** luggage scale, cord, scale, soft foam (100 mm or more), phone on slow motion, ruler, dummy battery block.

**Part A, steady pull**

1. Pull each part along the can, then sideways, for 10 seconds. Pull with 20 times its mass:

| Part | Pull |
|---|---:|
| **Dummy** battery, 23 g, in the real strap. Never pull the real one | 460 g |
| Steel strip | 20 x (strip + screws): **about 0.9 kg for 43 mm, 1.2 kg for 60 mm, 1.6 kg for 80 mm** |
| Any other part | its mass x 20 |
| Leg at Z40, catch only | 16 g. Test 4 already asks for twice this |

**Part B, sharp stop**

1. Legs folded, **dummy** battery fitted. Drop the can 0.5 m onto the foam beside a ruler: base first, side first, then lid first. Three times each.
2. Read from the video how far it sank before it stopped. Average g = 500 / stopping distance in mm.
3. **A drop only counts if it stopped in 25 mm or less**, which is 20 g or more. If it sank further, use firmer foam and repeat.
4. If everything passed, and only with a teacher: fit the real battery and do one base-first drop with the logger running. Check the battery before and after.

**Record:** movement in mm, any leg opening, the stopping distance for every drop.
**Pass:** nothing moves more than 0.5 mm in Part A (our choice). In Part B, every direction has three drops of 25 mm or less, no leg opens and nothing cracks. In step 4 the log has no gap.
This is only a rough copy of a launch. The peak is higher than the average, and it is very short. Many small motion sensors stop at 16 g, so they cannot show 20 g: check your sensor's data sheet. Do not swing the can round on a string.

## 9. Drop and descent

**You need:** grass, tape measure, phone on slow motion, dummy battery, soft bag, scale, a teacher.

**Part A, landing.** Dummy battery fitted. Open and lock the legs. Drop onto grass from 0.1, 0.25, 0.5 and 1.0 m. Check after each drop and stop if something breaks.

**Part B, parachute speed.** A full-weight can needs a fall of about 17 m to get near its final speed. From a window it reads too slow, and you might wrongly make the parachute smaller. So test it light:

1. Weigh the finished can. Make a soft bag so that **bag plus parachute weighs a quarter of that** (81 g for a 325 g can). A quarter of the mass falls at half the final speed.
2. A **teacher** drops it 5 m from a balcony or stairwell with a proper rail, area below clear. No leaning out. Hold the canopy open by its top and let go.
3. Film the **last 2 m** level with marks on the wall. Speed = 2 / time in seconds. Do five drops.

| Dropped from | Reading for a 10 m/s flight | for 12 m/s | for 15 m/s |
|---|---:|---:|---:|
| 4 m | 4.7 | 5.3 | 6.0 |
| 5 m | 4.9 | 5.6 | 6.5 |
| 6 m | 4.9 | 5.8 | 6.8 |

These readings already allow for the short fall. [Calculated: the canopy opens at once and has the same drag at both speeds.]

**Record:** the first height that damages anything, what broke, and all five speeds.
**Pass (our choice):** no damage at 0.25 m. At 1.0 m nothing falls off. The average speed from 5 m is **4.9 to 6.5 m/s**, which means 10 to 15 m/s in flight (school advice, with 10 as the minimum).
Starting size for a flat round parachute: **250 mm across** gives about 12 m/s at 325 g (10.6 to 13.6, calculated).
A 1 m drop hits at only 4.4 m/s. A real landing at 10 to 15 m/s is much harder, and the leg sums suggest a leg may break if it lands alone. Plan spare legs.

## 10. 50 N parachute attachment

**You need:** the real lines, knots and anchor in a spare printed shell, strong beam, **clamp or strap to hold the shell to the beam**, bag, water bottles, luggage scale, teacher.

1. Clamp the shell upside down by its base, with padding. Nobody holds it by hand. Hang the bag from the parachute lines, 100 mm above the floor.
2. Load to 1, 2, 3, 4, then 5.2 kg. Weigh the whole load with the luggage scale.
3. Hold 5.2 kg (51 N) for 60 seconds. Unload and inspect knots, holes and lid.
4. Repeat with the pull tilted by about 30 degrees.

**Record:** full load, stretch in mm, any crack, slip or lid movement.
**Pass:** holds 50 N for 60 seconds both ways, with no crack or slip and the lid still on.
**Gap:** no V6 part shows where the parachute fixes on. Design that first. The load must go into the shell or spine, not into a push-fit or magnetic lid.

---

## Two whole-can checks

- **Weigh and size (school rule):** 308 to 342 g with everything fitted (the rule is 300 to 350). It must drop through a 66.0 mm ring and stand no taller than 115 mm. Mass ____ g. Balance point Z ____ mm.
- **Three-hour run (school rule):** full battery, everything on and transmitting, teacher nearby. It must still run after 3 hours, then open the legs. Average current must be **300 mA or less** (calculated). Voltage at the end ____ V. Average current ____ mA.
