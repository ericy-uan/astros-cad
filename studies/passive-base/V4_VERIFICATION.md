# V4 motion and interference record — 26 December 2026

**V4 prototype** · Native endpoint checks and a mesh sweep are complete. Flight and powered release tests remain outstanding.

V4 (named "V4 – Close-fit slots and passive airbrakes") was saved in Onshape with the folded assembly after the native interference check reported all 36 selected instances clear. The [Main assembly](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/aa09980533eb7a89a33f4409) is mutable; the [frozen V3](https://cad.onshape.com/documents/e838913d37944bf528a59db3/v/41d88692648f2eeb87944576/e/aa09980533eb7a89a33f4409) is the preceding baseline. [Open folded V4](https://cad.onshape.com/documents/e838913d37944bf528a59db3/v/b11760db39aae2266d6254a9/e/aa09980533eb7a89a33f4409).

## Available evidence

- [check_v4.py](check_v4.py) — mesh collision and volume checks.
- [v4_motion.csv](v4_motion.csv) — 541 sampled angles per station, 0–135° in 0.25° increments, 1,623 station-angle rows. Columns record fixed contacts, adjacent synchronized contacts, and independent-leg contacts with neighbours held at 0° and 135°.
- [v4_run.txt](v4_run.txt) — recorded stdout from the successful original run, with the input checksum.
- All three rows at 135° reported the expected arm-to-shell mechanical-stop contact. Other recorded contact fields are empty. This is not a statement about unsampled angles, continuous motion, actuator force or print tolerances.
- Folded mesh envelope: 65.400005 mm diameter, approximately 0.60 mm diametral nominal allowance to the 66 mm limit. Mesh shell volume 44,905.360 mm³; arm 01 volume 1,805.942 mm³.
- An earlier focused collision inspection also reported hinge-pin/sleeve contact at sampled angles. The final script intentionally excludes shafts, torsion sleeves and the compressible return ring from the fixed collision set; therefore their clearance is NOT independently proven by this run.
- The native CAD task reported a separate asymmetric pose with one folded leg and two deployed: no arm/panel clashes; a rigid foam-ring overlap with raised keeper was observed. After lifting the keeper, withdrawing the pins and driving the three hinges to their 135° stops, I re-applied every deployed pin limit, then seated the keeper. Onshape confirmed all four slider commands. Interference detection reported no interferences with all 36 selected. This resolved two keeper-to-head overlaps in the starting pose. A partially seated folded pose also required reapplying downlock 02. Neither endpoint result demonstrates self-locking.

## Reproduce the V4 checks

Python 3, NumPy, SciPy, trimesh, python-fcl. Use a copy of the study folder, because the script overwrites its CSV.

    python check_v4.py "<path to Astros V4 stowed check.zip>" "<path to Astros V3 stowed check.zip>"

Input: 36 binary STL parts in assembly coordinates, in mm. Original SHA-256:
`d5e3227ead9530f365d58988101c4fc680b8d61a51a7348a02b31719dba8cc29`.

The raw CAD exports remain local, not committed to GitHub. A matching frozen V3 stowed check export also exists locally, SHA-256:
`0ada2b99d1d3c7b8d7a5cedf2cc67ec8aa18517e2a5d3e13a3e4f49d8d7a0d0b`.

The revised [volume comparison](volumes.csv) shows 1,429.50 mm³ of extra shell material and 617.61 mm³ per arm. At 1.24 g/cm³ this adds 4.07 g. The original pre-CAD wall estimate double-counted the opening and included existing fork material. The [updated study](README.md) uses 324.20 g and predicts 12.426 m/s for a 12.5 m/s baseline. Neither the installed mass nor the air loads have been measured.
