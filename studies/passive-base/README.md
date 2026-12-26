# Astros | Close-fitting leg slots and passive airbrakes

**Design study · CAD update pending**  
Keep the flat base. Narrow each opening to **6.8 × 45.1 mm** for the 6 mm arm and TPU sole. Carry a curved brake outside the shell on a thin fin attached to each arm. The brake moves with the existing hinge. Only the fin and arm need to cross the wall.

**Main finding** — The widest tested brakes gave the most drag and spin resistance. They also increased the tendency to tip when tilted. With the estimated extra mass, the predicted descent speed fell by only **0.02 m/s**. We need a measured deployment margin and a suspended stability test before adopting this geometry for flight.

![Proposed slot, stowed plan, deployed plan and side section](geometry.svg)

## Fit through the full swing

Dimensions are in millimetres. X points out along leg 01, Y follows its hinge, and Z starts at the underside of the base. The hinge centre is X28, Z10.5. Repeat the station at 120° and 240°. Keep the current 135° mechanical stop, downlock, TPU sole and seamless shell.

| Feature | Proposed dimension | What limits it |
|---|---|---|
| Three windows | Width 6.8, Z2.5–47.6 | 0.40 on either side of the arm. The existing 6.6 fork gap still leaves 0.30 per side at the hub. |
| Fin on each arm | X17.5–32.5, Y±0.6, Z22–39 | The web passes through the arm and ends inside the brake wall. It leaves 1.50 to the central Ø32 envelope. |
| Brake on each fin | Radii 32.3–32.7, X ≥ 19, Z22–39 | 0.40 thick, 53.23 tip to tip. The outer surface sits 0.30 inside the Ø66 gauge. |
| Stowed package | Nominal Ø65.4 × 111 | Only 0.30 radial gap to the shell. Verify warping, mounting and guide clearance. |
| Deployed brake | Lowest point 2.01 above the unloaded sole plane | A tilted landing or sole compression can close this gap. |

Each window loses **51% of its width** compared with the 14 × 46 opening. The extra height above the stowed foot accommodates the arc swept by its outer corner.

I sampled 0–135° every 0.25° using triangles from the earlier Astros arm and TPU sole. I included triangle crossings through the radial wall band. The smallest vertical clearances were **0.486 at the top** and **0.464 at the bottom**. The panel stayed at least 0.30 outside the shell. Its edge stayed 5.52° inside its half-sector. The fin cleared simple guide-head and lifted-keeper bounds by 3.0 and 4.5 respectively.

This check uses one symmetric station from the 21-part export and simplified bounds for later V3 hardware. It cannot detect every contact in the current 36-part assembly. It excludes print variation, bearing play, panel deflection and impact. The V3 floor seat intentionally touches the deployed arm.

## What the simulations show

The reference assumes a 320.13 g vehicle descending at 12.5 m/s under its open parachute. Neither value is a flight measurement. The comparison covers **168 combinations and three controls**. Each row below uses three 17 mm high panels, fins and the same canopy. The face angle measures the slope from a flat floor.

| Base slope | Panel span | Extra drag at 12.5 m/s | Torque opposing 60 rpm spin | Torque at +5° tilt | Speed with added mass |
|---|---:|---:|---:|---:|---:|
| 0° | 30.22 mm | 47.2 mN | 0.035 mN·m | +0.447 mN·m | 12.525 m/s |
| 0° | 42.16 mm | 66.0 mN | 0.098 mN·m | +0.669 mN·m | 12.495 m/s |
| 0° | 50.13 mm | 75.1 mN | 0.166 mN·m | +0.811 mN·m | 12.483 m/s |
| **0°** | **53.23 mm** | **77.7 mN** | **0.199 mN·m** | **+0.866 mN·m** | **12.480 m/s** |
| 10° | 53.23 mm | 65.8 mN | 0.199 mN·m | +0.866 mN·m | 12.503 m/s |
| 20° | 53.23 mm | 31.6 mN | 0.199 mN·m | +0.866 mN·m | 12.571 m/s |

**How to read the ranking.** X19-H17-F1-B0 gave the largest axial braking and spin resistance among fin-equipped cases. The model gives sloped bases less axial pressure by construction. It estimates no change in base pitching moment or wake. These comparisons favour retaining the flat base, but cannot establish a global aerodynamic optimum.

![Drag, post-deployment speed, pitch torque and hinge load](performance.svg)

### Braking depends on mass and airflow

- At 12.5 m/s the proposed panels add 0.0777 N, equivalent to **0.238 m/s²** of upward acceleration versus the same revised vehicle without panel drag. This is the incremental aerodynamic effect. Gravity and the parachute also act on the vehicle.
- Holding total mass fixed gives **12.348 m/s**. Restoring the wall adds up to 4.58 g in the solid-wall estimate. Three fins and skins add 2.30 g. The resulting **327.01 g** estimate gives **12.480 m/s**, versus **12.589 m/s** with narrow slots alone. The nominal allowance below 350 g is 22.99 g.
- At full model exposure the gain disappears above **7.92 g** of total added mass. At the estimated 6.88 g, the panels need about **87%** of nominal drag to break even. With 40% exposure the model gives **12.572 m/s**, faster than V3. Changing the coefficient and exposure together gives **12.443–12.595 m/s** at the same reference speed. This range describes scenarios, not statistical confidence.
- A lighter skin could help only if it holds its shape. Weigh all three revised stations, then repeat the calculation with actual masses. The assumed solid density is 1.24 g/cm³. The slot estimate counts material already present at some fork overlaps and ignores infill voids.

### Damping and self-righting differ

The fins present side area during rotation. In this calculation, most spin resistance comes from the curved brakes. Removing the fins changes opposing torque from 0.199 to 0.197 mN·m at 60 rpm. The fin also connects the arm to the skin. The model predicts pitch-rate damping around 0.070 mN·m per rad/s near zero tilt.

At **+5°** and a centre of mass 55 mm above the floor, the panels add **+0.866 mN·m** in the direction of tilt. They would amplify a small tilt on their own. A hypothetical vertical tether force of 2.8 N applied 20 mm above that centre changes the combined value to **−4.02 mN·m**. Tether force, lever and centre of mass need measurement. The model omits canopy swing, body moments and asymmetric flow. See NASA’s [explanation of restoring moments](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/rocket-stability/). Here the air approaches from the feet during descent.

### Can the legs still open?

At 15 m/s the estimated air load opposes each hinge most at **90°**, reaching **2.47 N·mm**. This estimate uses the entire curved skin. A sleeve that cannot overcome this load plus friction and other resistance may stall before the pin seats. No measured sleeve torque curve was available. A deployed leg still needs positive pin engagement.

## Method and limits

The model uses the [NASA drag equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-equation/) with air density 1.225 kg/m³. It borrows 1.28 from NASA’s [flat plate comparison](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/shape-effects-on-drag/) as a normal pressure coefficient. The actual curved assembly has no measured coefficient. This is a reduced-order pressure model. It does not solve the three-dimensional flow field.

1. Compare seven chord cuts from X31 to X19, four heights from 11 to 17 in steps of two, fins present or absent, and face slopes of 0°, 10° and 20°. Controls are V3, tight slots alone and fins alone. The sloped faces are ideal cones at equal projected area and mass. The face drag change is 1.28 × π × 0.032² × (cos² slope − 1) in square metres of drag area. No cone packaging change is assumed.
2. Divide each exposed half-skin into 50 × 10 cells. Exclude the 6 mm strip behind each leg for incremental descent loads. Resolve relative air velocity normal to each cell, including rotational motion. Sum ½ρ Cₙ A u |u| along the normal and take moments about the assumed centre of mass. Doubling cell counts on both axes changed the selected drag, spin and tilt results by less than 0.002%. That checks numerical resolution only.
3. Infer the original total drag area from 2mg/(ρv²). Add the incremental panel and face drag areas. Integrate downward velocity for six seconds with a 0.01 s midpoint step. Each trace starts at the corresponding mass’s pre-opening terminal speed. Full drag starts instantly. The final speeds agree with the steady formula within 0.00005 m/s. The hinge calculation separately samples the opening angle without predicting deployment time.
4. Vary reference speed from 10 to 15 m/s, normal coefficient from 0.8 to 1.6 and the panel force multiplier from 0.4 to 1.0. These parameters test sensitivity to unknown exposure. The model omits canopy interaction, unsteady wakes, skirt leakage, flexible panels and deployment transients.

## Native Onshape checklist

1. In the [Astros Part Studio](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/ac1d79908e7505e28be45f65), edit the leg bay sketch symmetrically about the radial centreline. Set width 6.8 and cut depth 45.1 from Z2.5. Check all three patterned cuts and the fork union.
2. Sketch the centred web and clipped annulus on a plane at Z22. Constrain both circles to the shell axis and the clipping chord to X19. Extrude each 17, joining the web and skin to its own arm only. Repeat at 120° intervals. Leave soles, magnets, pins, floor stops and shell separate from the moving arms.
3. In the [landing assembly](https://cad.onshape.com/documents/e838913d37944bf528a59db3/w/7261055f3f4a9e6a6899a03b/e/aa09980533eb7a89a33f4409), withdraw the keeper and pins. Check independent movement at 0°, 45°, 67.5°, 90°, 120° and 135°, including a delayed arm. Check both locked endpoints, pin seating and the reset path. Verify the brake does not catch a neighbouring panel or a recovery line.
4. Print one station first. Check folded fit in the Ø66 gauge, skin flex, fork clearance and sole compression. Measure opening torque throughout travel and test for stall, rebound, reverse motion and vibration. Compare suspended tilt, spin and descent against an otherwise identical baseline under controlled school supervision.

The school’s **Cansat Requirements_2026-7.docx** governs. Keep the folded package within Ø66 × 115 mm and total mass at 300–350 g. Keep the reusable parachute. The recommended descent range is 10–15 m/s with **10 m/s minimum**. At a 10 m/s baseline, a mass-neutral build could fall below that minimum at 9.92 m/s. Verify actual descent, 20 g structural resistance and 50 N recovery attachment separately. The study does not establish flight compliance.

## Reproduce the study

For the interactive reading copy, run `python build_report.py` after plotting. This [report builder](build_report.py) also requires Python-Markdown. The calculator scales the 60 rpm spin estimate approximately linearly with speed over 10–15 m/s.

Use Python 3 with NumPy 2.0 or newer and Matplotlib. Run `python study.py` then `python plots.py`. For the arm and sole check, use `python study.py --mesh "Astros - Landing assembly.zip"` instead. The earlier Onshape export must contain binary millimetre STLs named Arm 01 and Sole 01. Its SHA-256 is `c171aeb7dd75901b7105525fbf6ea96ae8137a35be2dc94b3d1c746a82173888`. The archive stays local. Without it the script writes a separate panel-only sweep.

[Model](study.py) · [Plot source](plots.py) · [171 cases](candidates.csv) · [541 positions](sweep.csv) · [45 sensitivity cases](sensitivity.csv) · [Speed traces](response.csv) · [Pitch moments](moments.csv) · [Hinge loads](hinge.csv)

