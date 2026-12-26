# V4 motion and interference record — 26 December 2026

**Status:** historical record of checks already run, not a new simulation or flight validation.

V4 (named "V4 – Close-fit slots and passive airbrakes") was saved in Onshape with the folded assembly after the native interference check reported all 36 selected instances clear. The [Main assembly](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/aa09980533eb7a89a33f4409) is mutable; the [frozen V3](https://cad.onshape.com/documents/e838913d37944bf528a59db3/v/41d88692648f2eeb87944576/e/aa09980533eb7a89a33f4409) is the preceding baseline. The V4 version name is recorded rather than guessing an immutable URL.

## Available evidence

- [check_v4.py](check_v4.py) — original mesh-based collision check, unmodified.
- [v4_motion.csv](v4_motion.csv) — 541 sampled angles per station, 0–135° in 0.25° increments, 1,623 station-angle rows. Columns record fixed contacts, adjacent synchronized contacts, and independent-leg contacts with neighbours held at 0° and 135°.
- [v4_run.txt](v4_run.txt) — recorded stdout from the successful original run, with the input checksum.
- All three rows at 135° reported the expected arm-to-shell mechanical-stop contact. Other recorded contact fields are empty. This is not a statement about unsampled angles, continuous motion, actuator force or print tolerances.
- Folded mesh envelope: 65.400005 mm diameter, approximately 0.60 mm diametral nominal allowance to the 66 mm limit. Mesh shell volume 44,905.360 mm³; arm 01 volume 1,805.942 mm³.
- An earlier focused collision inspection also reported hinge-pin/sleeve contact at sampled angles. The final script intentionally excludes shafts, torsion sleeves and the compressible return ring from the fixed collision set; therefore their clearance is NOT independently proven by this run.
- The native CAD task reported a separate asymmetric pose with one folded leg and two deployed: no arm/panel clashes; a rigid foam-ring overlap with raised keeper was observed. Native mate limits for all three deployed hinges were reached; the task stopped before a conclusive, recorded full deployed-lock interference verdict. Do not mark V4 fully dynamically or physically validated.

## Reproduce the original V4 check

Python 3, NumPy, SciPy, trimesh, python-fcl. Use a copy of the study folder, because the script overwrites its CSV.

    python check_v4.py "<path to Astros V4 stowed check.zip>"

Input: 36 binary STL parts in assembly coordinates, in mm. Original SHA-256:
`d5e3227ead9530f365d58988101c4fc680b8d61a51a7348a02b31719dba8cc29`.

The raw CAD exports remain local, not committed to GitHub. A matching frozen V3 stowed check export also exists locally, SHA-256:
`0ada2b99d1d3c7b8d7a5cedf2cc67ec8aa18517e2a5d3e13a3e4f49d8d7a0d0b`.

A separate V3-to-V4 material-volume/mass refinement was discussed in the interrupted task; no completed revised comparison/result was found. The aerodynamic estimate remains the pre-CAD proposal using an assumed mass and flow conditions, not a measured V4 flight value.
