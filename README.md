# Astros CanSat landing gear

**Current design: V6.** Bare body, one servo for all three legs, and a small drag ring under the floor. It is a prototype: simulated and calculated, not built or tested.

[Open V6](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/8363fa9ab5f19868541c64df/e/ac1d79908e7505e28be45f65) · [Open V5](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/297dad6d517af18493a8c250/e/ac1d79908e7505e28be45f65)

| Study, 29 to 30 December 2026 | Result |
|---|---|
| [V6 base shapes](studies/v6-base-shapes/README.md) | Three buildable rings add about 4 to 6% drag. They cannot be told apart |
| [V6 leg drive fixes](studies/v6-drive-fixes/README.md) | Four fixes plus the parachute plate, spine, lid, switch opening, carrier PCB and boards, now in the V6 CAD with no unwanted clashes found. Not built or tested |
| [V6 leg drive review](studies/v6-servo-drive/README.md) | First version was not ready to print |
| [V5 fold-out ring](studies/v5-ring/README.md) | **Did not pass.** Too big when folded, and opening is unproven |

**Circuit boards:** [KiCad files](pcb/README.md), with the V6 carrier board, the ESP32 board and what still needs fixing on it.

V7 was meant to combine both brakes. It is on hold because the V5 ring did not pass.

## V4, passive airbrakes

[V4, folded](https://cad.onshape.com/documents/e838913d37944bf528a59db3/v/b11760db39aae2266d6254a9/e/aa09980533eb7a89a33f4409) · [Open Main, deployed](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/aa09980533eb7a89a33f4409) · [Open V3, stowed](https://cad.onshape.com/documents/e838913d37944bf528a59db3/v/41d88692648f2eeb87944576/e/aa09980533eb7a89a33f4409) · [Edit the Part Studio](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/ac1d79908e7505e28be45f65)

**V4 – Close-fit slots and passive airbrakes** retains 36 parts and 26 assembly mates. The Part Studio has 88 tree entries. Each 6 mm arm now passes through a 6.8 × 45.1 mm window. A radial web carries an external curved brake on each leg. The nominal folded envelope is Ø65.4 × 111 mm. The provisional vehicle mass is 324.20 g.

[Read the study and see all three poses](studies/passive-base/README.md) · [Browse the simulation archive](studies/README.md) · [Check V4 verification details](studies/passive-base/V4_VERIFICATION.md)

Both locked positions cleared Onshape interference detection with all 36 instances selected. Manual mate travel and sampled clearance checks do not establish powered release or flight stability. Additional spin resistance comes with a destabilising static pitch moment. The brakes may also stall weak springs. Verify physically before flight.

## V3 actuator baseline and retained mechanism

**V3 – Astros actuator and guided downlocks** has 36 parts, 84 Part Studio tree entries and 26 assembly mate features. Main was left deployed with the pins engaged and the keeper seated. V3 records the folded state. Onshape holds the native design. This repository records the engineering history and calculations.

**Status** — Both locked endpoints cleared Onshape interference detection. The release sequence was driven manually using native limits. Powered deployment, automatic relocking and resistance to vibration are unproven. Keep the design at prototype stage.

## Revision record

- [Pre-actuation baseline](history/01-landing-gear.md) covers the independent shell, leg geometry, magnets, TPU feet, earlier motion checks and provisional mass inputs. V2 preserves that 21-part assembly. Its proposed rotary cam, trip solenoid and mass table are superseded here.
- V3 uses a direct axial lift and three linear wedge cams. Fifteen new parts comprise three electromagnet bodies, a guide, cap and return ring, three elastomer sleeves, three wire springs and three headed stops. Floor stops and cam lands are integral features. No Orion dependency, servo, external access hole or waist joint was introduced.
- The first axle relief interrupted two pin-axis references. Recessing the sleeve by 1 mm preserved the end faces. All six pin and leg axes then resolved. Each leg still moves independently. The TPU soles and two magnets per leg stay on the corresponding moving arm.
- The assembly controls the poses. The Part Studio establishes part geometry and can show the original plunger datums rather than a locked assembly pose. Use the assembly for interference checks.

## How the mechanism is intended to work

1. **Hold** — With the coil off, a preloaded return ring should hold the plate down. Three flat lands back the steel plunger heads. A pin in each straight-sided socket takes reverse torque in shear. The embedded magnets assist seating. The 135° floor seats limit further opening.
2. **Release** — A centre electromagnet pulls the armature and the attached keeper up 3.5 mm. Three headed guides constrain rotation and stop travel. As the flats and ramps lift clear, the small wire springs should push the plungers out against magnetic attraction and friction. The retracted tips must clear the hubs before rotation.
3. **Open** — Pretwisted elastomer sleeves between the fixed cheeks and moving hubs supply the opening torque. Each leg swings to its own floor stop. Hold the keeper up until the slowest leg arrives. No timer or sensor was validated.
4. **Relock** — Removing current lets the annular spring push the plate down. The ramps drive plunger heads back toward the deployed sockets. Magnets assist the final seating. A missed socket can block the entire plate. Check each pin and full plate seating independently. The design needs no intended holding current at rest.
5. **Reset** — Support and unload the feet, isolate the electrical drive, lift the plate by hand, retract the pins, fold all arms against preload, seat the stow pins and lower the plate. Verify engagement before removing restraint. A reset fixture and safe arming inhibit remain open.

Power loss before release should leave the gear folded if the plate stays seated. Loss during travel can jam a pin or trap a partly deployed leg. A second pulse can reopen the mechanism. No independent spent-state catch is present.

## Native features and dimensions

All dimensions are nominal millimetres. Z is measured from the outside floor.

| Component | Geometry and interface |
|---|---|
| Floor stop at each fork | Integrated 5.6 wide stock, radial range 28–31.5, peak Z4.7145. A 1.25 × 45° bevel seats the shank at 135°. |
| Guided keeper | Ø44 × 3 plate at Z11–14. Each 2.1 × 45° closing ramp leaves 0.9 flat and a 0.4 tip. Nominal head clearance 0.2, leaving 1.8 engagement at first contact. Lifted tabs clear the head tops by 0.5. |
| Armature and stator | Ø26/6.4 × 2.5 plate at Z14–16.5. Pot core poles Ø13/6.4 and Ø26/23 from Z20.3 to 28.8. Back iron ends at Z31.3. The working gap falls from 3.8 to 0.3. |
| Winding and leads | Ø23/13 insulated winding envelope from Z20.6 to 28.8. Ø1.8 lead exit at radius 9 through back iron and cap only. Assess insulation, edge protection, lead diameter and strain relief on a sample. |
| Fixed mount | Ø6 post from floor Z2.5 to Z31.3, Ø10 lower shoulder to Z11, Ø32 × 2 cap. Three Ø2.5 posts at radius 19 have Ø4.5 heads at Z17.5–19. Ø2.6 keeper holes give 0.05 radial clearance. Floor attachment and cap retention still need detailing. |
| Keeper spring | Ø32/29 foam ring, seated height 17.3. Full lift leaves 13.8, a further 20.2% compression. Free height, preload, creep, bulging and force are unknown. |
| Hinge springs | Three Ø2/1.2 × 7.5 elastomer sleeves inset 1 from the cheek end. The 0.05 Boolean offset reduces the local steel core to Ø1.10. Specify bonded end bands, clearance along the twisting length, preload and an assembly method for the captive sleeves before fabrication. |
| Plunger springs | Three native helix and sweep solids. Ø0.10 wire on Ø2.25 mean diameter, 3 turns, 0.4 axial centreline span. The compressed envelope is 0.5 with about 0.033 between turns. End treatment, free length and fatigue life remain open. |

## Reproduce the CAD checks

Right-click each mate and choose **Apply limit position**. Local axes give opposite signs at station 03. To view the swing, use **Animate** and **Reciprocate** on a single revolute with pins clear. Do not force the arms through seated plungers.

| Step | Mates | Command |
|---|---|---|
| 1 | Safety keeper &#124; Slider | Min −3.5 to lift |
| 2 | Downlock 01 and 02 &#124; Slider | Max 0 to withdraw |
| 2 | Downlock 03 &#124; Slider | Min 0 to withdraw |
| 3 | Leg 01 and 02 &#124; Revolute | Min −135° deployed, Max 0° folded |
| 3 | Leg 03 &#124; Revolute | Max +135° deployed, Min 0° folded |
| 4 | Downlock 01 and 02, then 03 | Min −2 on 01/02, Max +2 on 03 |
| 5 | Safety keeper &#124; Slider | Max 0 to seat last |

The mates do not simulate magnetism, torque, impacts, contact or sequence timing. The spring shapes are static. The ring occupies the seated height and overlaps the raised plate in a rigid assembly. Exclude only that ring for the raised rigid-part check. The pin springs also remain compressed when their heads move away.

| Inspection | Observed result |
|---|---|
| V3, folded and locked, all 36 | No interferences |
| V3 geometry, deployed and locked, all 36 | No interferences |
| Upper limit, deployed, all plungers withdrawn, 35 rigid instances | No interferences with the foam ring excluded |
| Before guide posts, 33 parts, folded and deployed separately, locked | No interferences |
| Before guide posts, force all three pins out with keeper down | Exactly three keeper-to-head clashes, one per station |
| Independent motion | Applied all hinge and slider endpoints. Observed leg 03 moving during native animation with leg 01 deployed. No continuous collision or dynamic analysis. |

## What still blocks automatic operation

- **Capture and release** — A slider limit is not a physical pin retainer. The retracted tips are nominally flush. Add controlled overtravel clearance and a captive withdrawal stop before powering a spring-loaded trial. Verify that the springs overcome magnet pull, side load and friction throughout withdrawal. Verify that the keeper can overcome all three springs on return. Check the 0.2 gap, printed ramp edges and socket alignment under tolerance.
- **Vibration** — A seated flat blocks withdrawal. The keeper itself can still lift. The plate and original keeper alone impose about 3.05 N at 20 g along the axis. Determine the required hold-down and positive anti-lift restraint. Test power-off vibration, shock, reverse foot loading, pocket breakout, preload loss and rebound. Neither the original approximately 1° nominal pin play nor elastic motion disappears with a stop.
- **Actuator sizing** — Measure force across the complete 3.8–0.3 gap with the actual winding, return ring and guides. A two-wire switched pulse, inductive suppression and current limiting are local interface needs. Voltage, current, turns, duty cycle, driver and thermal limits remain unspecified. The earlier 3 mm solenoid cannot supply the direct 3.5 mm lift. Do not assume the provisional 1 A supply can operate this coil.
- **Mechanical integration** — Verify post parallelism and binding, axle bending at the step, sleeve bonding, magnet containment, pin travel, foam expansion, guide fastening and impact strength. Repeat release and reset at adverse orientations, with one delayed arm and with interrupted power. Reject partial locks, wear, pin migration or permanent set. Bench data and a qualified hardware BOM remain missing.

## V3 mass and school requirements

Run `python checks/actuation_v3.py` to reproduce the [nominal checks](checks/actuation_v3.py). The script passed its arithmetic assertions. It does not query Onshape or simulate forces.

| Provisional installed item | g |
|---|---:|
| Earlier shell and gear including soles | 79.41 |
| Steel armature and pot core | 33.94 |
| Winding pack assuming 60% copper by volume | 13.61 |
| Polymer guide and cap, steel guide stops, floor stop stock | 6.17 |
| Springs and fasteners allowance | 6.00 |
| Local wiring and strain relief allowance | 3.00 |
| Other flight equipment from the earlier workbook estimate | 178.00 |
| **Vehicle estimate** | **320.13** |

The school’s `Cansat Requirements_2026-7.docx` governs. The estimate is 20.13 g above 300 g and 29.87 g below 350 g. It replaces the earlier trip and bridge allowances. Small keeper and pin cuts were ignored. Material densities and fill are estimates. Reconcile duplicated wiring, future hardware and measured masses before assessing compliance.

V3 folded geometry was Ø65.28 × 111 against Ø66 × 115, leaving about 0.36 radial clearance. Verify the finished vehicle with retainers and leads fitted. The 20 g structural requirement, 50 N recovery attachment, battery and switch access, three-hour operation and £400 limit remain open at vehicle level.
