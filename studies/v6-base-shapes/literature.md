# What published measurements say about the bottom face and drag

Checked 29 December 2026. All drag coefficients (Cd) use the frontal circle area, pi x D^2 / 4, unless stated. "Re" is Reynolds number based on diameter. "L/D" is length divided by diameter.

Our case: 64 mm diameter, 111 mm long, L/D 1.73, Re 43,000-64,000, flat bottom face with a sharp edge. A 4 mm rim makes the body 115 mm long, L/D 1.80.

## Main answers

| Question | Answer | How solid is it? |
|---|---|---|
| Cd of the current flat base | **about 0.74-0.75, range 0.72-0.80** | Good. Measured on magnetically held cylinders at nearly the same L/D, but read by eye from a chart |
| Extra drag from a 4 mm dish or cup | **probably 0-10%, so Cd about 0.74-0.82** | Weak. This is our estimate. No source measured a shallow cup on a cylinder like ours |
| Most that any front shape could give | **about 1.1** if air still rejoins the side; **1.33-1.42** is the value for a deep open hemisphere cup | The 1.1 is our calculation. The cup value is from tables, not our L/D |
| Rounding the bottom edge | Lowers drag | Direction is clear. Size at our Re was not found |

## 1. Flat-faced cylinder: drag against length

Values marked * were read by eye from a chart in source S1, about +/-0.02.

| L/D | Cd | Minus base pressure coefficient | Measured by |
|---|---|---|---|
| 0 (disc) | 1.17* | - | Roberson, rear support rod |
| 1.0 | 1.10*; 1.13; 1.07 corrected to open air | 0.27* | Nonomura; Yokota; S2 |
| 1.0 | 0.90* | - | Roberson, rear support rod |
| 1.27 | 0.96* | 0.26* | Higuchi; Sawada |
| 1.41 | 0.81* | 0.15* | Higuchi; Sawada |
| 1.55 | 0.76* | 0.11* | Higuchi; Sawada |
| 1.62-1.68 | 0.75* | 0.05-0.07* | Higuchi; Sawada |
| **1.79** | **0.73-0.75*** | **0.09*** | Higuchi; Sawada |
| 2.0 | 0.75-0.79*; 0.79; 0.76 corrected to open air | 0.03* | Higuchi, Nonomura; Yokota; S2 |
| 2.0 | 0.85* | - | Roberson, rear support rod |

**What this means for us**

- L/D 1.73 sits in the lowest-drag part of the curve. S3 puts the minimum at L/D 1.6-1.7 and says it is below 0.8.
- The curve is steep just to the left. Going from L/D 1.6 down to 1.27 raises Cd from about 0.75 to 0.96.
- Most of our drag comes from the front face. Taking about 0.07 for the rear from 0.74 leaves about 0.67 (our subtraction, assuming one base pressure reading stands for the whole rear face).

**Reynolds number.** Higuchi's data were mostly taken at Re 100,000 (S4), higher than ours. S2 found any change with Re was within its error, from 60,000 to 500,000. S5 saw the same flow pattern at 34,600. We expect little change across our range, but nobody we found measured L/D 1.73 at exactly our Re.

## 2. Does the air rejoin the side?

Air leaves the sharp front edge, then may rejoin the side wall further back.

- L/D 1.0: it does not rejoin (S2, S5).
- L/D 1.5: it rejoins on and off (S5). S2's introduction gives L/D 1.5-1.6 as the changeover.
- L/D 2.0: it rejoins (S2, S5).
- Lowest drag happens when it rejoins right at the back edge (S4).

At L/D 1.73 it should rejoin close to the back edge. When it does, pressure behind the body is higher, so drag is **lower**.

**Why this matters for a dish.** A dish can throw air outwards more strongly at the rim. If that stops the air rejoining the side, drag could rise sharply towards the L/D 1.0-1.3 values (0.96-1.10). By our estimate the separated region would need to grow by roughly a quarter before Cd reached even 0.81. No source tested this. The simulation must predict this region well, or the ranking of shapes will be unreliable.

## 3. Cups, dishes and hollow faces

| Shape | Cd | Conditions | Source |
|---|---|---|---|
| Hollow hemisphere, open side to the wind | 1.33-1.42 | Table value, Re not given | S8 (secondary) |
| Same | 1.33 | Eiffel's value, quoted in S6 | S6 |
| Same, 155 mm cup | about 1.3-1.8 | Re about 47,000-188,000 | S6, see warning |
| Flat disc | 1.17 | Above Re 1,000 | S9 (secondary) |
| Pellet, cone nose | 0.668 | Re 54,000, **Mach 0.58** | S7 |
| Same pellet type with a hole in the cone | 0.714 (+7%) | Same | S7 |
| Pellet, flat nose with chamfered rim | 0.561 | Same | S7 |

**Warning on S6.** Its force is normal force, which equals drag only when the cup faces straight into the wind. The scanned text disagrees with itself. The tables appear to give 1.39, 1.34, 1.49 and 1.54 for a lone cup, while the discussion gives 1.62, 1.76, 1.58 and 1.57. Do not use it as a precise target.

**Warning on S7.** This is below the speed of sound but fast enough for air to compress. The pellets have a narrow waist and a tail, so they are not cylinders. The hole covers the middle of a cone, not a flat face. Its pressure method had a 12.2% error, and its two methods put the flat and hollow pellets in opposite order. It is a hint, not proof.

**How the 0-10% estimate was made (our reasoning, not a measurement)**

- A deep cup (half a diameter deep) has 14-21% more drag than a flat disc: 1.33-1.42 against 1.17.
- Our dish is 4 mm, or 0.06 diameters, an eighth of that depth. Straight-line scaling gives 2-3%.
- Shallow cups might gain faster than a straight line, and the pellet hole gave 7%. So we allow up to 10%.
- 5% more drag would slow the fall by about 2.4%.

**How the upper limit was made (our calculation)**

- Average pressure on the front face cannot exceed the full stopping pressure, coefficient 1.0. Ours is about 0.67.
- Adding about 0.07-0.09 for the rear gives about 1.1, roughly 45% above today. That would slow the fall by about 17%.
- If the air also stopped rejoining the side, the rear could add 0.2-0.3, giving about 1.2-1.3.
- The deep-cup value of 1.42 is the outer limit. A 4 mm feature will not get near it.

## 4. Rounding the bottom edge

We found **no opened source with measured Cd against edge radius for a cylinder at our Re**.

- A square-fronted van went from Cd 1.13 to 0.68 when its upright corners were rounded to 0.2 of its width (S10). Re was in the millions, based on length.
- A computer study of long cylinders found that rounding which fully stops separation cuts total drag to 17-32% of the sharp-edged value (S11). This is a simulation. We could only read its abstract.
- A wind tunnel and computer study found that the flow at the edge depends on radius and Re together (S12, abstract only).

For K1 (3 mm) and K2 (8 mm), Re based on edge radius is only about 2,500 and 6,700 at 12.5 m/s. The air may still separate, so do not assume the large savings above. Both should still come out at or below the sharp-edged Cd. Keep the real edge sharp if more drag is wanted.

## 5. Will it wobble?

- Blunt cylinders have unsteady wakes. S5 links slow pulsing (Strouhal number about 0.024) to drag changes, and faster vortex shedding (about 0.13) to sideways forces.
- At 12.5 m/s these are about 5 cycles per second and 25 cycles per second for our body.
- Sideways force changes are weaker at L/D 2.0 than at 1.5 or below (S5).
- A very short cylinder (L/D 0.30) showed a clear pitching force at Strouhal number 0.155 (S1).
- Tests on open hemisphere cups found an unsteady jump between two states at about 45 degrees to the wind (S13).
- **Gap:** no source compared the wobble of flat and hollow faces on a cylinder at low speed. We cannot say a dish is steadier. Centre of mass position and a drop test matter more here.

## 6. Targets for the simulations

| Check | Aim for | Why |
|---|---|---|
| B0, L/D 1.73 | Cd 0.74-0.75; accept 0.70-0.80 | Section 1 |
| B0 rear centre pressure coefficient | about -0.05 to -0.09 | Section 1 |
| Flat cylinder, L/D 1.0 | Cd 1.07; accept 1.0-1.13 | S2, open-air value |
| Flat cylinder, L/D 2.0 | Cd 0.76; accept 0.72-0.80 | S2, open-air value |
| Air rejoining the side | No at 1.0; on and off at 1.5; yes at 2.0 | S5 |
| Thin disc (optional) | Cd about 1.17 | S1, S9 |
| Unsteady runs | Strouhal numbers near 0.13 and 0.024 at L/D 1.0 | S5 |

Run L/D 1.0 and 2.0 **as well as** 1.73. A model can get 0.75 by luck and still get the side flow wrong. Unsteady runs should cover many slow pulses: 20 of them is about 4 seconds at 12.5 m/s. Differences between shapes smaller than the simulation's own error should be reported as "no clear difference".

The accept ranges are our choice, based on the scatter between sources.

## 7. Where sources disagree

1. **L/D 1.0:** the older rear-rod test gives 0.90; magnetic tests give 1.07-1.13. We trust the magnetic tests because nothing sits in the wake.
2. **L/D 2.0:** 0.85 with the rod, 0.75-0.79 magnetic. Hoerner's graph, as reported by S9, gives about 0.81 above L/D 2.
3. **Tunnel walls:** walls raise Cd. S2 lists 1.23 and 0.86 for Nonomura's models at 3.72% blockage, but S1 plots Nonomura at about 1.10 and 0.79. The S1 points may already be corrected. We could not check.
4. **Length for lowest drag:** 1.6-1.7 measured (S3); about 2.4 in a simulation (S11).
5. **Deep cups:** 1.33 to about 1.76.
6. **Pellets:** the force balance puts the hollow nose above the flat one (0.714 against 0.561); the pressure method puts it slightly below (0.678 against 0.699).

## 8. Sources

"Opened" means the page or document itself was read. Many web pages were read through a tool that extracts text, so check a number against the original before quoting it formally.

| ID | Source | Used for | Re | Status |
|---|---|---|---|---|
| S1 | Kuwata (2019), Tohoku University slides. https://www.ifs.tohoku.ac.jp/Boeing/ppt/20191212/5.Kuwata.pdf | Chart of Cd and base pressure against L/D | Not given on the chart | Opened, chart read by eye. It re-plots other teams' data |
| S2 | Wind tunnel wall-effect study of magnetically held cylinders (2025), Fluids 10(2), 42. https://mdpi.com/2311-5521/10/2/42 | Cd at L/D 1.0 and 2.0, open-air values | 60,000-500,000 | Opened. Straight-line fit through only 2-3 wall sizes |
| S3 | Sawada, JAXA project summary 15560163. https://kaken.nii.ac.jp/grant/KAKENHI-PROJECT-15560163 | Lowest drag at L/D 1.6-1.7, below 0.8 | Printed as "50000 to 10000", probably 100,000 | Opened. Says wall effects were not settled |
| S4 | Higuchi, Sawada and Kato (2008), J. Fluid Mech. 596, 49-72. https://doi.org/10.1017/S0022112007008956 | Why drag is lowest | 50,000-110,000, mostly 100,000 | Abstract only. Its Cd values come from S1 |
| S5 | Yokota and Nonomura (2024), J. Fluid Mech. 982, A10. https://arxiv.org/html/2307.02699v2 | Air rejoining the side, wake rhythm | 34,600 | Opened in part. No mean Cd found |
| S6 | Hubbard and Brescoll (1934), NACA TN 502. https://ntrs.nasa.gov/citations/19930081253 | Open hemisphere cup | About 47,000-188,000 | Opened as scanned text with errors |
| S7 | Ladommatos (2019), air rifle pellet drag, UCL. https://doi.org/10.1177/1754337119831107 (free copy at discovery.ucl.ac.uk, item 10072258) | Hollow against flat and cone noses | 54,000, Mach 0.58 | Opened, tables read directly. Area is the head rim |
| S8 | Engineering Toolbox. https://www.engineeringtoolbox.com/drag-coefficient-d_627.html | Cup 1.33-1.42 | Not given | Opened. Secondary; original not checked |
| S9 | Aerospaceweb. https://aerospaceweb.org/question/aerodynamics/q0231.shtml | Disc 1.17, Hoerner's 0.81 | Disc: above 1,000 | Opened. Secondary |
| S10 | Saltzman and Meyer (1974), NASA TM X-56023. https://ntrs.nasa.gov/citations/19740009590 | Rounded van corners | Millions, based on length | Opened as scanned text. Not a cylinder |
| S11 | Lee, Choi and Kim (2012), J. Soc. Naval Architects of Korea 49(6), 512-520. https://koreascience.or.kr/article/JAKO201205061575323.page | Edge rounding, length | Not found | Abstract only. Simulation |
| S12 | Veldhuis and Henneman (2007), SAE 2007-01-4291. https://saemobilus.sae.org/content/2007-01-4291 | Radius and Re both matter | Not given | Abstract only |
| S13 | Brevoort and Joyner (1934), NACA TN 489. https://ntrs.nasa.gov/citations/19930081442 | Cup unsteadiness | Up to 400,000 | Opened as scanned text. Force tables unreadable |

### Could not be checked at source

- **Hoerner, Fluid-Dynamic Drag:** the online copy was missing. We only have what S9 reports.
- **ESDU data sheets:** not found openly.
- **Nonomura (2018), Yokota (2021) and Roberson (1972):** publisher pages would not open or were not reached. Their numbers come from S1 and S2.
- **AEDC-TR-72-180** (flat-faced cylinders, L/D 0.75, 1.15 and 1.53, below and above the speed of sound, with stability): very relevant, but the site refused access. Worth requesting. Any supersonic results in it must not be used here.
- **Yokota, Asai and Nonomura (2023):** a search summary says that at L/D 1.0 the air starts rejoining the side at about 9 degrees of tilt. Not confirmed.

### Left out on purpose

Forward-facing cavity papers found in the search were for high-speed flow (one at Mach 5.9, others supersonic). Shock waves control drag there, so the results do not apply at 10-15 m/s.
