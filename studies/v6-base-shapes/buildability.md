# Which base shapes can be built

Dimensions in mm, Z0 at the outside floor. Sums and the leg sweep come from `buildability.py`, which reads `shapes.json` and the V5 STL export (`Astros - SG90 recovery/exports/Astros V5 routing.zip`). Nothing here was checked in Onshape or on a print. This note says nothing about drag.

## Result

- Every shape that stays between Z0 and Z−4 fits without moving anything inside. No leg notches are needed.
- C4, C5 and C6 need the floor raised into the mechanism. K2 breaks through the inside corner. Treat all four as flow references only.
- A 4.0 mm part plus a glue line is over the 115 mm limit. Build it **3.6 mm** tall, for 114.7 with 0.1 of glue.
- Best two forms to build: a **bonded dish ring** (from C2) and a **bonded ring with six ribs** (from D1).

| Shape | Fits? | Added mass, PETG / PLA (g) | CoM shift (mm) | Main problem |
|---|---|---:|---:|---|
| B0 flat | yes | 0 | 0 | none |
| K1 3 mm round | yes | −0.48 / −0.47 | +0.1 | floor under the leg stops thins to about 1.2 |
| K2 8 mm round | **no** | −3.29 / −3.21 | +0.6 | cuts through the inside corner by 0.29 and removes the outer part of the leg stops |
| K3 convex cone | with change | +5.45 / 5.32 | −1.1 | uses all 115; can rests on a point |
| C1 cone dish | with change | +10.89 / 10.64 | −2.1 | uses all 115; zero thickness at the centre |
| C2 sphere dish | with change | +8.13 / 7.94 | −1.6 | uses all 115; zero thickness at the centre |
| C3 skirt | with change | +1.79 / 1.74 | −0.4 | uses all 115; only a 1.8 wide glue face |
| C4 8 mm cup | **no** | +1.79 / 1.74 | −0.4 | raised floor hits drum, cords, stops and leg hubs |
| C5 16 mm cup | **no** | bound only | – | floor inside face at Z14.5, above the hinge |
| C6 28 mm dish | **no** | bound only | – | floor inside face at Z26.5 |
| C7 grooves | with change | +3.64 / 3.55 | −0.7 | two loose inner rings; grooves hold mud |
| D1 skirt + 6 ribs | with change | +3.23 / 3.15 | −0.6 | uses all 115 |
| D2 notched skirt | with change | +1.35 / 1.32 | −0.3 | 12 separate tabs 12.3 long; 24.6% of the rim gone |

"With change" means cut to 3.6 tall and made as a separate bonded part. Masses are for the full 4 mm contract shape printed solid. The CoM shift assumes the present CoM is at Z55, which is the earlier studies' assumption and not a measurement. For C4 the mass covers only the skirt, not the redesign.

## Envelope

- All shapes stay at or inside Ø64. The Ø66 limit is set by the folded gear, not by the base (the V5 export measures Ø65.8 with the folded cords in place).
- The STL confirms the lid top at Z111, so a rim at Z−4 is exactly 115.0 with no allowance for print error or glue.
- The underside in the export is a plain Ø64 disc with no holes.

## Legs

I swept arm 01 and its sole through 0–135° in 0.5° steps against a filled disc of radius 32 from Z0 to Z−4. That disc contains every buildable shape. The other two stations repeat at 120°.

- Smallest gap is **2.10**, at the floor edge at 135°. At the rim corner (r32, Z−4) it is **4.92**.
- The arm goes below Z0 only once it is outside r32. So the skirt needs **no notches** and loses 0% of its rim. Three unnecessary 7 mm notches would remove about 10%.
- A leg would have to bend past its stop to 147.5° to touch the rim.
- The slots start at Z2.5 and the stops stand on the floor from Z2.5, so parts below Z0 leave both alone.

## Why the floor cannot go up

C4 puts the inside face of a 2.5 floor at Z6.5. These parts already sit lower: cradle and fairlead feet Z2.5, drum Z4.2, leg stops up to Z4.71, cords Z5.6, leg hubs Z6.0. The hinges, slots, drum, cradle and motor would all have to rise 4 mm. The feet would then sit 4 mm higher relative to the rim, so clearance falls to about 7, and the payload loses 4 mm of height.

## Printing

- Printed as one piece base down, C1–C7 and D1–D2 leave the floor hanging over a 4 mm gap up to 60 wide. That needs supports and leaves a rough underside.
- A separate part avoids this. Print the dish ring with its flat glue face on the bed. Print the ribbed ring on either flat face.
- Bond with epoxy on sanded faces. Hold it central with a printed collar of about Ø64.3 bore.
- The part can be replaced after damage without reprinting the shell.

## Landing loads

- The school's 20 g figure is for **rocket launch**, not landing. Stopping from 10 m/s over 15 mm averages about 340 g. Over 50 mm of travel and soft ground it is about 100 g. A 20 g landing is an optimistic case.
- At 20 g and 0.30 kg the load is 59 N. With one leg folded, statically about 45% (26 N) reaches the rim.
- For the 1.8 × 4 skirt with 59 N on a 10 mm patch: crushing 3.3 MPa, which is fine. Pushed sideways, bending at the root is about **24 MPa**. Printed layers often part somewhere around 20–30 MPa (general figure, not tested), so a plain skirt is marginal. At 26 N it is 11 MPa.
- At 100 g or more, expect a plain skirt to crack or peel. Ribs help by bracing the ring and giving 1.8 times the glue area. The dish ring has no thin wall.
- The foot is 23 mm outboard of the hinge, so an upward landing load tries to fold the leg away from its stop. Treat a rim strike as likely.

## Ground clearance and dirt

- Sole plane is Z−14.99 with soles uncompressed. Clearance is 10.99 for a 4 mm rim and 11.29 for the 3.6 mm part with glue.
- With one leg folded the rim touches at about 11° of tilt (14.6° for the flat base).
- On its legs on firm ground the cup stays clear. Grass taller than about 11 mm, soft mud or a folded leg will reach it.
- If packed full, the 4 mm cup holds 11.5 ml, C2 6.5 ml and C1 4.3 ml. It opens downwards, so water runs out but mud and grass can stick. This happens after landing, so it affects cleaning and reuse, not descent. The smooth dish cleans most easily. C7 and D1 have corners that trap mud.

## Mass

`mass.py` gives 283.2 g, so about 16.8 g must be added anyway to reach 300 g. Base mass up to that amount replaces ballast and costs no extra descent speed. It also lowers the CoM. None of these shapes reaches 300 g alone.

## Two forms to model

Both are new parts bonded under the existing floor. Do not change the shell. Allow 0.1 for glue.

### 1. Dish ring (C2, 3.6 tall)

Sketch on a plane through the axis, coordinates [r, z], then revolve 360° about Z:

1. Line [12, 0] to [32, 0]. This is the glue face.
2. Line [32, 0] to [32, −3.6].
3. Arc, radius **144.022**, centre [0, −144.022], from [32, −3.6] to [12, −0.501].
4. Line [12, −0.501] to [12, 0].

The Ø24 centre hole avoids a feather edge and leaves the flat floor showing, with a 0.5 step. PETG 7.18 g, PLA 7.01 g, CoM −1.4, glue area 2765 mm².

### 2. Ring with six ribs (D1, 3.6 tall)

Sketch on Z0 and extrude 3.6 downwards as one part:

1. Circles Ø64 and Ø60.4. Keep the ring between them.
2. Three bars 1.6 wide, centred on the axis, running right across to the ring at 0°, 60° and 120°. They make six ribs, three of them in line with the legs at 0/120/240, where a folded leg puts the load.
3. Merge everything into one body.

PETG 2.90 g, PLA 2.83 g, CoM −0.6, glue area 635 mm². If the flow results favour plain C3, leave out the bars: PETG 1.61 g, glue area 352 mm², and accept a weaker rim.

The flow cases use 4.0 depth, a complete dish and no stated rib angle. The chosen form should be rerun at 3.6, with the 0.5 step for the dish.

## Not verified

- Whether the current Onshape Main still matches the V5 export.
- True printed height, lid seating and anything standing above the lid.
- Real CoM, vehicle mass and print density.
- Glue strength, layer strength and any real landing load. The strength sums are hand estimates.
- Leg flex or hinge play during the swing. The sweep uses rigid nominal parts.
- `Astros - SG90 recovery` has no README. I used its scripts, logs and STL export.
