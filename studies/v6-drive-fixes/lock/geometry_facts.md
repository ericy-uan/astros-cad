# Lock geometry facts

Source: `Astros - SG90 recovery\exports\Astros V5 routing.zip` (STL, read in memory, ray and point-in-solid tests). "M" = measured from that geometry (about +/-0.05 mm from faceting), "C" = calculated, "S" = read from source text, "A" = assumed.

Frame: leg 01 station. X out along leg 01, Y tangential, Z up, Z0 outside floor. Stations 02/03 are this frame turned 120/240 deg. Hinge axis (28, y, 10.5). Opening angle a: a body point at polar angle p (from +X towards +Z, about the hinge) goes to world angle p - a.

## Warnings about the export
- It is the V5 routing export (27 Dec), not a confirmed V6 export. A = the arm, cheeks and lock cartridge are unchanged in V6.
- The cross keeper, keeper spring, bushing and keeper barrel are NOT in the STL. Their sizes below are read from `AstrosV5Route.fs` (S).
- Three "Torsion spring" bodies are in the STL. The torque study says V6 has no hinge springs.
- "Surface 1" is an open surface and was ignored.

## Current lock, station 01 (M)
| Item | Geometry |
|---|---|
| Lock plunger | along Y at (x26, z12.5). Shank dia 1.5, y -9.3 to -3.0, flat tip. Head dia about 3.0, y -9.3 to -8.5. Drawn withdrawn, tip flush with arm face |
| Stroke | head stops on Pin seat face y -6.5, so 2.0 mm; engaged tip y -1.0, head y -7.3 to -6.5 |
| Pin seat | y -6.5 to -6.0, OD 4.5, bore about 1.9, x 23.75-28.25, z 10.25-14.75 |
| Pin capture (cup) | y -10.3 to -6.5, OD 4.5. Pocket dia 3.44, y -9.5 to -6.5. Radial wall 0.53. End wall y -10.3 to -9.5 with dia 1.76 hole |
| Cheek hole | dia 1.6 through both cheeks at (26, 12.5). Support length 2.7 (y -6.0 to -3.3) |
| Arm to cheek gap | 0.3 (arm face y -3.0, cheek face y -3.3) |
| Magnet B | dia 2 x 1, x27-29, y -0.2 to 0.8, z 6.67-8.67 (folded), 2.83 below hinge |
| Plug A | dia 2 x 1, x25-27, y -0.2 to 0.8, z 11.5-13.5 (folded) |
| Arm, magnet site (28, 7.67) | dia 1.6 hole y -3.0 to -0.2 (2.8 deep), then dia 2.2 pocket y -0.2 to +3.0, open at the +Y face |
| Arm, plug site (26, 12.5) | NO dia 1.6 hole: solid y -3.0 to -0.2; dia 2.2 pocket y -0.2 to +3.0, open at +Y face |

- Magnet to pin tip: 2.8 mm withdrawn, 0.8 engaged (M). This confirms the 2.8 mm gap. Force is not a geometry measurement; `torque\results.txt` calculates 0.0002-0.0019 N.
- Neither magnet nor plug has a rear closure: 2.2 mm of empty pocket behind each (M).
- Arm rotation 135 deg takes the magnet site exactly to (26, 12.5) (C, confirmed M by rotating the mesh).
- Pin 1.5 in hole 1.6 at radius 2.83: radial clearance 0.05, so the pin only enters within 135 +/-1.0 deg (C). This does not cover +/-0.1 mm position error.
- Pin tip path on the arm face y -3.0 (radius 2.83, body angle 135 to 270): solid from leg angle 0 to 104 deg. From 105 deg the tip disc starts to overlap the socket edge (M, 13 sample points). No other hole or pocket under it. Tip and socket are flat, with no chamfer.

## Keeper, from AstrosV5Route.fs (S, not in STL)
Axis along X at y -8.1, z 12.5. Barrel x18-24.25 dia 3.1; chamber x17-22.6 dia 2.26; tipway x22.4-25.55 dia 1.6; bushing x18-18.6; nose x21.9-24.5 dia 1.4 (touches the head at x24.5); shoulder x21.15-21.95 dia 2.0; stem x16.05-21.25 dia 0.64; bead x16.05-16.65 dia 1.5; spring x18.65-21.1, mean radius 0.82, wire dia 0.1.
`cartridge.log` (their run, not repeated here): nearest external part is the floor cradle, 0.97 mm from Cross keeper 03.

## Walls and structure (M)
- Cheeks: |y| 3.3 to 6.0 (2.7 thick), x 24.5 to 31.65 (outer face follows the shell), floor to z 18.5. Above z 18.5 only the shell wall (x from about 29.8).
- Hinge bore dia 2.0 in cheeks and arm. Hinge pin dia 2, y -6 to +6.
- Cheek ligaments at the lock hole: 0.7 to the inboard face x24.5; 1.03 to the hinge bore (C from M).
- Arm: 6.0 wide (y +/-3). Hub radius 4.5. Beam x 25.5-30.5 (5 thick). Pad x to 32.5, top z 46; sole z 41.5-47.11, x 26-31.6.
- Arm hub webs at the sockets (radius 2.83, pocket r1.1): 0.73 to hinge bore, 0.57 to hub outside (C from M).
- Cord anchor port in the hub at body angle 45 deg, radius about 2.45 to 5 (y 0).
- Slot half width 3.4, so 0.4 per side to the arm. Slot top z 47.6.
- Floor stop: x 28.0 to 31.5, |y| <= 2.8, top z 4.71, 45 deg bevel from x about 30.2 (z 3.96 at x31). Gap stop to cheek 0.5 each side.

## Stop contact at 135 deg (M, mesh rotated)
- Lowest vertical gap arm to stop: 0.28 at 133, 0.14 at 134, 0.03 at 134.8, 0.00 at 135; overlap 0.03 at 135.2, 0.18 at 136.
- The arm sits flat on the 45 deg bevel (face line x + z = 35), x about 30.1 to 31.5, |y| <= 2.8. Elsewhere it clears the stop.
- Contact centre about (30.8, 4.2): about 6.5 mm along the face from the foot of the hinge perpendicular, which is 2.5 (C). The stop blocks over-opening only; the stop itself gives nothing against folding back.

## Arm sweep 0 to 135 deg, with sole (M)
Width stays |y| <= 3.0 at all angles, so it never reaches the cup side (y <= -3.3).

| radius from hinge | world polar angle swept (deg, from +X towards +Z) |
|---|---|
| up to 4.5 (hub) | all |
| 5 to 6 | -77 to 122 |
| 6 to 8 | -69 to 115 |
| 10 to 15 | -59 to 105 |
| 20 to 36 | -52 to 97 |

Maximum radius 36.61. Bounding boxes x/z: 0 deg 23.5-32.5 / 6.0-47.1; 45 deg 23.5-53.5 / 6.0-37.4; 90 deg 23.5-64.6 / 6.0-15.0; 135 deg 23.5-54.9 / -15.0-15.0.

At 135, y=0, solid Z runs: x26 6.47-11.4, 13.6-14.53; x28 8.05-9.5, 11.5-15.0; x30 4.96-9.78, 11.22-14.53; x32 2.96-12.56; x35 -0.04-7.03; x40 -5.04-2.03. Nothing of the arm is above z 15.

## Free space (M unless noted)
**Cup side, y -6.5 to -12, x 22 to wall, z 8 to 18:** the only bodies are the cartridge (seat, cup, pin) and the keeper (S). Shell wall inner face x = sqrt(30.2^2 - y^2): 29.6 at y-6, 29.1 at y-8, 28.5 at y-10, 27.7 at y-12 (C).

Smallest distance from the pin axis (26, y, 12.5) to any other body:

| y | -3.15 to -6 | -8.1 | -9.5 | -10.3 | -11 | -12 | -13 | -14 | -15 |
|---|---|---|---|---|---|---|---|---|---|
| mm | 0.8 (cheek hole) | 3.07 | 2.6 | 2.32 | 2.05 | 1.63 | 1.22 | 0.66 | 0.13 |

- Wall reaches the pin axis at y about -15.35.
- The cup (r 2.25) has only 0.07 to the wall at y -10.3; at that diameter it can only extend to y about -10.7 (C). A longer cup must be smaller, flatted, or merged with the wall.
- Inside the present cup only 0.2 lies behind the withdrawn head (2.2 behind the engaged head). A spring behind the head needs solid length <= 0.2 or a deeper cup.
- Torsion spring body (y -5 to 2.5, radius about 1 round the hinge) is 1.08 from the pin shank (C); it ends at y -5, so it does not reach the head (y -6.5 and beyond).
- Servo and cradle are over 7 mm from the pin axis at every station.
- +Y side (y > 6): no cartridge; the +Y cheek has an unused dia 1.6 hole at (26, 12.5).

**Around the arm at 135:**
- Between stop and each cheek: 0.5 wide gap, floor z 2.5.
- Under the hub, x < 28: floor z 2.5 to hub underside z 6.0. The cord (z about 5.6, y 0) runs through here and belongs to the cords job.
- Inside the slot above the arm (z > 15, |y| < 3.4, x < 30) the arm is gone. Z36 and above belongs to stow.

## Interior test points (station 01; each confirmed inside only the named body; rotate by 120/240 for 02/03, also confirmed)
| Body | X | Y | Z |
|---|---|---|---|
| Astros unibody (shell) | -31.1 | 0 | 49 |
| Unibody, +Y cheek | 30.5 | 4.65 | 8 |
| Unibody, -Y cheek | 30.5 | -4.65 | 8 |
| Unibody, stop | 29 | 0 | 3.6 |
| Arm 01 beam | 28 | 0 | 25 |
| Arm 01 hub | 29.5 | 1.5 | 10.5 |
| TPU sole 01 | 29 | 1.5 | 44.3 |
| Pin 01 (hinge) | 28 | 0 | 10.5 |
| Lock plunger 01 shank | 26 | -5 | 12.5 |
| Lock plunger 01 head | 27.2 | -8.9 | 12.5 |
| Pin seat 01 | 27.4 | -6.25 | 12.5 |
| Pin capture 01 wall | 28 | -8 | 12.5 |
| Pin capture 01 end | 27.4 | -9.9 | 12.5 |
| Plug 01 | 26 | 0.3 | 12.5 |
| Magnet 01 | 28 | 0.3 | 7.67 |
| Torsion spring (A/B/C) | 28.9 | -4 | 10.5 |
| Fairlead 01 | 18.07 | 1.45 | 4 |
| Common shaft (station 01 only) | 6 | 0 | 5.8 |

The hinge pin passes inside the torsion spring, so (28, -4, 10.5) and (28, -4, 11) hit Pin 01, not the spring.
