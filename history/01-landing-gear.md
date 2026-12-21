# Astros shell and landing legs

[Landing assembly](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/aa09980533eb7a89a33f4409) · [Shell and gear](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/ac1d79908e7505e28be45f65)

**Main contains the independent Astros design.** The 21-part assembly is saved deployed with three pins engaged and the keeper down. The lock geometry works at the tested poses. The drive, physical restraints and load tests are outstanding. Do not release for flight or final manufacture.

## Operating the model

Use **Apply limit position** on the named mates. Minus signs follow each local mate axis. Start at either locked endpoint.

| Order | Mate | Stowed or seated | Deployed or released |
|---|---|---|---|
| 1. Lift the keeper | Safety keeper &#124; Slider | 0 mm seated, Max | −3.5 mm lifted, Min |
| 2. Withdraw pins 01 and 02 | Downlock 01 &#124; Slider and Downlock 02 &#124; Slider | −2 mm engaged, Min | 0 mm withdrawn, Max |
| 2. Withdraw third pin | Downlock 03 &#124; Slider | +2 mm engaged, Max | 0 mm withdrawn, Min |
| 3. Swing each leg | Leg 01 &#124; Revolute and Leg 02 &#124; Revolute | 0°, Max | −135°, Min |
| 3. Swing third leg | Leg 03 &#124; Revolute | 0°, Min | +135°, Max |

4. At the intended endpoint, engage each pin. Lower the keeper last. To reset, unload the feet, lift the keeper, withdraw the pins, fold the legs to zero and repeat the locking sequence.
5. For motion review, leave the keeper up and pins withdrawn. Right-click each revolute, choose **Animate**, then **Reciprocate** over the limits. The shell stays fixed. Each leg carries its two magnets and matching TPU sole. The three legs move independently.

The sliders simulate displacements. Onshape does not automatically enforce contact, spring loads or the sequence. Driving through a seated lock can make solids overlap. Use **Check interference** to inspect a pose.

## Geometry in Main

- The native Part Studio has 49 feature-tree entries including defaults. The assembly has 21 instances and 21 mate features. The unibody has a continuous Ø64 mm wall, Ø60.4 mm bore, integral 2.5 mm floor, six fork cheeks and three 14 × 46 mm swing openings at 120°. There is no waist joint. Unused screw holes, payload holes, tabs and the old switch opening are gone.
- The 108 mm body takes a separate 3 mm lid with a Ø60/56 mm pilot extending 4 mm inside. Check lid retention, battery removal, switch access and recovery mounting against actual hardware before cutting the shell.
- Three tangential pivot axes sit at radius 28 mm and Z10.5 mm above the bottom. Each Ø2 × 12 mm pin runs through a Ø9 mm arm hub. The 6 mm arm fits a 6.6 mm fork. At 135° each 45° mounting face sits 13.188 mm below the floor. The uncompressed TPU extends the contact plane to 14.988 mm. Check stability under load.
- Each arm has two indexed Ø1.6 mm sockets at a 2.828 mm lever arm. The fixed guide is at local radial coordinate 26 mm and Z12.5 mm. At 0° or 135° a different socket aligns. Each has a Ø2.2 × 3.2 mm rear pocket for a Ø2 × 1 mm axial magnet. Provide a captive rear closure before testing. The nominal 0.8 mm seated pole gap and small steel target need force measurements.
- Each Ø1.5 × 5.5 mm magnetic steel plunger has a Ø3 × 0.8 mm head. The pin engages 2 mm. Its cylindrical wall takes reverse torque in shear. The magnets assist seating. Keep the loaded face straight so leg torque cannot cam the pin out.
- The Ø44 × 3 mm keeper has a Ø6.4 mm centre bore. Its three integral tabs span local X18 to 27.5 mm and Y−10 to −7.5 mm, repeated every 120°. Seated at Z11–14 mm, each tab stands 0.2 mm behind its head. Nominal engagement remaining at first contact is 1.8 mm. Lift 3.5 mm to clear the heads by 0.5 mm. A physical guide and a positive stop must hold this position accurately.

## Soft TPU soles

The orange parts **TPU 85A | Sole 01**, **02** and **03** correspond to the same-numbered arms. Each is a separate solid in the arm’s rigid group. Edit the sole thickness, anchor sketch, centred key extrusion or rim fillet before the circular pattern. The Boolean feature **Foot sockets | captive TPU keys** keeps all three soles and cuts the matching recesses in the arms.

- Each 6 × 6.364 mm seat takes a 1.8 mm thick pad. The 0.4 mm rim radius leaves about 28.93 mm² of flat contact area per foot. The nominal folded pad corners stay within radius 31.92 mm, inside the existing hub envelope.
- A Ø2.4 × 4 mm rounded key projects into each foot. Its centre lies 0.707 mm behind the interface. The opening is about 1.94 mm wide, with 1 mm of rigid material at each end of the key. The shared interface has zero nominal manufacturing clearance. Keep the paired bodies registered for multi-material fabrication. For separate prints, test one socket for insertion, pull-out, peel, compression and wear before adjusting clearance. Check pad retention after repeated deployments and representative impacts.
- The custom Onshape material uses [NinjaFlex TPU 85A](https://ninjatek.com/wp-content/uploads/NinjaFlex-TDS.pdf) at 1.19 g/cm³ as a provisional reference. The three soles total 249.983 mm³ and 0.297 g in CAD. Rigid arm volume fell from 3,611.472 to 3,565.213 mm³. Net change is about +0.24 g assuming solid PLA. No impact absorption or adhesion was measured.

## Checks and limits

| Current 21-part assembly | Onshape result |
|---|---|
| Folded, pins withdrawn and keeper raised | No interference |
| Leg 02 at −67.5°, others folded | No interference. Visual check confirmed the pad followed its arm after correcting the pattern order. Restored −135° limit. |
| Deployed, pins engaged and keeper seated | No interference. All three sole faces measured parallel to the floor at 14.988 mm. |

The following lock checks predate the TPU soles.

| Onshape check | Result |
|---|---|
| 18 parts, stowed, pins engaged and keeper down | No interference |
| 18 parts, stowed and deployed separately, pins withdrawn and keeper up | No interference |
| 18 parts, leg 01 at −67.5°, others folded, release clear | No interference |
| 18 parts, deployed, pins engaged and keeper down | No interference |
| Forced pin withdrawal while deployed with keeper down | Exactly three clashes, one per head against the keeper. All cleared when lifted. |
| Before adding the keeper, leg 01 forced 5° back from deployed | The seated pin hit arm 01 at −130°. With pin withdrawn the same pose cleared. Restored −135° limit. |

Native animation was checked on all three hinges during the build. Final checks sampled poses and exercised the release sequence manually. There was no full continuous contact analysis, powered deployment or physical testing.

**Backlash and weak sections.** The 0.05 mm nominal radial pin clearance allows about 1° from centred engagement before contact, even before guide play or flex. Outward spring torque should keep the leg against a separate 135° seating stop. The stop must absorb opening impact. The nominal outer ligament at the magnet pocket is only 0.57 mm. Check breakout, bearing, pin bending and wear. Evaluate a metal hub insert before loading a print. The current pivot fit is nominally line-to-line. Specify running fits and retain both ends. At withdrawal the pin tip is flush with the arm face, with no manufacturing reserve. Provide and verify additional withdrawal clearance. Check the small floor-edge clearance, about 0.46 mm at deployment.

A 1 N perpendicular force at the far end could put about 12.6 N on the pin from leverage alone. For measured reverse torque T in N·mm, evaluate pin load T / 2.828 in N. Measure touchdown, airflow and vibration loads before choosing allowables. The school’s 20 g requirement alone does not define those loads.

## Actuation design awaiting hardware

Use one **spring-driven, single-cycle cam** with an electromagnetic trip. The proposed hardware below is outside the 18 modelled solids. No servo or sustained coil current is needed in the intended locked state.

1. Mount the solenoid centrally above the raised plate on a stationary bridge. Its short pull trips a sear on a manually wound cam. Use a separate spring to turn the cam. Keep a mechanical arming inhibit until permitted release after ejection. Route the strain-relieved pair up a fixed rib outside all travel. Use a verified pulse supply, switching stage and inductive suppression.
2. Use a captured cam follower to lift the plate first. Guide it on a centre post with peripheral anti-rotation rails. A round bore alone permits rotation. At 26 mm radius about 0.44° of rotation consumes 0.2 mm. Include guide clearance, angular play, runout and deflection in the fit budget.
3. During the raised dwell, a second track drives three forked pullers under the plunger heads. Provide independent compliant take-up. Withdraw the pins fully before rotation. Preloaded torsion springs at the pivots supply opening torque through the whole arc. The existing 0.3 mm side gaps cannot house ordinary coils. Develop an outboard cassette with a keyed rotating axle on the opposite cheek and revise the current fixed pins and mates accordingly.
4. Keep the pins clear until the folded sockets pass. Allow individual return springs and the magnets to seat them at the deployed stops. Include enough dwell for the slowest leg. Use lost motion so a missed socket blocks final seating without crushing a head. A blocked plate means incomplete lock. Check each leg individually.
5. Return the plate only after all pins seat. Trap its follower under a flat cam land and engage a separate mechanical end catch. The catch must prevent reverse cam rotation and a second pulse must leave the mechanism spent. Require deliberate manual reset. This restraint is essential to resist vibration. The current slider can still lift freely in CAD.
6. With no power before tripping, the intended mechanism stays folded. After a full trip the stored energy must complete the cycle. Power loss mid-trip, a partial release or a jam can still prevent locking. Verify these failure cases, including one stuck arm. For reset, support the body, isolate power, release the catch, operate the sequence by hand, rewind and check all three seats.

**Sizing gates.** The [Adafruit 2776](https://www.adafruit.com/product/2776) candidate has a 20 mm body, 12.6 g mass, 5 V and 1.1 A nominal draw, and 80 gf at 3 mm. Its quoted stroke falls short of the 3.5 mm keeper lift. The provisional 1 A boost in Budget H14 falls short of nominal coil current. Use it only as a trip candidate pending a measured force curve, sear load and verified pulse supply. The 5.74 g keeper alone develops about 1.13 N at 20 g. Size the locked restraint independently of the coil.

**Trip mounting interface.** The [2776 drawing](https://cdn-shop.adafruit.com/product-files/2776/2776diagram.jpg) gives a 12 × 11 mm cross-section (±0.2 mm each), 20.5 mm frame and 29.1 ±0.4 mm overall length in the section view. Allow moving clearance at both ends. Place the Ø1.6 mm rod and Ø3 mm head toward the sear. On the mounting face the two Ø1.5 mm holes are diagonally offset by 6 mm across and 10 mm vertically, with the lower hole 5 mm above the base. Verify thread, engagement depth and handedness on a sample before drilling the bridge. The drawing specifies 50 ±5 mm leads while the product listing gives about 57 mm. Plan routing against the shorter length and check the connector. The frame dimensions alone do not establish fit with the cam or flight equipment.

The [S-02-01-N](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-2mm-1mm_S-02-01-N) is an axial N48 disc, Ø2 × 1 mm, ±0.1 mm, 0.024 g. Either pole attracts a suitable steel pin. Catalogue contact force cannot establish force across this gap. Measure pull against the actual pin over travel and temperature. Measure hinge friction, aerodynamic torque and opening torque over the full arc. Use the worst measured forces and losses to size the cam, springs and stroke. Verify release time under load before fixing dwell angles or mount holes.

**Bench acceptance pending.** Gauge the complete folded vehicle. Test repeated stow, release and manual reset in adverse orientations. Verify full seating and keeper capture without power. Apply reverse foot load, vibration and shock in each axis. Measure angle change, pin withdrawal, damage and post-test cycling. Reject any disengagement, incomplete deployment, binding or permanent set. Establish the allowed elastic movement and test load spectrum with the team. No zero-motion guarantee follows from CAD.

## School limits and provisional mass

The school’s `Cansat Requirements_2026-7.docx` governs. Complete stowed envelope Ø66 × 115 mm, 300–350 g total, 20 g structural requirement and 50 N recovery attachment check. The modelled folded hub corners set a nominal Ø65.28 mm envelope, calculated as 2 × √(32.5² + 3²). Height is 111 mm. Only about 0.36 mm radial margin remains. Recheck with retainers, tolerances and all flight equipment. Confirm battery and switch access, three-hour operation and the £400 cap separately.

| Item | g | Basis |
|---|---:|---|
| Shell, lid and three recessed arms | 71.98 | Onshape volumes, 58.047 cm³ |
| Three TPU soles | 0.297 | Onshape, 249.983 mm³ at 1.19 g/cm³ |
| Keeper | 5.74 | Onshape 4.630 cm³ |
| Three axles and three plungers | 1.25 | Onshape 0.1592 cm³ |
| Six disc magnets | 0.14 | Candidate catalogue masses |
| Modelled subtotal | 79.41 | Assumed solid PLA at 1.24 g/cm³ and steel at 7.85 g/cm³ |
| Trip solenoid | 12.60 | Candidate only |
| Bridge, cam, guides and pullers | 12.00 | Design allowance |
| Springs, stops, retainers and fasteners | 6.00 | Design allowance |
| Local wiring and strain relief | 3.00 | Design allowance |
| Remaining equipment | 178.00 | Provisional workbook subtotal |
| Estimated total before trim | 291.01 | Unverified, 8.99 g below minimum and 58.99 g below maximum |

`CanSat 26-27 - Astros_v10.xlsx`, Budget H33 totals 317 g. Excluding H13, H17, H21, H22, H26 and H31 removes the servo, bench lead, tape, hatch magnets, old shell and trim allowance. The remaining estimate includes the existing spine, plates, chute and wiring. Reconcile additions, duplicated items, power changes and real weighed masses before adding ballast. Compliance remains open.

## Source history

- Read `Orion to Astros - CanSat Handover.txt` first. Eric’s later request for complete independence supersedes its reuse instructions. The older PDR servo and hatch magnets do not define this release.
- With permission, labelled Orion history point `b42fae9e1dfda35d9b94f1bb` in Main workspace `a1607f131f78eafa0de4b4b2` as [Astros shell and hinge reference b42fae9](https://cad.onshape.com/documents/1c1b70a573e69452eb696d57/v/66daf2bf9839e24500f5fa1a/e/47000dbbbe3c4cd910bdd21c). An inspection tab-order change was reversed. Geometry stayed unchanged.
- Historical reference only. Auger integration, Auger Mechanism Assembly &lt;1&gt; and [Auger Sampling Cartridge](https://cad.onshape.com/documents/1c1b70a573e69452eb696d57/v/66daf2bf9839e24500f5fa1a/e/b4881f9d766191ac7b5d42ce) supplied a lower housing, annular frame and three each of Folding landing leg, Pivot barrel, Pivot retainer and Carrier mounting screw. Primary Mission Module and Parachute and Recovery Module supplied the former upper shell and cap.
- Astros version **V1 - Before retiring linked reference assembly** preserves the earlier split build. Both linked Part Studios and the old Assembly 1 were removed from Main. No Orion parts or external Derived features remain in the active model. No separate STEP, final mechanical BOM or physical release test record was found in the Astros folder.

