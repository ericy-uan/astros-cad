# V6 single-servo leg drive: fixes

30 December 2026. Calculated and checked against exported parts. **Nothing here has been printed or bench tested, and none of these four scripts has been compiled in Onshape yet.**

One SG92R servo pulls three cords and opens all three legs.

| Folder | What it adds | Main limit |
|---|---|---|
| [stow](stow/design.md) | Magnet catch that holds each leg shut, tuned to 42 to 46 g | The real magnet pull may differ by about 20% |
| [lock](lock/design.md) | 2 mm steel pin and light spring that lock each leg open | Fails at 20 g on one leg. Borderline at 5 g on one leg |
| [cords](cords/design.md) | Short fishing-line link in each cord, which snaps if a leg jams | Must break between 6.0 and 9.5 N |
| [support](support/design.md) | One screw clamping the drum to the servo, and proper servo mounts | Needs a 1000 g side pull test |
| [vehicle](vehicle/design.md) | Mass, parts, cost and ten [bench tests](vehicle/bench_tests.md) | About 281 g before ballast. Cost will probably pass £400 |

## Still missing

Parachute attachment, master switch opening, lid fixing and an internal spine. A hard landing on one leg will probably break it.

The scripts named `check_fit*.py` need the exported parts and the `review` folder of [v6-servo-drive](../v6-servo-drive). Replace `PROJECT` with your own path.
