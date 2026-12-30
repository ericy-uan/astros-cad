# Geometry facts: drum support and servo joint

Source: `Astros - SG90 recovery\exports\Astros V5 routing.zip` (part STLs, read without unpacking). The task says these parts carry over to V6 without the ring. That was not checked against a V6 export.
Units mm. World frame: Z0 = outside floor, leg 01 along +X. "Measured" means ray casts or vertex bounds on the STL meshes (curves are faceted, about 0.01).
No `servo-drive\review\findings.md` existed when this was written. Nothing was designed here.

## Warnings first

1. **Nothing in the model retains the drum on the horn.** The dog walls (Z7.4-9.8) have no lip over the horn bar, and there is no spline or screw body. There is 1.7 below the drum (Z2.5 to 4.2). A drum that drops 1.7 keeps only 0.7 of the 2.4 dog engagement (measured, calculated).
2. **The centre screw cannot be reached after assembly.** The drum and horn have a 2.5 through bore on the axis. The floor under it is solid, Z0-2.5, with no hole (measured). A screw head will not pass a 2.5 bore (assumed head about 4 mm).
3. **The horn part is a "fit sample"**, a plain 15.6 x 4.8 x 2.6 bar with a 2.5 round hole and no spline socket (measured). Nothing transmits torque from a servo spline in the model.
4. **The servo is a plain 33 x 13 x 28 box** at Z10.4-38.4, with no ears, gear boss or spline (measured). On a real SG90 the boss and spline project from the case face. If the box is the overall envelope, they hang into the region around Z7-15.
5. **The cradle does not locate a real SG90.** Its pocket is 33 x 13, the same size as the box. A real case is about 22-23 x 11.8-12.2 ([datasheet compilation](https://www.friendlywire.com/projects/ne555-servo-safe/SG90-datasheet.pdf)), so there would be about 5 of free length at each end of the 33 pocket (calculated, placement assumed). The cradle has no floor, no screw holes, no lid-side stop and no tie over the servo.
6. Nothing anywhere above the servo box stops it lifting. The only body on vertical rays from Z38.4 up is the lid at Z108-111 (measured at 4 points).
7. The cradle stands on the floor on **one foot only**, 4 x 13 (52 mm2) at X-26 to -22, Y-6.5 to 6.5 (measured).

## Bodies in and near the region

| Body (zip name) | Extents X; Y; Z | Volume mm3 |
|---|---|---|
| SG90 - Common shaft, three outputs | -7.6..7.6; -8..8; 4.2..9.8 | 715.6 |
| SG90 - Horn insert, fit sample | -7.8..7.8; -2.4..2.4; 7.4..10.0 | 181.9 |
| SG90 - Motor envelope | -22..11; -6.5..6.5; 10.4..38.4 | 12012 |
| SG90 - Floor cradle, PA6-GF | -26..13; -8.5..8.5; 2.5..20.4 | 2670.8 |
| Fairlead 01 (02, 03 at 120, 240) | 16.02..20.12; -0.6..3.5; 2.5..7.35; axis (18.07, 1.45); nearest point to can axis r16.08 | 52.4 |
| Tendon folded 01-03, dia 0.4 | cord plane Z5.6-6.0; reaches in to r3.8 inside the drum | 5.7 |
| Astros unibody | r32, Z0..108 | 44905 |
| Arms, soles, plugs, magnets, pins, lock parts | all at r 23.5 or more | |

## Drum (common shaft)

- Body radius 7.3 (dia 14.6), Z4.2-7.4. Cord centre R7.5. **No flanges and no cord groove** on the exported drum (radius 7.3 at all heights sampled). The FeatureScript drum has lips to R8.0, but this export does not.
- Axial bore radius 1.25 (dia 2.5), Z4.2-7.4. No counterbore.
- Three vertical anchor pockets dia about 1.2 at r4.0, az 0/120/240, open from below, Z4.2 up to about 5.8. Envelope r3.4-4.6.
- Three cord ports in the Z5.2-6.4 band run from those pockets to the rim. Stowed, cords leave the drum at about az 65/185/305.
- Dog walls: two arc walls r4.9-8.0, Z7.4-9.8. They span |y| >= 2.5 (az 18.2 to 161.8 and 198.2 to 341.8). The slot along X is 5.0 wide.
- Horn bar sits in the slot: 4.8 wide (0.1 gap each side), underside at Z7.4 touching the drum top, top at Z10.0.
- **Backlash in the dog joint: 0.752 deg each way, 1.50 deg total** (measured by rotating the horn outline until it crosses the shaft outline at Z8.51). This is 0.197 at R7.5 (calculated), against a 0.08 cord length tolerance. Spline fit and gear backlash are extra and not measured.
- Dog contact is at the outer slot corners, about 7.6 from the axis. Engagement height 2.4. Tangential force per side is about 10.2 N at 154.5 N mm and 14.1 N at 214.5 N mm (calculated, equal sharing assumed).

## Vertical stack on and near the axis

| Z | What |
|---|---|
| 0 to 2.5 | solid floor, 2.5 thick, no holes, bosses or pockets inside r24.7 |
| 2.5 to 4.2 | **empty** (1.7). Nothing within r16.08 |
| 4.2 to 7.4 | drum |
| 7.4 to 10.0 | horn bar; dog walls to 9.8 |
| 10.0 to 10.4 | 0.4 gap above horn, 0.6 above dog walls. Drum top and horn underside both sit at Z7.4, so with the horn fixed on a spline the drum has no up float and 1.7 of down float |
| 10.4 to 38.4 | servo box |
| 38.4 to 108 | empty in the exported parts (no electronics modelled) |

## Free space available to a support

- **Under the drum:** disc r <= 16 (first obstacle is the fairlead feet at r16.08), Z2.5-4.2. Completely free. Task ownership: axis within r2.2, and everything below the drum.
- **Inside the drum bore:** dia 2.5, Z4.2-7.4, continuing through the horn to Z10.0, then 0.4 to the servo box face. A 2.5 pin in this 2.5 bore is line to line. A 2.6 bore means changing the drum and horn.
- **Around the drum outside (rim guide):** cords occupy Z5.6-6.0 and, taking wrapped arc plus free spans over 0-84.6 deg of rotation, cover every azimuth at or outside r7.5. A guide on the r7.3 face fits only **below the cord, Z4.2 to about 5.4** (1.2 band) without crossing a cord.
- **Around the dog walls:** outer face r8.0, Z7.4-9.8, above the cords. The arcs are 143.6 deg each with 36.4 deg gaps, and they rotate with the drum. Below the cradle frame underside (Z10.4), r8 passes under the frame side walls (inner half width 6.5).
- Outer drum region r > 2.5 belongs to the cords job.

## Floor

- 2.5 thick, flat both sides under the axis. Outside face Z0 = lowest point of the can.
- A pin seat or hole deeper than 2.5 would break through. A boss inside has 1.7 of height before it meets the drum (less any end float gap).
- Raised features in the floor zone start at r25 or more (leg stops to Z4.71).

## Cradle detail (measured)

- Frame Z10.4-20.4: outer X -24..13, Y -8.5..8.5. Pocket X -22..11, Y -6.5..6.5. 2 mm walls, open top and bottom.
- Post X -26..-22, Y -6.5..6.5, Z2.5..20.4: the only support and floor contact. The frame's +X end is cantilevered about 35 from it.
- Zero clearance between pocket faces and servo box.
- Reaction to 154.5 N mm stall torque about the axis, if taken at the post (r about 24): about 6.4 N sideways at the post, about 8 mm above the floor or higher (calculated, rough).
- `drive-verification.txt` notes the cradle-to-floor bond as intended. No fastener is modelled.

## Real SG90 reference (sourced, listings disagree)

[Datasheet compilation](https://www.friendlywire.com/projects/ne555-servo-safe/SG90-datasheet.pdf): case 22.2-23 x 11.5-12.2, 32.2-33 over ears, overall height 27-31, about 16 from case back to the ears, weight 9 g. The FeatureScript assumes boss 4.5, spline dia 4.8 x 3.2, ears 4.3 above the gear face, output 5.5 from case centre. **Measure the actual servo, its spline, horn and screw before fixing any dimension.**

## Arm sweep, 0 to 135 deg (arm, sole, plug, magnet of leg 01, 1 deg steps)

Never comes inside local x 23.5; |y| <= 3; lowest Z -14.99 at 135. Max local x 64.6 at 90 deg. No part of the sweep reaches this job's region (r < 16).

## Interior test points (all confirmed inside that body, and inside no other body)

| Body | Points (X, Y, Z) |
|---|---|
| Common shaft | (0,5,4.8), (-5,0,4.8), (0,6.5,8.5), (0,-6.5,8.5), (2,0,6.8) |
| Horn insert | (3,0,8.7), (-6,0,8.7), (0,2,8.7) |
| Floor cradle | (-24,0,5), (-23,0,15), (12,0,15), (0,7.5,15), (0,-7.5,15) |
| Motor envelope | (-5,0,25), (0,0,11), (-15,0,30) |
| Unibody floor | (0,0,1.25), (3,3,1.25), (8,0,1.25), (-24,0,1.25) |
| Unibody wall | (31.1,0,60), (-31.1,0,49) |
| Access lid | (0,0,109) |
| Arm 01 | (28,0,25), (28,0,35) |
| Fairlead 01 / 02 / 03 | (18.07,1.45,4) / (-10.29,14.92,4) / (-7.78,-16.37,4) |
| Tendon 01 / 02 / 03 | (23,0,5.8) / (-11.5,19.919,5.8) / (-11.5,-19.919,5.8) (inside own tendon; 0.4 dia, so little margin) |

Note: `qContainsPoint` at (6,0,5.8), used by the FeatureScript to find the shaft, lies in drum material.
