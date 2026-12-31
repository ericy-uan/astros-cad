# V6 single-servo leg drive: fixes

31 December 2026. Calculated and checked against exported parts. **All four fixes, the core and the circuit boards are now in the V6 CAD, but nothing has been printed or bench tested.** The notes for the first four were written before that, so they still say the scripts are not compiled.

One SG92R servo pulls three cords and opens all three legs.

| Folder | What it adds | Main limit |
|---|---|---|
| [stow](stow/design.md) | Magnet catch that holds each leg shut, tuned to 42 to 46 g | The real magnet pull may differ by about 20% |
| [lock](lock/design.md) | 2 mm steel pin and light spring that lock each leg open | Fails at 20 g on one leg. Borderline at 5 g on one leg |
| [cords](cords/design.md) | Short fishing-line link in each cord, which snaps if a leg jams | Must break between 6.0 and 9.5 N |
| [support](support/design.md) | One screw clamping the drum to the servo, and proper servo mounts | Needs a 1000 g side pull test |
| [core](core/design.md) | Parachute plate, spine, lid screws and switch opening | About 2 times spare at 50 N by hand sums. Not pull tested |
| [boards](boards/design.md) | The real [carrier PCB](../../pcb/carrier/README.md), board positions, wire routes, antenna and air holes | PCB passes KiCad's checks but has not been made. Some board heights are guesses |
| [vehicle](vehicle/design.md) | Mass, parts, cost and ten [bench tests](vehicle/bench_tests.md) | About 295 g before ballast with the core and boards in. Cost will probably pass £400 |

## Overlap check in Onshape

`AstrosFullCheck.fs` tests all 95 parts against each other with the legs folded, then swings each leg to 15, 45, 90, 120 and 134 degrees against every part that does not move with it.

- The only overlaps are with the drawn folded cords. That cord is drawn in its folded position only, so a swinging leg passes through it. Nothing else clashes.
- With the dish ring fitted, the folded can is 114.7 mm tall (limit 115) and stays inside 66 mm diameter. The antenna stands 29.7 mm above the lid (limit 30).
- Not tested: legs against each other while moving, angles in between, bending and print tolerance.
- The finished core, with its boards and wires, lifts out of the can, and the battery out of the core, without a clash.

## Still missing

A made and tested PCB, and radio and GPS tests with the steel strip and battery fitted. The master switch and some board heights are guesses until they are measured. A hard landing on one leg will probably break it.

The scripts named `check_fit*.py` need the exported parts and the `review` folder of [v6-servo-drive](../v6-servo-drive). Replace `PROJECT` with your own path.
