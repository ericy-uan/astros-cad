# Circuit boards

All made with KiCad 10. **None has been made or tested.**

| Where | What it is | State |
|---|---|---|
| [carrier](carrier/README.md) | The board for V6. The bought boards solder onto it | Passes all KiCad checks. In the V6 CAD |
| `CanSat Project` files in this folder | Newest ESP32 board, uploaded 30 December, 22:09 | **Do not order yet.** See the list below |
| [esp32-board-fixed](esp32-board-fixed/README.md) | Repaired copy of the earlier ESP32 board | Connections fixed. Seven things to decide before ordering. Too big for V6 |
| [esp32-board-backup](esp32-board-backup) | The earlier ESP32 board, unchanged | Kept as a backup. Has missing connections |

## Newest ESP32 board: what still needs fixing

KiCad now shows 0 missing connections, down from 126. But the wires below are missing from the circuit diagram too, so KiCad cannot see that anything is wrong. I read these from the board file, without changing it.

| Fault | Fix |
|---|---|
| **No battery power.** C11 and D4 are in line between the battery and both regulators, and a capacitor blocks battery current | Wire the battery straight to the regulators. Put C11 and D4 from that wire to ground |
| **5 V regulator (U102) has no ground.** Pins 4 to 8 join only D3 and C104 | Join that net to GND |
| **ESP32 is never switched on.** R7 joins CHIP_PU only to the reset button | R7 from CHIP_PU to 3.3 V |
| **Sensor data line stops.** `/MPU-6050/SDA` joins the four sensors, but the ESP32 is on `/I2C/SDAIN` | Give both the same name |
| **GPS (U9) is on 5 V**, which would break it | 3.3 V. Pin 9 is an output, so do not feed it |
| **USB chip (U2) has no power.** Pins 4 and 16 join only C9 | 3.3 V to both. C9 from there to ground |
| **Boot pull-up R5 goes nowhere** | Other end of R5 to 3.3 V |
| **Buttons do not reach ground.** They join only the transistors | Other side of each button to GND |
| **R7 touches pin 15 of the servo chip (U5)** and is too close to pin 16 | Move R7 away |
| **Two J3 tracks are 0.03 mm from pin 3** | Move them and finish the loose ends |
| Servo chip data lines have no pull-ups | 4.7k from each to 3.3 V |

The diagram check also gives 40 label name errors. On the main drawing and in the smaller drawings, the names must match exactly. Fix those first, then press F8 in the PCB editor. The [repaired copy](esp32-board-fixed/README.md) has the same fixes already made, so use it as an example.

The other KiCad messages are mostly printed labels overlapping, which is only cosmetic. The USB socket "shorts" are pads that are meant to share one place.

**Please upload the smaller drawings too** (the `.kicad_sch` files from the General folder). Without them nobody else can open the full circuit.
