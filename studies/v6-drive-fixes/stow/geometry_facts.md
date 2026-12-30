# Geometry facts for the stow catch

mm. Leg 01 frame: x radial, y tangential, z up from outside floor. Legs 02 and 03 are the same turned 120 and 240 degrees.

Source unless stated: **measured from geometry**, the STLs in `Astros - SG90 recovery\exports\Astros V5 routing.zip` (exported 27/12, read in memory, rigid nominal parts, meshed circles so about 0.01 accuracy). Nothing was checked in Onshape or on a print. No design choices are made here.

## Warnings for the designer

1. **The export is not the whole V6.** The lock pin cross keeper, its spring, bushing and barrel, and the local servo lead with its saddle, are in `AstrosV5Route.fs` but have no STL. Batteries, electronics, parachute and anything else above Z38 are not modelled either. Empty space here is not proven free.
2. **The side faces of the arm barely overlap the slot edges.** Slot edge faces (y = ±3.4) run from x 30.01 to 31.82. The arm side face ends at x 30.5, so overlap is about **0.5** below z41.5. The TPU sole reaches x 31.6 around z42 to 43.
3. **The arm top is TPU.** The sole covers the tip above the 45 degree face from (30.5, z41.5) to (26, z46).
4. **Outward room is small.** Shell R32, envelope R33, so 1.0 mm outside the shell (less print error). Folded leg at z36 and above reaches R31.74. The whole folded arm reaches R32.64 at the hub.
5. **The torsion spring in the model sits inside the arm bore.** Pin 01 is Ø2.0 only beyond about |y| 3.2 (and y -5.8). From about y -5 to +2 it is Ø1.1, and the spring body is a sleeve ID 1.2 / OD 2.0, y -5 to 2.5, filling the Ø2.0 arm bore. If the spring is deleted and the pin is left as modelled, the arm has 0.45 radial play. A plain Ø2 pin in the Ø2.0 bore has zero nominal clearance.

## Shell at the leg station

| Item | Value |
|---|---|
| Wall | R30.2 to R32.0, **1.8 thick**, to z108 |
| Floor | z0 to 2.5 |
| Slot width | **6.8** (y -3.4 to +3.4), flat side faces |
| Slot top | **z47.6** (47.599) |
| Above the slot at y=0 | wall x 30.2 to 32.0, z47.6 to 108 |
| Inside features, z36 to 104, within ±60 degrees of the leg | none. Rays at sampled z and angles meet only the plain wall |
| Hinge cheeks (lock or support zone) | y ±3.3 to ±6, x about 28 to 31, top z18.5 |
| Lid | z104 to 111 |

## Arm 01 and sole 01, folded

| Item | Value |
|---|---|
| Arm width | 6.0 (y ±3.0), flat sides with no feature from about z15 to z41 |
| Inner face | x25.5, flat from about z14 to z46 |
| Outer face | x30.5, flat from about z15 to z41.5 |
| Radial thickness | 5.0 |
| Hub | x23.5 to 32.5, centred on hinge (28, 10.5), R4.5 |
| Top face of arm | 45 degree plane x + z = 72 |
| Sole key socket in arm | about y ±2, z42.3 to 44.2 at x27; 1 mm side walls remain (y 2 to 3) |
| Sole extents | x26.0 to 31.61, y ±3, z41.5 to 47.11 |
| Gaps in slot | **0.4 each side**, **0.49** sole top to slot top |
| Volumes | arm 1192.4 mm3, sole 83.3 mm3 |
| Centroids | arm (27.97, 0, 23.99), sole (28.65, 0, 44.15) |

## Holes, pockets, plug, magnet, pins (lock zone, for reference)

| Feature | Position | Size |
|---|---|---|
| Hinge bore | axis along y through (28, z10.5) | Ø2.0, through 6.0 |
| Folded socket (plugged) | (26, z12.5) | Ø2.2 pocket from the +y face, y -0.2 to +3. **Solid** from y -3 to -0.2 |
| Plug 01 A | centre (26, 0.3, 12.5) | Ø2 x 1, axis y, y -0.2 to 0.8 |
| Open socket | (28, z7.67) | Ø1.6 from the -y face (y -3 to -0.2), Ø2.2 pocket y -0.2 to +3 |
| Magnet 01 B | centre (28, 0.3, 7.67) | Ø2 x 1, axis y |
| Open socket at 135 degrees (calculated) | moves to (26, z12.5) | |
| Cord port in hub | near (30, z12.5), runs out at 45 degrees up | about Ø1.0 |
| Lock plunger 01 (stowed model) | y -9.3 to -3.0, centre x26 z12.5 | x24.5 to 27.5, z11 to 14 |
| Pin seat / capture | y -6.5 to -6.0 / y -10.3 to -6.5 | x23.75 to 28.25, z10.25 to 14.75 |
| Keeper barrel (from .fs, not in STL) | x18 to 24.25 at y -8.1, z12.5 | R1.55 |

## Free space in the stow region (z36 and above)

Checked for body vertices inside each box and the box centre inside any body, on all three legs. Result: empty in the STLs, apart from the shell entering the "above" box only at its boundary region.

| Zone | Box | Limit |
|---|---|---|
| Inboard of arm | x18 to 25.45, y ±10, z36 to 60 | empty in STL. See lead saddle below |
| Beside slot, +y | x18 to 28.3, y 3.45 to 10, z36 to 60 | empty |
| Beside slot, -y | x18 to 28.3, y -10 to -3.45, z36 to 60 | empty |
| Above the sole | x25.45 to 30.15, y ±3.35, z47.15 to 60 | no body vertex inside except shell surface at the box edge; bore wall is x30.2 |
| Outboard of arm in slot | x30.55 to 31.9, y ±3.35, z36 to 41.4 | empty (open slot) |

Bore wall limit for |y| > 3.4 (calculated): x max = sqrt(30.2² - y²): y 3.4 gives 30.0, y 5 gives 29.78, y 8 gives 29.12, y 10 gives 28.49.

**Lead saddle (calculated from `wireRunV5`, positive-end default, not in STL), leg 01 only:**
- saddle plate x -0.7 to 19.8, y ±3.6, z41.2 to 43.2
- three wires Ø1.1 at x17.5, y -1.2/0/1.2, z38.4 to 47.5
- so in the leg 01 plane the clear span inboard of the arm at z41 to 43 is x19.8 to 25.5 (5.7). Legs 02 and 03 have no such part.
- if the opposite end is chosen, it goes towards azimuth 180 and misses all three legs.

Nearest central bodies above z36: servo envelope to z38.4, reaching x11.0 in leg 01 frame and x14.31 in legs 02 and 03 frames. Cradle top z20.4. Fairlead top z7.35.

## Sweep, 0 to 135 degrees

Rigid rotation about (28, z10.5): x' = 28 + dx cos(a) + dz sin(a), z' = 10.5 - dx sin(a) + dz cos(a). Calculated from measured points.

### Point paths (x, z)

| Point (folded) | 1° | 2° | 3° | 5° | 10° | 20° | 45° | 90° | 135° |
|---|---|---|---|---|---|---|---|---|---|
| inner face (25.5, 36) | 25.95, 36.04 | 26.39, 36.07 | 26.84, 36.10 | 27.73, 36.12 | 29.97, 36.05 | 34.37, 35.32 | 44.26, 30.30 | 53.50, 13.00 | 47.80, -5.76 |
| inner face (25.5, 42) | 26.05, 42.04 | 26.60, 42.07 | 27.15, 42.09 | 28.25, 42.10 | 31.01, 41.96 | 36.42, 40.96 | 48.51, 34.54 | 59.50, 13.00 | 52.04, -10.01 |
| inner tip (25.5, 46) | 26.12, 46.04 | 26.74, 46.07 | 27.36, 46.08 | 28.60, 46.08 | 31.70, 45.89 | 37.79, 44.71 | 51.33, 37.37 | 63.50, 13.00 | 54.87, -12.83 |
| outer arm (30.5, 40) | 31.01, 39.95 | 31.53, 39.89 | 32.04, 39.83 | 33.06, 39.67 | 35.58, 39.12 | 40.44, 37.37 | 50.63, 29.59 | 57.50, 8.00 | 47.09, -12.13 |
| sole top (27.27, 47) | 27.91, 47.01 | 28.54, 47.00 | 29.18, 46.99 | 30.45, 46.92 | 33.62, 46.57 | 39.80, 45.05 | 53.29, 36.83 | 64.50, 11.23 | 54.33, -14.79 |
| sole outer (31.6, 43) | 32.17, 42.93 | 32.73, 42.85 | 33.30, 42.77 | 34.42, 42.56 | 37.19, 41.88 | 42.50, 39.81 | 53.53, 30.94 | 60.50, 6.90 | 48.44, -15.03 |

At z42 the arm starts moving outward at about 0.55 mm per degree (lever 31.5 above the hinge), almost purely radial.

### Envelope of the part of arm + sole at z36 and above

| angle | x min to max | z max | max radius |
|---|---|---|---|
| 0 | 25.50 to 31.61 | 47.11 | 31.74 |
| 1 | 25.95 to 32.17 | 47.11 | 32.30 |
| 2 | 26.39 to 32.73 | 47.11 | 32.86 |
| 3 | 26.84 to 33.29 | 47.10 | 33.42 |
| 5 | 27.74 to 34.41 | 47.03 | 34.53 |
| 10 | 29.98 to 37.16 | 46.68 | 37.27 |
| 20 | 34.65 to 42.45 | 45.17 | 42.54 |
| 45 | 50.10 to 53.49 | 37.37 | 53.55 |

- The highest point over the whole swing is z47.11, so it never hits the slot top.
- The part at z36 and above passes R33 at about **2.3 degrees**.
- Nothing is at z36 or higher from 48.5 degrees.
- The swept leg never comes inboard of its folded position at z36 and above. Anything fixed at x < 25.5 there is never struck.

## Safe interior test points

Confirmed by ray-parity to lie inside the named body and no other. Depth is the distance to that body's surface.

Leg frame points, valid for all three legs after turning by 0/120/240:

| Body | local (x, y, z) | depth |
|---|---|---|
| Arm 0n | (28, 0, 25) | 2.50 |
| Arm 0n, alternative | (27, 0, 35) | 1.50 |
| TPU Sole 0n | (29.5, 0, 44.5) | 0.39 |
| Plug 0n A | (26, 0.3, 12.5) | 0.50 |
| Magnet 0n B | (28, 0.3, 7.67) | 0.50 |
| Pin 0n | (28, 4.5, 10.5) | 1.00 |
| Torsion spring A/B/C | (27.2, -4, 10.5) | 0.20 |
| Lock plunger 0n | (26, -5, 12.5) | 0.75 |
| Pin seat 0n | (26, -6.25, 14.3) | 0.25 |
| Pin capture 0n | (26, -8, 14.5) | inside, depth not recorded |
| Fairlead 0n | (18.07, 1.45, 4) | 1.50 |
| Tendon folded 0n | (23, 0, 5.8) | 0.20 |
| Shell, beside the slot | (31.1, 5, 42) | inside, depth not recorded |
| Shell, above the slot | (31.1, 0, 60) | 0.90 |

Global, single bodies:

| Body | (X, Y, Z) | depth |
|---|---|---|
| Shell | (-31.1, 0, 49) | 0.90 |
| Lid | (0, 0, 109.5) | 1.50 |
| Servo envelope | (-5, 0, 25) | 6.50 |
| Common shaft | (6, 0, 5.8) | 1.30 |
| Floor cradle | (-23.99, -2.01, 13.58) | 1.99 |
| Horn insert | (5.07, 0.56, 8.73) | 1.27 |

Leg global points: leg 02 = (-x/2 - 0.866 y, 0.866 x - y/2, z), leg 03 = (-x/2 + 0.866 y, -0.866 x - y/2, z).
