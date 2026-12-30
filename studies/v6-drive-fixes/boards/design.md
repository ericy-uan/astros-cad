# V6 flight PCB, boards and wires

30 December 2026. **Placed in the V6 CAD and checked for clashes there. The PCB is a shape and a space, not a finished circuit board. Nothing has been made or tested.** Script: `AstrosBoards.fs`. Lengths in mm.

**Assumed:** the flight PCB is a carrier. The bought boards are soldered onto it, and it replaces the breadboard and Qwiic hub.

![Boards with the can hidden](boards%20can%20hidden.png)

## Where everything is

| Place | Boards |
|---|---|
| Outside of the ballast plate, on the flight PCB | Feather RP2040, radio, CO2 sensor, servo power parts |
| Between the two spine plates | Data logger with clock, motion sensor, steel strip |
| In front of the battery, on foam tape | GPS, pressure sensor (BME280), gas sensor (SGP30) |
| Behind the switch | Charger and 5 V board |
| Through the lid | 868 MHz antenna. It stands 29.7 above the lid, limit 30 |

There are 12 new 4 mm air holes in the can wall, beside the CO2, gas and pressure sensors.

Other views: [PCB side](boards%20PCB%20side.png), [battery side](boards%20battery%20side.png), [switch side](boards%20switch%20side.png), [whole can](full%20assembly.png).

## Checked in Onshape

- 30 new parts: no clashes with each other or anything else.
- The core with all its boards lifts out of the can without a clash (18 heights). So does the battery, once its plug is pulled aside (8 heights).
- As a control, boards pushed 4 sideways gave 26 clashes, so the check does notice them.
- Every new part is more than 0.5 from the can wall.
- Full check of all 95 parts: nothing outside 66 diameter. The only overlaps are the drawn folded cords, as before.

Not checked: wire stiffness, solder joints, heat, radio, print tolerance.

## Flight PCB for KiCad

1.6 thick. Origin is the top left corner, seen from the outside of the can. X goes right, Y goes down.

| Item | Position |
|---|---|
| Outline | (0, 0), (49.2, 0), (49.2, 52.6), (48.7, 52.6), (48.7, 64.2), (13.2, 64.2), (13.2, 52.6), (0, 52.6) |
| Three 2.7 holes | (15.2, 61.7), (46.0, 61.7), (28.64, 3.04). The last one lines up with a Feather hole |
| Feather | X 26.1 to 49.0, Y 0.5 to 51.3, USB facing down |
| Radio | X 0.3 to 25.7, Y 0.1 to 29.3 |
| CO2 sensor | X 0.3 to 25.8, Y 29.6 to 52.4 |
| Capacitor, 470 µF, lying flat | X 18.2 to 29.7, Y 52.9 to 60.9 |
| Servo plug | X 17.9 to 25.5, Y 61.5 to 64.0 |
| Servo power transistor | X 44.4 to 47.4, Y 54.2 to 57.2 |
| Power wires | Left edge of the tab, X 14 to 17, Y 53 to 59. Eight wires in a small space, so check this first |
| Keep low | X 31 to 44, Y 51 to 64. The USB plug goes here |

The soldered boards sit 1.5 off the PCB.

## Wiring

Power: battery, then master switch, then flight PCB. The PCB feeds the 5 V board and the Feather straight from the battery. 5 V comes back for the servo and gas sensor. Everything else uses the Feather's 3.3 V.

| Signal | Feather pin | Goes to |
|---|---|---|
| SDA, SCL | GPIO2, GPIO3 | All sensors, GPS and clock |
| SCK, MOSI, MISO | 18, 19, 20 | Radio and SD card |
| SD select | D10 | Data logger |
| Radio select, reset, interrupt | D9, D11, D6 | Radio |
| Servo signal | D5 | Servo |
| Servo power | D12 | Transistor, **off when the Feather starts** |

D5, D6, D9, D11 and D12 are my choices. Change them if the code already uses others.

- **Motion sensor:** buy the LSM6DSOX. The clock and an MPU-6050 normally both use address 0x68, so they would clash. Run an I2C scan to check every address.
- **Gas sensor:** it runs on 5 V. Before connecting it, measure its SDA and SCL with nothing else attached. They must not go above 3.3 V.
- **Servo transistor:** switch the 5 V side, not ground.
- **5 V board:** buy it without the screw terminals, or leave them off. They do not fit.

## Build order

1. Weigh the can and cut the steel strip first. **The PCB has to come off to change it.**
2. Screw in the strip, then the motion sensor.
3. Push the data logger onto its two pegs. Melt the peg tips over with a soldering iron.
4. Solder and test the flight PCB on the bench, then fix it with three M2.5 screws.
5. Screw on the 5 V board. Tape on the GPS, pressure and gas sensors.
6. Join the wires and fit the antenna in its collar. Slide the core in.

To program the Feather or charge through the boards, take the core out (four wall screws). The battery can be charged on its own. **Never plug USB into the Feather and the 5 V board at the same time.** Both contain chargers.

## Buy

- M2.5 pan head screws: 4 x 4 long, 4 x 5 long, 1 x 8 long
- LSM6DSOX motion sensor (Adafruit 4438)
- [868 MHz spring antenna](https://www.mouser.com/datasheet/2/418/9/ENG_DS_ant_868_vheth_ds_A-3237882.pdf), about 44 x 7, and thin coax with a uFL plug
- 470 µF capacitor and a small P-channel MOSFET
- 0.5 mm double-sided foam tape
- **Not needed now:** Qwiic hub and most Qwiic cables

## Test before flying

1. **Radio range**, with everything fitted. This antenna normally stands on a metal ground area, and here it does not. Steel, battery and parachute lines are also close.
2. **GPS fix time**, with the can upright outdoors. The GPS is on its edge facing sideways, because it does not fit flat.
3. **Servo start.** [Adafruit](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-5v-boost-board?view=all) warns that the 5 V board can stall if more than 200 mA is drawn at switch-on. Switch on ten times.
4. **Air.** Breathe near the holes and see how fast the CO2 reading changes.
5. **Shake** the finished core. Nothing may rattle or unplug.

## What is a guess

- Heights of parts on the data logger, 5 V board, CO2 sensor and gas sensor. **Measure each board before ordering the PCB.**
- Antenna length: the shop says 44.3, the drawing says 41.7.
- Effect of the air holes on drag: not simulated.

Board sizes come from the Adafruit product pages and board files, and the [M5Stack page](https://docs.m5stack.com/en/unit/tvoc).
