# V5 fold-out ring: verdict

**V5 as drawn is disproved, because it does not fit folded.** Adding strips along the fins makes it open reliably, to about 87 to 93% of the drawn area in normal cases. That version narrowly misses the opening mark, and it does not fit with one cord either. No version is proven.

Status on 30 December 2026: all planned runs finished. Simulation only. Nothing was built or tested.

## Pass marks, set before the results

- **Fit:** nothing beyond 33.0 mm radius when folded, held only by the ring's own cords.
- **Opening:** at least 90% of the drawn ring area and 95% of the full lip radius, in every normal case.

## Results

| Version | Fit | Opening at 12.5 m/s |
|---|---|---|
| As drawn, one cord | **Fails.** 36.1 to 47.2 mm in all 94 runs | **Undecided.** 73 to 95% of the area, changing only calculation settings |
| As drawn, two or three cords | Just over: 33.3 and 33.2 mm, one run each | Same ring once released |
| As drawn plus fin strips | **Fails** with one cord, 39.1 to 41.4 mm. Extra cords not simulated | 90.8 to 91.4% in all six calculation settings |
| Thin film, glass ribs, strips | One cord fails; extra cords 33.4 and 33.3 mm | **Fails** in all 3 runs in moving air, 70 to 80% |
| Thin film, blue steel ribs, strips | One cord fails: 38.8 mm | Fails in 1 run, 72% |

**Why it does not fit.** The cord at Z66 holds the ribs. The film folds above it are up to 6.2 mm deep by hand calculation, and nothing holds them in. Even with folds pressed nearly shut and a film root that gives, the drawn ring bulges to 36.2 mm.

**Extra cords.** The 0.2 to 0.4 mm overshoot is small enough that this model cannot call it a pass or a fail.

## Drawn ring plus fin strips, other conditions

Steel strips, 0.08 x 6 mm, one along each fin line. One run each.

| Condition | Open area | Lip radius | Meets both marks? |
|---|---:|---:|---|
| 10 m/s | 93.3% | 97.2% | Yes |
| 15 m/s | 89.0% | 95.4% | No |
| Softer folds | 89.8% | 95.7% | No |
| 10 degree tilt | 87.1% | 94.4% | No |
| One rib 25% weaker | 91.5% | 96.4% | Yes |
| Harsh: stiff folds | 85.3% | 93.6% | No |
| Harsh: folds after long storage | 78.7% | 90.6% | No |
| Harsh: full air pressure at release | 89.9% | 95.7% | No |

It opened in every case. The misses in normal conditions are 0.2 to 2.9 points of area.

## Corrections to earlier statements

- "V5 stays shut after long storage" is withdrawn. With the corrected film panel it opens to 65% of the area.
- "V5 stays shut if full air pressure acts at release" is withdrawn. It opens to 95%.
- The thin film and glass rib set was my suggestion. It is worse than the drawn ring.

## Accuracy needed

The other session's runs on the drawn ring suggest that a film root edge 0.5 mm wrong can cut the open area to between 39% and 76%. This was not tested with strips.

## Does the can need it?

Estimated descent speed, using the project's drag figures. The school recommends about 10 to 15 m/s, with a 10 m/s minimum.

| Mass | No ring | Ring 70% open | Ring 86% open | Ring fully open |
|---|---:|---:|---:|---:|
| 300 g | 11.95 | 10.53 | 10.27 | 10.06 |
| 324 g | 12.43 | 10.94 | 10.67 | 10.45 |
| 350 g | 12.91 | 11.37 | 11.09 | 10.86 |

The can is already inside the range without the ring.

## Limits

- The two sessions' runs share one solver, so they are not fully independent.
- An earlier version of the solver cut the film root straight, not curved. Those results are withdrawn and kept in the `INVALID_*` files.
- `cut_test.mjs` checks the corrected film panel against the drawn pattern.
- Air loads are a simple pressure law. The film's crease stiffness is assumed.
- The full lists of 24 normal and 9 harsh cases were not run, because no version passed the first checks.

## Files

- `results.csv`: my runs. `log.txt`: when each ran.
- `cases.py`: case lists, pass marks, and the memory limits.
- `summary.py`: prints the main numbers above.
- `setup.py`: builds `ring_strips.mjs` from the snapshot of the other session's solver.
