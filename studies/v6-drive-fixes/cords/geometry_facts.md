# Geometry facts for cords, weak links and length setting

Source: `Astros - SG90 recovery\exports\Astros V5 routing.zip` (STLs read in memory). mm, deg.
"Measured" means taken from the STL triangles (ray hits or point-in-solid, facet error about 0.01).
"Calculated" means from the route maths ported from AstrosServoDrive.fs. That V6 uses this same geometry is ASSUMED.
Local station frame: x radial, z up from outside floor, y tangential; station k = leg 01 turned by 120k. Nothing here is bench tested.
Scripts: geo_*.py in this folder (`python -I geo_x.py <this folder>`).

## Differences from the summary and from the FeatureScript (read first)
- MEASURED: the exported drum ("Common shaft, three outputs") has NO flanges and NO cord groove. Max radius below z7.4 is 7.30 at every vertex, z4.2 to 7.4. AstrosServoDrive.fs draws lips to R8.0; this export does not have them.
- MEASURED: below the drum there is a 1.7 gap to the floor (z2.5 to 4.2). Above it (z7.4 to 9.8) is a neck R4.9 to R8.0 covering only about az 30-150 and 210-330 in the folded pose (15 deg sampling). So slack cord is not retained on the drum from below, nor at all azimuths from above.
- MEASURED: hubs are plain cylinders R4.5 (cord centre 4.7), 6 wide, no groove or flange.
- MEASURED: the cord anchor pockets go right through the drum (z4.2 to 7.4), not blind from below.

## Drum / common shaft
| Item | Value | Basis |
|---|---|---|
| Body | cylinder R7.30, z4.2 to 7.4, centre bore R1.25 | measured |
| Overall bbox | x +-7.6, y +-8.0, z4.2 to 9.8 | measured |
| Cord plane, cord centre radius | z5.8, R7.5 | FS, matches tendon mesh |
| Anchor pockets | dia 1.2, vertical, at R4.0, az 0 / 120 / 240, through z4.2-7.4 | measured |
| Anchor ports | dia 1.2 at z5.8, straight chord from pocket (R4, az a+55) to rim (R7.5, az a), a = 65 / 185 / 305; chord 6.15 | measured + calculated |
| Station pairing (cord leaves drum az -> pocket) | st1: 65 -> az120; st2: 185 -> az240; st3: 305 -> az0 | calculated, st1 confirmed on tendon mesh |
| Port exit kink | port axis is about 58 deg from the feed tangent; cord bends over the port lip | calculated |
| Web around port at rim | breaks the outer surface; groove-like opening at az65, z5.25 to 6.35, down to R6.37 | measured |
| Access to pockets from top | horn insert (z7.4 to 10.0, arms along x to +-7.8) covers the az0 pocket (station 3); az120 and az240 not covered by the horn. Servo sits above (z10.4) | measured |
| Access from below | pocket mouth at z4.2, 1.7 above floor top | measured |

## Cord path (leg folded, station 1; others are rotations)
Points (calculated; all 33 feed and 21 run samples lie inside each tendon mesh):
p drum tangent (3.17, 6.80, 5.8), q fairlead in (17.455, 0.136, 5.8), s fairlead out (18.068, 0, 5.8), e hub bottom (28.0, 0, 5.8).
| Segment | Length |
|---|---|
| inside drum (pocket to rim) | 6.15 |
| feed p to q (straight) | 15.76 |
| fairlead arc (25 deg) | 0.63 |
| run s to e (straight) | 9.93 |
| on hub at 0 deg (135 deg of wrap) | 11.07 |
| hub radial tail (R4.7 to R2.55) | 2.15 |
| total buried to buried | about 45.70 |

Cord travel (calculated): 0 deg 0; 45: 3.69; 90: 7.38; 120: 9.84; 135: 11.07. Drum angle 84.6 deg. p, q, s, e do not move with leg angle. Material moves from hub toward drum.

Room for a link that stays on a straight piece (calculated):
- Run is 9.93 long, shorter than the 11.07 travel. Anything on it at stow reaches the fairlead before full travel unless it starts on the hub wrap.
- Feed is 15.76. An item of length L stays clear of both fairlead and drum wrap only if at stow it lies between 11.07 and 15.76 from p: window 4.69 minus L minus end margins (stretch eats into this too).
- Fairlead throat cannot be assumed to pass a knot or ferrule: see below.

## Free space along the path (measured; distance from cord centreline, cord meshes excluded)
| Where | Nearest body |
|---|---|
| Feed at p / 2 / 4 / 6 / 8 from p | drum 0.60 / 0.46 / 1.17 / 2.23 / 3.29 (stations 2 and 3 also horn >=1.6) |
| Feed 8 to 12 from p | floor 3.30 is nearest; fairlead >=2.26; cradle and horn >=4 |
| Feed 14 / 15.8 | fairlead 0.80 / 0.20 (contact) |
| Run 0 / 2 / 4 from s | fairlead 0.20 / 0.81 / 2.29 |
| Run 6 / 8 / 9.9 | hub 1.65 / 0.60 / 0.20; magnet 0.87 at e; shell 3.30 to 1.09 (stop top) |
| Below feed | floor top z2.5: 3.3 |
| Above feed | 4.6 to cradle/motor underside z10.4 where covered; open where not (1.6 near p, station 1-3, under the neck z7.4) |
| Beside run near hinge | slot walls at y +-3.3 to 3.4 |
| Run over stop | stop top z4.71, 1.09 below cord centre |

The cradle below z10.4 exists only at x -26 to -22 (y +-6.5); it does not intrude into the cord plane.

## Fairleads
Axis (18.068, 1.45) local, z2.5 to 7.35 (measured). Post R1.25 from z about 5.1 to 6.5 (throat height about 1.4, cord centre z5.8). Flanges R2.05: foot z2.5 to 5.1, cap 6.5 to 7.35; flange stands 0.8 proud of the post. Open C-less round post: nothing stops a slack cord leaving it on the side away from tension, only the two flanges hold it vertically.
World centres: 01 (18.07, 1.45), 02 (-10.29, 14.92), 03 (-7.78, -16.37).

## Hub and arm (leg frame, folded)
| Item | Value (measured) |
|---|---|
| Hinge axis | (28, *, 10.5), along y |
| Hub | R4.5, y +-3.0, pin bore dia 2.0 |
| Hinge pin | bbox dia 2.0 x 12 long; at y0 the solid is dia about 1.1 |
| Cord port | dia 1.0, on the 45 deg line (+x, +z) from r2.45 outward, open through the outer face of the arm; 1.45 wall between port end and bore |
| Port exit at 0 deg | about (31.2, 0, 13.7), axis (0.71, 0, 0.71) |
| Plug | dia 2 x 1, axis y, centre (26.0, 0.3, 12.5): 2.83 from hinge at 135 deg |
| Magnet | dia 2 x 1, axis y, centre (28.0, 0.3, 7.67): 2.83 below hinge |
| Arm | x25.5 inner face, 6 wide, z6.0 to 46; with sole to z47.11, max r 32.6 |

Port access sweep (measured: ray from port exit outward along its axis):
| Leg deg | exit x, z | axis (x, z) | blocked by shell | arm+sole max radius |
|---|---|---|---|---|
| 0 | 31.25, 13.75 | .71, .71 | no | 32.6 |
| 45 | 32.60, 10.50 | 1, 0 | no | 53.6 |
| 90 | 31.25, 7.25 | .71, -.71 | no | 64.7 |
| 105 | 30.30, 6.52 | .50, -.87 | no | 63.6 |
| 120 | 29.19, 6.06 | .26, -.97 | yes, 1.4 ahead | 60.2 |
| 135 | 28.00, 5.90 | 0, -1 | yes, 1.2 ahead | 55.0 |

Arm sweep 0 to 135: stays within y +-3.0; x 23.5 to 64.6; lowest z -15.0 at 135. Distance from the arm to the run cord points and to fairlead 01 does not change with angle (round hub): fairlead 3.99 min; run at x18.07/20/22/23/24: 6.49/4.78/3.12/2.36/1.67.

## Shell near the cords
Floor solid z0 to 2.5 under the whole drum and anchors (no access holes). Slot |y| <= 3.3 to 3.4; hinge bosses |y| 3.3 to 6.0, x about 24.5 to 28+. Stop: |y| <= 2.8, x about 27 to 31.5, top z4.71 (z3.95 at x31). Shell bbox R32, z0 to 108; lid z104 to 111.

## Other bodies (bbox, measured)
- Lock plunger 01: x24.5..27.5, y-9.3..-3.0, z11..14. Pin seat 01: y-6.5..-6.0. Pin capture 01: x23.75..28.25, y-10.3..-6.5, z10.25..14.75. (lock job, not ours)
- Torsion spring A: x27..29, y-5..2.5, z9.5..11.5 (V6 torque case uses no hinge springs).
- Motor envelope: x-22..11, y+-6.5, z10.4..38.4. Cradle: x-26..13, y+-8.5, z2.5..20.4.
- Folded tendon 01: x-2.11..32.9, y-0.2..7.0, z5.6..14.02 (tail leaves the hub port; meshes have 6 to 10 open edges, so inside tests on tendons are less reliable).

## Safe interior test points (world X, Y, Z; each confirmed inside its own mesh and in no other non-tendon mesh)
| Body | Point | depth |
|---|---|---|
| Unibody shell | (27.16, 4.09, 1.27); also (-31.1, 0, 49) | 1.27 |
| Common shaft | (1.69, -3.88, 5.54); also (6, 0, 5.8) | 1.34 |
| Horn insert | (2.8, 0.94, 8.69) | 1.29 |
| Arm 01 | (27.85, -0.45, 30.43); also (28, 0, 25) | 2.35 |
| Arm 02 | (-13.69, 24.22, 36.06) | 2.32 |
| Arm 03 | (-13.53, -24.5, 18.94) | 2.47 |
| Fairlead 01 / 02 / 03 | (18.17, 2.12, 3.79) / (-10.46, 14.92, 4.03) / (-7.83, -16.38, 3.99) | ~1.4 |
| Pin 01 / 02 / 03 | (27.91, 4.39, 10.51) / (-16.87, 22.71, 10.37) / (-9.89, -26.43, 10.59) | 0.8 |
| Plug 01 / 02 / 03 | (26.21, 0.3, 12.1) / (-13.38, 22.55, 12.69) / (-12.49, -22.32, 12.75) | 0.5 |
| Magnet 01 / 02 / 03 | (27.77, 0.31, 7.62) / (-14.28, 24.17, 7.92) / (-13.83, -24.6, 7.7) | 0.5 |
| Lock plunger 01 / 02 / 03 | (25.97, -6.42, 12.59) / (-9.48, 24.61, 12.48) / (-18.55, -19.37, 12.5) | 0.7 |
| Pin seat 01 / 02 / 03 | (27.04, -6.25, 14.16) / (-7.52, 25.5, 14.33) / (-18, -18.67, 14.19) | 0.25 |
| Pin capture 01 / 02 / 03 | (27.0, -9.9, 13.95) / (-3.63, 25.9, 13.24) / (-20.89, -16.35, 13.0) | 0.4 |
| Torsion spring A / B / C | (27.79, -3.22, 11.27) / (-12.41, 25.19, 9.7) / (-15.99, -23.77, 9.95) | 0.2 |
| Sole 01 / 02 / 03 | (27.7, 0.62, 43.25) / (-13.99, 25.1, 44.3) / (-13.59, -25.67, 44.06) | ~1.0 |
| Motor envelope | (-12.13, -0.17, 24.09) | 6.3 |
| Cradle | (-24.26, 3.58, 6.7) | 1.74 |
| Access lid | (28.99, 1.38, 109.38) | 1.62 |
| Tendon 01 (thin, dia 0.4) | (23, 0, 5.8) | 0.2 |
