# V6 core: parachute plate, spine, lid and switch

31 December 2026. **In the V6 CAD and checked for clashes there. Not printed, not tested.** Script: `AstrosCore.fs`. Sums: `core_sizing.py`. Lengths in mm.

## How it works

The parachute pulls on a red top plate. Four screws pass that pull into the can wall, so the lid carries none of it. The spine hangs under the plate and holds the battery, steel weight, switch and circuit boards. Undo four wall screws and the whole inside lifts out of the top.

| Part | What it does | Main sizes |
|---|---|---|
| Parachute plate | Holds the parachute loop, which goes down one hole, under the plate and up the other | 6 thick, Z97.8 to 103.8. Two 5 mm holes, 10 apart, with rounded edges |
| Wall screws | Join the plate to the can | Four M3 x 8 countersunk, flush with the can, into brass inserts |
| Spine | Battery on one side, flight PCB on the other. Steel strip, data logger and motion sensor between | Two M3 x 12 screws into the plate. Lips at the bottom fit over the servo cradle |
| Lid | Weather cover only | Two M3 x 12 screws into the plate. Slot in the middle for the line |
| Switch opening | Reach the master switch from outside | 13 x 18 hole at the side opposite leg 1, Z72. Switch sits about 2.8 inside the wall |

The battery slides out through the plate after taking off the lid. Nothing else has to be undone.

The circuit boards have their own page: [boards](../boards/design.md).

![Core with the can hidden](core%20inside%20front.png)

## Checked in Onshape

- The finished core lifts out of the can with no clashes (18 heights tested). The battery slides out with none (9 heights).
- As a control, the core pushed 6 mm sideways gave 135 clashes, so the check does notice them.
- Full overlap check with all 95 parts, boards and wires included: no new clashes, folded or with the legs swinging.
- Nothing goes outside 66 mm diameter. Height is still 114.7 (limit 115), not counting the antenna.

Not checked: bending, print tolerance.

## Sums

Worst case: only two of the four wall screws carry the load. PETG strength of 40 MPa and the 3 times stress rise at holes are assumed.

| | 50 N (school rule) | 64 N (whole can at 20 g) |
|---|---:|---:|
| Highest plate stress at a hole edge | 16.5 MPa, 2.4 times spare | 21.1 MPa, 1.9 times spare |
| Each wall screw | 25 N | 32 N |

- Spine at 20 g sideways: up to 45 N pulling on each spine insert. Pull test one insert to 90 N.
- Mass: plate 17.0 g and spine 31.7 g, against 52 g allowed before. With the 30 x 25 x 5 steel strip the can comes to about 327 g. This could be 20 g out, so **weigh the can before cutting the strip**. No more than about 38 g of steel fits.
- The 3 thick plate behind the PCB has pockets 1.5 deep for the solder joints. Their effect on its strength was not worked out. If you change the PCB, check that they still line up.
- The strip has two M3 threaded holes. Its screws go in from outside and sit flush under the flight PCB.

## Buy

- 6 x M3 x 8 and 4 x M3 x 12 countersunk screws
- 8 x M3 brass heat-set inserts. The 4.0 mm hole follows [Accu](https://accu.co.uk/p/488-threaded-insert-hole-size-charts-for-3d-printing-pla-petg-resin). Check the seller's figure for yours. They must be no longer than 6 mm
- 1 small rocker switch, about 15 x 10.5, **rated 3 A**. The battery can give up to 1.7 A if the servo jams. Some black ones of this size are rated only [1 A](https://jlcpcb.com/partdetail/SHOUHAN-KCD112P/C5884412)
- 2.5 mm cord for the parachute loop, rated well above 50 N

**Measure the switch before printing.** Its panel hole (13.7 x 8.7) and height (5) are guesses. Both are settings in the feature.

## Build order

1. Print the plate flat, solid. Print the spine solid.
2. Melt in the inserts: four in the plate edge, two in the plate for the lid, two in the spine.
3. Clip in the switch and fit the strip and boards ([order](../boards/design.md)). Then screw the spine to the plate.
4. Thread the parachute loop and knot it **outside** the can.
5. Slide the core in, with the lips over the servo cradle and the switch facing its opening. Fit the wall screws.
6. Slide the battery in and pack about 10 mm of foam on top. Bring the line through the lid slot. Fit the lid.

## Test before flying

1. **Plate:** fit it in a spare can top. Hang 5.1 kg (50 N) from the loop for 60 seconds. Look for cracks at the battery hatch and wall screws.
2. **Insert:** pull one from a printed test block to 90 N (9.2 kg).
3. **Shake:** hold the finished can and shake it hard in all directions. The switch must not turn off and nothing may rattle.

## What could go wrong

| Problem | Result | What to do |
|---|---|---|
| Inserts melted in crooked or too hot | Parachute screws pull out | Practise on scrap, then test 2 |
| Switch knocked during launch | Power lost | It is recessed. Put tape over the opening after switching on |
| Line rubs on a printed edge | Line frays | Sand the rounded edges. Check the loop after every drop |
| Steel strip or battery beside an antenna | Weak radio or GPS | Not measured. Do a range test with everything fitted |
| Rain through the lid slot | Wet boards | Foam or tape round the line |
