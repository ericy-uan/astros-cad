# ESP32 board, repaired copy

30 December 2026. **It passes KiCad's checks. It is not ready to order, see "Still to decide". Not made or tested.** The original is untouched in [esp32-board-backup](../esp32-board-backup). Open `CanSat Project.kicad_pro`.

![Repaired board](front.png)

[Circuit diagram, 12 pages](circuit-diagram.pdf)

## Why connections showed in the diagram but not on the board

The names did not match. On the main drawing a pin was called `VIN`, but inside the smaller drawing the wire was called `V+`. KiCad only joins them if the names are the same.

**To fix this yourself:** open each smaller drawing, make its label names match the pins on the main drawing, then press F8 in the PCB editor (Update PCB from Schematic). Inspect > Electrical Rules Checker finds these faults.

## Before and after

| KiCad check | Original | Repaired |
|---|---|---|
| Circuit diagram errors | 89 | 0 |
| Missing connections on the board | 126 | 0 |
| Differences between diagram and board | 84 | 0 |
| Board rule problems | 130 | 0 errors, 16 overlapping printed labels |

7 diagram warnings are left. 6 are wires with two names on purpose. 1 is KiCad being careful about a sensor pin tied to ground.

## What was changed

| Fault | Fix |
|---|---|
| Battery not joined to the 3.3 V and 5 V regulators | Joined |
| No battery current could pass, because C2 and D1 were in the way | V+ goes straight through. C2 and D1 go to ground |
| Sensor data line (SDA) not joined to the ESP32 | Joined |
| Boot circuit had no 3.3 V | Joined |
| 5 V regulator's on/off pin floating | To ground, which is on |
| GPS on 5 V, which would break it | 3.3 V |
| USB chip had no power | 3.3 V |
| USB-C power pads touched but were not joined | One connection. USB does not power the board |
| BOOT and RST buttons did nothing useful | They now pull to ground. R7 is the reset pull-up |
| No pull-up resistors to the servo chip | Added R20, R21 |
| Missing parts | Added C13 (reset) and C14 (servo chip) |
| No values on R2, R3, C7 | 5.1k, 5.1k, 10uF |
| No board edge, sensor capacitors 100 mm from their chip | 96 x 80 mm edge, parts moved closer |

All tracks were routed again. Layer 2 is ground and layer 3 is 3.3 V. The 11 smaller drawings were never uploaded, so I redrew them from the board. If you still have yours, keep them and copy the fixes across.

## Still to decide

1. **ESP32-S3 type.** This drawing has no flash memory. Choose a chip with flash inside, such as ESP32-S3FN8, or it cannot store a program.
2. **L1 and L2.** They were 4.7 uH and a tiny 68 nH radio part. The regulators need about 33 to 68 uH. I wrote 33 uH. Pick a real one that carries enough current and check its size.
3. **C0, C3, C4.** 180 to 470 uF at 35 V probably does not come in this 6.3 mm size. Check the shop.
4. **CPOUTCAP1 and 2.** The motion sensor needs one 2.2 nF capacitor here, not two. Leave one off.
5. **Battery.** This board needs 2 or 3 cells. The battery we bought has one.
6. **No radio or SD card**, and no screw holes.
7. **Size.** It does not fit inside V6. The [carrier board](../carrier) does.
