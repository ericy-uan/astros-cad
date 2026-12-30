# Can the brake ring, as drawn, fold and open?

30 December 2026. This covers the ring as drawn only. Other versions are studied in `Astros - V5 verdict`.

## Result

**The drawn ring fails on folded fit. Opening is inconclusive.**

- **Folded fit: FAIL.** The limit is 33.0 mm radius. With the one cord at Z66, all 56 runs of the drawn film cut with creases spring out past it, to between 36.1 and 42.4 mm. A check run with no crease stiffness reached 46.2 mm.
- **Opening: INCONCLUSIVE.** The same middle case gives a lip radius of 88% to 98% of full size, depending only on how the calculation is set up. The pass line is 95%, so the model cannot say which side the real ring falls on.
- **Opening time: none claimed.** The first push depends on strain at the film root that the model does not get right.

This is a computer model. No part has been tested.

## Results against the criteria

The criteria were fixed before the runs and have not been changed.

| Criterion | Result |
|---|---|
| Packs inside R33.0 | **Fail.** One cord: 36.1 to 42.4 mm. |
| At least 95% of middle cases reach 95% mean lip radius, and 90% in every sector, within 0.5 s | **Inconclusive.** See "Why opening is inconclusive". |
| No permanent stall in a middle case with one rib 25% weak | **Inconclusive.** The three cases ended at 95.3, 95.3 and 94.4%, too close to the line to judge. |
| No film or rib stress beyond yield | **Not shown.** The model puts the folded ribs at 949 to 1010 MPa in the packing and middle lists, and their peak after release at up to 1129 MPa in the middle cases. Yield is taken as 965 MPa. A separate beam calculation gives 823 to 829 MPa folded, so the two disagree. |

## Folded fit

![Folded radius by height](packing_profile.png)

| How it is held | Largest folded radius | Runs |
|---|---|---|
| One cord at Z66, as drawn | 36.1 to 42.4 mm | 56 |
| Two cords, Z66 and Z101.5 (not the drawn design) | 33.29 to 33.39 mm | 6 |
| Pressed inside a 33.0 mm gauge | 33.0 mm, because the gauge forces it. Total push on the gauge is 1.9 to 10.1 N. | 6 |

- One cord holds the root, but the top of the folds springs out. The largest radius is near Z101.
- Every mesh, time step, crease stiffness and root setting tried with one cord gave more than 36 mm. That is why this result can be trusted when the opening result cannot.
- A second cord brings it close, but it is still about 0.3 to 0.4 mm over. That is not a pass.
- The layers themselves only just fit. A separate stack calculation gives R32.95 with well pressed creases, 0.05 mm inside the limit, and up to R33.38 with springy ones.
- `patterns.py` folds every pleat the same way. The last pleat then crosses the fin line by 2.09 mm above Z88.8. Alternating the fold direction avoids this.

![Folded ring held by one cord](packed_one_cord.png)

Left: the fold as laid out. Right: the same fold after it settles against one cord.

## Why opening is inconclusive

All rows are the same case: 12.5 m/s, middle crease stiffness, drawn film cut. "Default root" means the film is glued along the root and cannot wrinkle within one element. "Softened root" gives the first film row 5% of its in-plane stiffness, to stand in for wrinkling.

| Change to the calculation | Mean lip radius, default root | Mean lip radius, softened root |
|---|---|---|
| Coarse mesh | 96.2% | 96.0% |
| Base mesh | 94.1% | 96.0% |
| Fine mesh | 93.1% | 95.9% |
| Base mesh, half the time step | not run | **89.8%** |
| Base mesh, contact updated twice as often | 96.3% | 96.1% |
| Film allowed to wrinkle near the root, base mesh | 93.4% | 96.0% |
| Film allowed to wrinkle near the root, fine mesh | 88.3% | not run |
| Wrinkling and contact updated twice as often | 97.9% | not run |

- **Mesh:** the default root falls steadily as the mesh gets finer and has not levelled off. The softened root looks steady, but the time step result shows that it is not settled. The planned finer mesh was not run.
- **Time step:** halving it moved the softened case from 96.0% to 89.8%. The cause was not found. The runs end in a few different folded shapes, so small changes may tip the ring from one to another. That was not tested.
- **Energy:** with friction and the adjustable damping switched off, the total still falls from 156 to 26 N·mm in 36 ms. Damping in the contacts remains and is the likely cause, but this was not confirmed. The model may be losing energy that a real ring would keep.

**Lists already run.** The middle and harsh lists had finished with the softened root before they were dropped from the plan. They come from the unsettled model and do not support a verdict:

- Middle: 11 of 24 cases met the radius limits, with a range of 90.0 to 96.9%.
- Harsh: 87.0 to 95.4% in seven cases. In the two cases with creases set by long storage folded, the ring **stayed shut** at 43 to 44%. That is worth checking on the bench.

The lists were not run with the default root.

## Root cutting error

Bow is an error at the middle of each panel. Shift moves the whole root edge. Base mesh, same case, mean lip radius:

| Error | Bow, default | Bow, can wrinkle | Shift, default | Shift, can wrinkle |
|---|---|---|---|---|
| 0.5 mm too long | 70.1% | 89.7% | 91.7% | 95.1% |
| 0.25 mm too long | 84.8% | 95.8% | 97.1% | 95.5% |
| 0.1 mm too long | 95.2% | 96.0% | 98.2% | 95.8% |
| 0.1 mm too short | 97.7% | 97.7% | 97.6% | 98.2% |
| 0.25 mm too short | 97.8% | 98.4% | 94.6% | 96.1% |
| 0.5 mm too short | 96.1% | 92.3% | 98.1% | 97.8% |

- Film too long at mid-panel, meaning a root cut too straight, is the harmful direction. On the fine mesh, 0.25 mm too long gives 77.2%, or 91.8% if the film can wrinkle.
- Wrinkling removes much of the loss, so part of the sensitivity comes from the model. Part is probably real.
- No tolerance is proven. As a starting point for the mock-up, keep the mid-panel error within 0.1 mm on the long side.
- **Variant, not the drawn design:** gluing the root only at the pleat points and fin lines gave 95.4 to 96.2% for bow errors up to 0.25 mm. A shift of 0.25 mm too long gave 93.9%. The scatter is as large as the benefit, so it is not proven to help.

## The mistake in the earlier runs

The first solver, `ring.mjs`, took the film's unstretched shape from the folded layout, which has a straight root. The drawn cut is an arc. The two differ by about 0.245 mm at the middle of each 8.4 mm panel.

This put a false 2 to 4% strain into the first row of film, which resisted opening. Correcting it moved the middle case from 86.8% to 94.1%, and an uncreased film in still air from 94.5% to 100.1%.

All 51 rows in `results.csv` are kept and marked INVALID. The earlier "0 of 24 middle cases pass" is withdrawn. The folded-fit failure appears in both versions.

## What is known, and how

- **Checked against theory:** bending of single strips, within 0.6 to 10%. Vibration frequency, within 1.2%.
- **Modelled only:** the folded shape, spring-back, opening and stresses.
- **Assumed:** crease stiffness and set angle, friction of 0.1 to 0.5, pressure coefficients, the rib sliding in a pocket, and a 965 MPa steel yield.
- **Not converged:** final lip radius and the first push.
- **Correction to the brief:** in this model, air pressure on the underside pushes the ring inward and up. It closes the ring at every angle. It does not help it open.

The biggest unknown is how the real creased film behaves at the glued root.

## Bench mock-up that would settle it

Build one full-size ring on a 64 mm tube, using the real film, ribs, creases and glue. Measure:

1. **Folded radius** at Z66, Z83 and Z101, with one cord and then two. Try to pass a 66.0 mm bore gauge over it.
2. **Cord tension** needed to hold it.
3. **Final lip radius** at all six fins and all six ribs after release, at least ten times. A pass needs a mean of 76 mm or more and no sector below 72 mm. Do this in still air first, then in a 10 to 15 m/s airflow.
4. **Opening time**, from high-speed video of the same releases.
5. **The same release after storage**, left folded for as long as it would be before a flight.
6. **Root cut tolerance.** Make panels with the mid-panel root cut exact, 0.25 mm and 0.5 mm too long, and 0.25 mm and 0.5 mm too short. Measure each cut before gluing and compare the final lip radius.
7. **Rib shape** before and after folding. A permanent change means the steel has yielded.

## CAD

Do not finish the CAD around one cord at Z66. No set of dimensions has been shown to work. A second cord near Z101.5 is the most useful change tried, but it still needs about 0.4 mm more radius, before any margin, or a sleeve that holds the folds in.

## Files

- `drawn_results.csv`: every corrected run. None is marked "not run". Runs that were stopped or never started are not listed.
- `ring_drawn.mjs`: corrected solver, frozen. `ring_drawn2.mjs`: the same with the root options, used for the runs here.
- `drawn_runs.py`: run lists. `validate_drawn.mjs`, `validation_drawn.json`: strip checks.
- `packing.py`, `packing.csv`: layer stack calculation. `packing_profile.py`, `packing_profile.csv`: the chart above.
- `results.csv`, `ring.mjs`: earlier invalid runs and their solver, kept for the record.
