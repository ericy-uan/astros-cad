# V6 flight PCB, boards and wires

31 December 2026. **The real carrier PCB is now in the V6 CAD and clears every other part there. It passes KiCad's checks. Nothing has been made or tested.** Script: `AstrosBoards.fs`. Lengths in mm.

The bought boards are soldered onto the flight PCB. It replaces the breadboard and Qwiic hub. Circuit, pins and KiCad files: [carrier board](../../../pcb/carrier/README.md).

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
- As a control, boards pushed 4 sideways gave 31 clashes, so the check does notice them.
- Every new part is more than 0.5 from the can wall.
- Full check of all 95 parts: nothing outside 66 diameter. The only overlaps are the drawn folded cords, as before.

Not checked: slack in the servo lead, wire stiffness, solder joints, heat, radio, print tolerance.

## How the PCB fits

The CAD uses the hole, part and solder positions from the KiCad file. To convert: CAD X = KiCad X - 24.2, CAD Z = 97.2 - KiCad Y, both measured from the top left corner of the board.

- Three M2.5 screws hold it 1.0 off the ballast plate. The top one goes through the Feather as well.
- Solder joints stick out of the back. The plate has pockets 1.5 deep behind them, so **trim every joint and wire on the back to under 2**.
- The CO2 board has pins on one side only. Put foam tape under its other end.
- Keep X 31 to 44, Y 51 to 64 on the PCB low. The Feather's USB plug goes there.

## Wiring

Power: battery, then master switch, then flight PCB. The PCB feeds the 5 V board and the Feather straight from the battery. 5 V comes back for the servo and gas sensor. Everything else uses the Feather's 3.3 V.

The pin list is on the [carrier board page](../../../pcb/carrier/README.md). D5, D6, D9, D11 and D12 are my choices. Changing one now means changing the PCB too.

- **Servo:** its lead joins a short lead from the PCB with a plug, so it can be unplugged. Its power is off until the code sets D12 high.
- **Motion sensor:** buy the LSM6DSOX. The clock and an MPU-6050 normally both use address 0x68, so they would clash. Run an I2C scan to check every address.
- **Gas sensor:** it runs on 5 V. Before connecting it, measure its SDA and SCL with nothing else attached. They must not go above 3.3 V.
- **5 V board:** three wires (battery, 5 V, ground). Buy it without the screw terminals, or leave them off. They do not fit.

## Build order

1. Weigh the can and cut the steel strip first. **The PCB has to come off to change it.**
2. Screw in the strip, then the motion sensor.
3. Push the data logger onto its two pegs. Melt the peg tips over with a soldering iron.
4. Solder the wires to the flight PCB first, then the boards, because the Feather covers some wire holes. Test it on the bench. Fix it with three M2.5 screws.
5. Screw on the 5 V board. Tape on the GPS, pressure and gas sensors.
6. Join the wires and fit the antenna in its collar. Plug in the servo with the core held above the can, then slide the core in.

**The servo plug cannot be reached with the core in.** To take the core out, lift it about 75, unplug the servo, then lift the rest. So the servo lead needs at least 75 of slack, folded near the bottom of the PCB. I have not checked that the folded lead fits.

To program the Feather or charge through the boards, take the core out (four wall screws). The battery can be charged on its own. **Never plug USB into the Feather and the 5 V board at the same time.** Both contain chargers.

## Buy

- M2.5 pan head screws: 4 x 4 long, 4 x 5 long, 1 x 8 long
- LSM6DSOX motion sensor (Adafruit 4438)
- [868 MHz spring antenna](https://www.mouser.com/datasheet/2/418/9/ENG_DS_ant_868_vheth_ds_A-3237882.pdf), about 44 x 7, and thin coax with a uFL plug
- The small parts listed on the [carrier board page](../../../pcb/carrier/README.md)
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
