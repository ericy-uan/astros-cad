# V6 base shapes

30 December 2026. Which shape on the bottom of a bare can gives the most drag? Simulation only. No drop or wind tunnel test was made.

**Three rings can be built, and each adds about 4 to 6% drag over the flat base.** They cannot be told apart in the 3D runs. That lowers falling speed by about 2 to 3% without a parachute, and by less than 0.1 m/s with one.

| Ring, 3.6 mm deep | Extra drag, 3D | Steady axisymmetric check |
|---|---:|---|
| Dish, Ø24 centre hole (C2b) | +3.9% | Agrees: +8.7% for the 4 mm dish |
| Six ribs (D1b) | +4.3% | Cannot be run |
| Plain ring (C3b) | +5.6% | Disagrees: -0.3% for the 4 mm cup |

Rings need to differ by about 1.9% of the flat-base drag before the 3D runs can separate them.

The deep 28 mm cup gave +20.8% but does not fit. Rounded edges reduced drag by 5 to 44%.

## How far to trust this

- **3D runs** (`les3d`): the 1.0 and 1.73 length cylinders and the thin disc fell inside their target ranges. The 2.0 length cylinder came out 8% high. Use the differences, not the absolute values.
- **Steady runs** (`axisym`): total drag **failed validation**. Only the differences on the base face are used. Ignore the `urans_3inner` rows, which are superseded.
- Small details such as the 1.8 mm skirt are barely resolved in the 3D runs.
- At a 10 degree tilt, all four shapes tend to right themselves by about the same amount.

## Files

- [literature.md](literature.md), [buildability.md](buildability.md): published drag values and what can be printed.
- `AstrosBaseForm.fs`: parametric base shapes, used in Onshape.
- `AstrosDishRing.fs`: the bonded dish ring, now in the V6 CAD (about 7.2 g in PETG by calculation).
- `les3d/summary.csv`, `les3d/results.csv`, `axisym/results.csv`: results. About 83 MB of raw 3D run files are not included.
