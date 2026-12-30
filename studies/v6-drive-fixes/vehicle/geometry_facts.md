# V6 geometry and team-file facts

Source STL: `Astros - SG90 recovery/exports/Astros V5 routing.zip`, read in memory. Volume and centroid are **measured** from the triangles (signed tetrahedra). Densities are **assumed**. Mass = **calculated**, 100 % solid (upper bound for printed parts). mm, Z0 outside floor. Local y/x as in the project brief.

## A. STL parts present in the routing export

| Part | V mm3 | centroid x,y,z | z range | rho g/cm3 | g solid | note |
|---|---:|---|---|---:|---:|---|
| Arm 01 | 1192.4 | 27.97, -0.02, 23.99 | 6.00 to 46.00 | 1.27 | 1.514 | PETG |
| Arm 02 | 1192.4 | -13.97, 24.23, 23.99 | 6.00 to 46.00 | 1.27 | 1.514 | PETG |
| Arm 03 | 1192.4 | -14.00, -24.21, 23.99 | 6.00 to 46.00 | 1.27 | 1.514 | PETG |
| Astros access lid | 11105.1 | 0.00, 0.00, 109.04 | 104.00 to 111.00 | 1.27 | 14.104 | PETG |
| Astros unibody | 44905.4 | 0.00, 0.00, 45.25 | 0.00 to 108.00 | 1.27 | 57.030 | PETG |
| Fairlead 01 | 52.4 | 18.07, 1.45, 4.73 | 2.50 to 7.35 | 1.27 | 0.067 | PETG |
| Fairlead 02 | 52.4 | -10.29, 14.92, 4.73 | 2.50 to 7.35 | 1.27 | 0.067 | PETG |
| Fairlead 03 | 52.4 | -7.78, -16.37, 4.73 | 2.50 to 7.35 | 1.27 | 0.067 | PETG |
| Lock plunger 01 | 15.4 | 26.00, -6.91, 12.50 | 11.00 to 14.00 | 7.85 | 0.121 | steel |
| Lock plunger 02 | 15.4 | -7.02, 25.97, 12.50 | 11.00 to 14.00 | 7.85 | 0.121 | steel |
| Lock plunger 03 | 15.4 | -18.98, -19.06, 12.50 | 11.00 to 14.00 | 7.85 | 0.121 | steel |
| Magnet 01 B | 3.1 | 28.00, 0.30, 7.67 | 6.67 to 8.67 | 7.5 | 0.024 | NdFeB |
| Magnet 02 B | 3.1 | -14.26, 24.10, 7.67 | 6.67 to 8.67 | 7.5 | 0.024 | NdFeB |
| Magnet 03 B | 3.1 | -13.74, -24.40, 7.67 | 6.67 to 8.67 | 7.5 | 0.024 | NdFeB |
| Pin 01 | 21.0 | 28.00, 0.99, 10.50 | 9.50 to 11.50 | 7.85 | 0.165 | steel |
| Pin 02 | 21.0 | -14.86, 23.75, 10.50 | 9.50 to 11.50 | 7.85 | 0.165 | steel |
| Pin 03 | 21.0 | -13.14, -24.74, 10.50 | 9.50 to 11.50 | 7.85 | 0.165 | steel |
| Pin capture 01 | 30.6 | 26.00, -8.67, 12.50 | 10.25 to 14.75 | 1.27 | 0.039 | PETG |
| Pin capture 02 | 30.6 | -5.49, 26.85, 12.50 | 10.25 to 14.75 | 1.27 | 0.039 | PETG |
| Pin capture 03 | 30.6 | -20.51, -18.18, 12.50 | 10.25 to 14.75 | 1.27 | 0.039 | PETG |
| Pin seat 01 | 6.5 | 26.00, -6.25, 12.50 | 10.25 to 14.75 | 1.27 | 0.008 | PETG |
| Pin seat 02 | 6.5 | -7.59, 25.64, 12.50 | 10.25 to 14.75 | 1.27 | 0.008 | PETG |
| Pin seat 03 | 6.5 | -18.41, -19.39, 12.50 | 10.25 to 14.75 | 1.27 | 0.008 | PETG |
| Plug 01 A · nonmagnetic | 3.1 | 26.00, 0.30, 12.50 | 11.50 to 13.50 | 1.27 | 0.004 | nonmagnetic, PETG taken |
| Plug 02 A · nonmagnetic | 3.1 | -13.26, 22.37, 12.50 | 11.50 to 13.50 | 1.27 | 0.004 | nonmagnetic, PETG taken |
| Plug 03 A · nonmagnetic | 3.1 | -12.74, -22.67, 12.50 | 11.50 to 13.50 | 1.27 | 0.004 | nonmagnetic, PETG taken |
| SG90 - Common shaft · three outputs | 715.6 | 0.00, 0.00, 6.68 | 4.20 to 9.80 | 1.27 | 0.909 | PETG |
| SG90 - Floor cradle · PA6-GF | 2670.8 | -10.24, 0.00, 14.02 | 2.50 to 20.40 | 1.27 | 3.392 | PA6-GF in name; 1.14-1.36 possible |
| SG90 - Horn insert · fit sample | 181.9 | 0.00, 0.00, 8.70 | 7.40 to 10.00 | 1.27 | 0.231 | PETG |
| TPU 85A - Sole 01 | 83.3 | 28.65, 0.00, 44.15 | 41.50 to 47.11 | 1.19 | 0.099 | TPU 85A |
| TPU 85A - Sole 02 | 83.3 | -14.32, 24.81, 44.15 | 41.50 to 47.11 | 1.19 | 0.099 | TPU 85A |
| TPU 85A - Sole 03 | 83.3 | -14.32, -24.81, 44.15 | 41.50 to 47.11 | 1.19 | 0.099 | TPU 85A |
| Tendon folded 01 | 5.7 | 17.93, 1.89, 6.94 | 5.60 to 14.02 | 1.0 | 0.006 | UHMWPE cord |
| Tendon folded 02 | 5.7 | -10.60, 14.58, 6.94 | 5.60 to 14.02 | 1.0 | 0.006 | UHMWPE cord |
| Tendon folded 03 | 5.7 | -7.33, -16.47, 6.94 | 5.60 to 14.02 | 1.0 | 0.006 | UHMWPE cord |
| Torsion spring - A | 15.1 | 28.00, -1.25, 10.50 | 9.50 to 11.50 | 1.15 | 0.017 | mass.py value |
| Torsion spring - B | 15.1 | -12.92, 24.87, 10.50 | 9.50 to 11.50 | 1.15 | 0.017 | mass.py value |
| Torsion spring - C | 15.1 | -15.08, -23.62, 10.50 | 9.50 to 11.50 | 1.15 | 0.017 | mass.py value |

All 38 parts: **81.86 g**, CoG -0.42, 0.00, 52.66 (calculated, solid, legs folded).
Without the 3 torsion springs (V6 has no hinge springs) and the horn fit sample: **81.57 g**, CoG -0.43, 0.00, 52.81.

Shell + lid only: 71.13 g, CoG 0.00, 0.00, 57.90.

Excluded: `SG90 - Motor envelope · 33 × 13 × 28` - keep-out box, not a part (12012 mm3, centroid [-5.5, 0.0, 24.4]); `Surface 1` - open construction surface, not a solid (288 unpaired edges).
Ring, fin and flare-stay parts: none are in this STL export. The ring items that do exist elsewhere and are left out are `Film` 1.31 g, `Gussets` 0.69 g, `Root band` 0.17 g and `Elastic stays with ends` 0.20 g (rows of `mass_estimate.csv`, total 2.37 g) and the 12 `Flare stay` lines that `AstrosV5Route.fs` `braceV5` draws when `stays` is true. V6 must have `stays` off.

## B. Export is not exactly V6 (check before final mass table)

- Drum: the routing export has the older `SG90 - Common shaft` (715.6 mm3, z 4.2 to 9.8). `Astros V5 drive check.zip` has 733.9 mm3, centroid z 6.66; `Astros V5 shaft check.zip` has 536.4 mm3, centroid z 6.97. Which is the printed V6 shaft was not established. Spread 536 to 734 mm3 = 0.68 to 0.93 g in PETG (calculated).
- Cradle is identical (2670.8 mm3) in all three zips. Horn insert 181.9 mm3 is named `fit sample`; the brief calls for a captive horn with paired 2.4 mm dogs.
- The export lacks the cross keeper hardware that `AstrosV5Route.fs` builds. Volumes from `mass.py` lines (labelled there "Onshape fixture, nominal material assumption"), per station, x3: Capture 53.15 mm3 (1.24; replaces the 30.6 mm3 `Pin capture` in the STL), Scalloped seat 6.19 (7.85; STL `Pin seat` is 6.53), Bushing 1.93 (8.5), Keeper 8.95 (7.85), Spring 0.325 (7.85). Cable saddle 335.85 mm3 x1 (1.24). Together about 1.0 g (calculated: 0.61 g keeper items + 0.42 g saddle).
- `Lock plunger 0n` and `Pin capture 0n` belong to the lock job; support/cradle belongs to the support job. Their final values are **not known** here.

## C. Team workbook `CanSat 26-27 - Astros_v10.xlsx`, sheet Budget (sourced; columns F cost GBP, G actual, H mass g; masses are the team estimates, not weighed)

| Row | Item (B / C) | Status E | F £ | H g | Supply / rating text |
|---|---|---|---:|---:|---|
| 2 | Feather RP2040 (ADA4884) | Purchased | 11.50 | 5 |  |
| 3 | Adalogger FeatherWing RTC+SD (ADA2922) | Purchased | 8.40 | 5 |  |
| 4 | BME280 (ADA2652) | Purchased | 14.40 | 2 |  |
| 5 | Mini GPS PA1010D (ADA4415) | Purchased | 28.80 | 9 | built-in patch antenna |
| 6 | RFM95W LoRa (ADA3072) | Purchased | 19.20 | 6 |  |
| 7 | 1200 mAh 3.7 V LiPo JST-PH (105188) | Purchased | 8.00 | 23 | I7: 1S, 23 g |
| 8 | 2x Qwiic cables 100 mm | Purchased | 2.00 | 2 |  |
| 9 | Batch 1 shipping | Purchased | 7.70 | 0 |  |
| 10 | SCD-40 CO2 | To Buy | 42.00 | 3 |  |
| 11 | SGP30 (M5Stack) | To Buy | 10.40 | 4 |  |
| 12 | IMU LSM6DSOX / MPU-6050 | To Buy | 9.00 | 3 |  |
| 13 | TowerPro SG92R servo | To Buy | 4.00 | 9 | I13: carbon fibre gears, 2.5 kg/cm, 9 g |
| 14 | bq25185 charger + 5 V boost | To Buy | 8.10 | 5 | I14: 5 V 1 A regulated boost |
| 15 | Qwiic hub 5 port | To Buy | 2.90 | 3 |  |
| 16 | Qwiic 50 mm cable + joiners | To Buy | 3.50 | 4 |  |
| 17 | SMT test hook cable | To Buy | 3.50 | 2 | bench debugging |
| 18 | Half-size breadboard | To Buy | 3.00 | 0 | not flown |
| 19 | Pi Hut shipping | To Buy | 3.99 | 0 |  |
| 20 | MicroSD 16/32 GB | To Buy | 5.99 | 1 |  |
| 21 | Carbon fibre wrap tape | To Buy | 7.99 | 15 | I21: reinforces PLA shell |
| 22 | 20x neodymium 18x3 magnets (lid) | To Buy | 7.99 | 23 | I22: 4 flown, about 5.7 g each |
| 23 | 868 MHz antenna + pigtail | To Buy | 8.00 | 6 |  |
| 24 | Master switch, JST leads, RF copper tape | To Buy | 8.00 | 10 | I24: Rule 7 external kill switch |
| 25 | Flight PCB / proto wing | To Buy | 12.00 | 10 |  |
| 26 | 3D-printed PLA shell and lids | To Buy | 10.00 | 55 | old shell |
| 27 | Aluminium 6061 core + double spine | To Buy | 14.00 | 40 | I27: heat sink + 50 N parachute anchor |
| 28 | Acrylic mounting plates | To Buy | 5.00 | 12 |  |
| 29 | Parachute + 50 N shroud lines | To Buy | 16.00 | 25 | I29: target 10-15 m/s |
| 30 | CanSat basic boxed kit | To Buy | 50.00 | 0 | counted in £400 per Rule 13 |
| 31 | Trim ballast and spares | To Buy | 10.00 | 35 | I31 |
| 32 | WIX website domain | To Buy | 4.00 | 0 | not flight hardware |

- Totals: F33 = 349.36 (SUM F2:F32), G33 = 100.00 spent (Batch 1), H33 = 317 g. F35 = 400-F33 = 50.64. F36 = 249.36 still to buy. H37 = 33 g to 350. `Sponsorships!D9:E9`: Stratola 100 pledged and received.
- E40 reads 345.36, not F33, because the category SUMIFs stop at row 31 (leaves out row 32, £4). Measured from the formulas.
- No parts in the budget for V6 drive: cord, nylon links, hinge pins, lock pins, keeper springs, drum magnets/plugs, PETG/PA6-GF/TPU filament, inserts or screws.
- `Overall CanSat!B6` names a single SG92R. B7 lists the flight avionics (Feather RP2040, 1200 mAh). B16 = 317 g.

## D. Other team files (sourced)

- `CanSat - Parts.docx` P0-P12 is a shopping-link list only, no prices or masses. P4 "TowerPro Servo Motor - SG92R Micro - The Pi Hut"; P12 "Adafruit bq25185 USB/DC/Solar Charger with 5V Boost Board"; P1 18x3 magnets; P11 a TPS65131 split boost converter (not in budget).
- `Astros – CanSat Notes Electricals.docx`: P9 radio "£10 and £50"; P11 "esp32"; P21 asks for current draw per hour (not answered); P23 3.3 V. Contains no battery, parachute or current figures.
- `CanSat PDT Planning.docx` Table 2 and P231-P236, P353-P354: 880 mA at 5 V average, peaks 1.2 A, 4300 mAh needed, 4000 mAh LiPo about 60 g. This is for an **older** design (ESP32 + 3 cameras) and does not match the workbook avionics. No current budget for the RP2040 stack and no servo current was found in the team files searched.
- `Cansat Requirements_2026-7.docx`: P2 115 x 66 mm; P4 300-350 g; P6 battery, on for 3 h; P7 battery accessible; P9 recovery system; P10 parachute connection up to 50 N and tested; P11 descent 10-15 m/s; P12 20 g launch; P14 £400, ground equipment excluded.
- `PDR_Astros.docx` Table 0 risk 2: servo plus LoRa peaks could overload the 5 V boost. Risk 4: "peaking at 24 N" (PLA-era design).
- `Astros - Base shape study/buildability.md`: vehicle 283.2 g from `mass.py`, "about 16.8 g" to add.

## E. Existing roll-up (calculated, from `Astros - SG90 recovery/mass.py` and `mass_estimate.csv`)

- Total 283.24 g including ring parts; 280.87 g with the 2.37 g ring rows removed.
- It includes: STL solids at PLA 1.24; SG90 9.0 g nominal; lead/strain relief 3 g (allowance); lid retention, horn screw, cartridge mounting, adhesives 6 g (allowance); fold bias, tape seams, tabs, release restraint 4 g (allowance, partly ring-related); **178 g "other flight equipment"**.
- 178 g = H33 317 minus H13 9, H17 2, H21 15, H22 23, H26 55, H31 35 (`Astros - Shell and landing legs.md` line 104; arithmetic checked). So it includes battery 23, parachute 25, core 40, plates 12, switch 10, PCB 10 and the avionics. No ballast, no tape, no lid magnets.
- Parachute lid attachment and lid retention hardware for V6 are not defined in any file read.

## F. Material densities found in team files

- `CanSat PDT Planning`/PDR material table: PLA about 1.3, PETG 1.27, acrylic 1.18, carbon fibre 1.6; aluminium is written "27g/cm*3", which should be 2.7.
- TPU 85A 1.19 g/cm3 (NinjaFlex TDS, cited in `Astros - Shell and landing legs.md` line 39). PA6-GF: no team figure.
