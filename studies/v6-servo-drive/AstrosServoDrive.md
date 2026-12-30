# Astros single servo drive

`AstrosServoDrive.fs` is one Onshape feature. One SG90 turns one common shaft, and the shaft pulls three equal cords that open the three legs. Lengths are in mm. **It has not been compiled or run in Onshape yet.**

## Use

- **Standalone layout**: run it in an empty Part Studio. It draws a simple servo, shaft, three fairleads, three legs with hinge pins, and the cords.
- **Pose existing legs**: put it after the stowed legs. It finds each arm at R28 Z25 and each pad at R29.5 Z44.5, then makes turned copies. The originals are not changed, so hide them to see the pose clearly.
- Set **Deployment angle** (0 to 135). It starts at 90. Turn off **Pose the legs** to draw everything stowed.
- **Set the servo angle by hand** shows how much the cords would be slack or over-pulled.
- **Clearance check** prints each leg against the shell, servo and drum in the FeatureScript notices.

## Present design

| Leg angle | Cord pulled | Servo angle | Wrap left on hub |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 135 |
| 90 | 7.38 | 56.4 | 45 |
| 135 | 11.07 | 84.6 (88.8 with 0.55 slack) | 0 |

Servo angle = cord pulled / drum radius. The hub loses exactly the length the drum gains. The 0.55 slack comes from `drive.py`.

The feature warns when the servo passes its limit (120 to start with), the hub runs out of wrap, the cords go slack or tight, neighbouring cords meet on the drum, or the cord misses the fairlead.

## Check in Python

The cord maths was taken from the script text and run at every whole degree from 0 to 135. The drawn cord length stayed at 45.7022 with a change below 0.000001, against a target of 0.05. That matches the length in `drive.py`.

## Limits

- The cord is treated as perfectly bendy and unstretchable, with no friction or load.
- The hub wrap reaches exactly zero at 135. There is no spare wrap if a leg goes past its stop.
- If cord height and hub height do not match, the cord is drawn with a small corner at the fairlead or hub. The feature warns above 3 degrees.
- Servo case, ears, boss and spline sizes are nominal. Measure the real SG90, especially the spline.
- At 135 the arm rests on its stop, so that contact is skipped and the arm is tested at 134 instead. Hinge axles, springs and tendons are listed as skipped.
- Other contacts are listed as "not judged". Magnets or pins still sitting in the stowed leg can appear there, because only arms and pads are copied.