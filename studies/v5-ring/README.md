# V5 fold-out brake ring

30 December 2026. Simulation only. Nothing was built or tested.

**The ring as drawn does not pass. It does not fit inside the launcher when folded.**

| Check | Limit | Result |
|---|---|---|
| Folded fit, one cord as drawn | 33.0 mm radius | **Fail.** 36.1 to 47.2 mm in all 94 corrected runs |
| Folded fit, two or three cords | 33.0 mm radius | 33.2 to 33.4 mm. Not a pass |
| Opening | 90% of the area, 95% of the lip radius | **Inconclusive.** The answer changes with mesh and time step |
| Opening time | – | None claimed |

No modified version passed either. The closest is the drawn ring with a thin steel strip along each fin line. In normal cases it opens to 87 to 93% of the area, just missing 90% in three of the conditions tried. It still does not fit with one cord.

How the ring opens after long storage is unclear. The two sets of runs give 43% of the lip radius with a softened film root, and 65% of the area with the root as drawn. Both are well short.

## Folders

- [verdict](verdict/README.md): the overall verdict and the modified versions. All planned runs are finished.
- [drawn-ring](drawn-ring/drawn_ring_verdict.md): the full check of the ring as drawn, and what a bench mock-up should measure.
- [materials-fea](materials-fea/README.md): static stress study of the ribs, film and stays. Its suggested set was later tried in the unfolding model and **did not pass**, so do not build from it. Ignore rows where `ok` is False.
- [fold-calculation](fold-calculation): early hand-sized fold sums and an updated cord release script. The script is newer than the copy in Onshape and was never compiled there.

## Invalid results kept for the record

The first solver, `ring.mjs`, gave the film a straight root edge. The drawn panel has a curved one. Results from it are invalid: `drawn-ring/results.csv` and the `INVALID_*` files in `verdict`. They are kept so the mistake can be seen.
