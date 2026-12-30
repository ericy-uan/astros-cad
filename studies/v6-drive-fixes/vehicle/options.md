> Early data, written before the choice was made. Where a number differs, `design.md`, `parts.md` and `bench_tests.md` are right.

# V6 (no ring): options and data for mass, parts, cost and bench tests

Options only. Nothing is chosen here and nothing has been bench tested. Tags: **[M]** measured from geometry (STL), **[T]** team file, **[S]** sourced (link), **[C]** calculated, **[A]** assumed.
Web prices are from search snippets on 29 Dec 2026. The Pi Hut, Cool Components pages returned "429 Too Many Requests", so check every price on the live page.

## 1. Mass

### 1.1 Starting points

| Basis | Grams | Tag |
|---|---:|---|
| `SG90 recovery/mass_estimate.csv` (V5, with ring) | 283.2 | [C] from [M] volumes, solid at 1.24 g/cm3 |
| Ring-only lines in it (film 1.31, gussets 0.69, band 0.17, stays 0.20, saddle 0.42, fold bias/tape allowance 4) | -6.8 | [C]; assigning saddle and allowance to the ring is [A] |
| **V6 on the same basis** | **276.5** | [C] |
| Same, if the 18x3 hatch magnets (23 g) and carbon wrap tape (15 g) in the workbook still fly | 314.5 | [T]+[C] |
| Workbook v10 mass column total | 317 | [T] |
| Workbook without its 35 g ballast line | 282 | [C] |

So V6 is about **24 g under 300 g**, not 17 g, on the `mass.py` basis. It is about 15 g over 300 g if the magnets and tape are kept. Which of those fly is the biggest open question.

The "Other flight equipment 178 g" line is reproduced exactly [C]: Feather 5, Adalogger 5, BME280 2, GPS 9, radio 6, battery 23, cables 2, SCD-40 3, SGP30 4, IMU 3, boost 5, hub 3, cables 4, SD 1, antenna 6, switch 10, PCB 10, aluminium core 40, acrylic plates 12, parachute 25. It is workbook estimates, not weighed parts. The 40 g core and 12 g plates are not in any CAD I saw, so whether they exist and fit above the servo is unverified.

### 1.2 Printed parts from the V5 STL export

| Part | Volume mm3 [M] | Solid g at 1.24 [C] | CoG z mm [M] |
|---|---:|---:|---:|
| Unibody | 44905 | 55.7 | 45.3 |
| Access lid | 11105 | 13.8 | 109.0 |
| Cradle | 2671 | 3.3 | 14.0 |
| Arm (each) | 1192 | 1.48 | 24 (stowed) |
| Common shaft | 716 | 0.89 | 6.7 |

Infill: unibody 2V/A = 2 x 44905 / 48148 = 1.9 mm mean wall [C]. With a 0.4 nozzle and 3 or more walls it prints nearly solid, so infill % matters little for the shell. The V5 export is not the V6 parts: new catch, lock, link and support parts are missing.

- Densities [A]: PETG 1.27, PA6-GF 1.1 to 1.25, TPU 85A about 1.2. I found no sourced density in search. Take them from the spool data sheet. Shell plus lid in PETG = 71.1 g, against 69.5 g at 1.24 [C].
- The workbook says a PLA shell [T]. The project brief says PETG, PA6-GF and TPU. This needs settling.

Lines to keep blank until the other jobs report:

- CATCH parts: ____ g
- LOCK parts: ____ g
- LINK parts: ____ g
- SUPPORT / floor pin parts: ____ g

### 1.3 Centre of gravity
Only the printed parts have a measured position. Battery, boards, core, plates and chute have no recorded z, so a whole-can CoG would be [A]. Earlier studies assume z = 55 [A] (`buildability.md`).
Measure it: balance the finished can on a ruler edge and record the height.
Formula: z = sum(m x z) / sum(m). Adding mass m at height zb moves it by m(zb - z)/(M + m). Example [C]: 24 g at z 5 on 276.5 g at z 55 gives -4.0 mm.

### 1.4 Ways to add 24 g (to 300) or about 45 g (to 320)

| Option | Gain | Price | Notes |
|---|---:|---|---|
| Steel washers or M8/M10 nuts, epoxied or bolted low | any | about £2 to £5 [A] | 45 g of steel = 5.7 cm3 [C]. Cheapest. Keep clear of the drum, cradle and pin cup |
| Stick-on steel wheel weights | 5 g steps | [£19.79 for 100 mixed 5/10 g](https://tyrebaydirect.com/product/100-strips-of-self-adhesive-balancing-weights-polished) [S] | Adhesive alone is doubtful at 20 g. Some types are zinc |
| Tungsten fishing putty | small trim | [about £7 to £13 per 20 to 25 g](https://kerrsangling.co.uk/esp-tungsten-putty-1758) [S] | Dense, mouldable, can creep or fall out |
| 2000 mAh LiPo in place of 1200 mAh | about +11 g (34 g [Adafruit 2011](https://adafruit.com/products/2011) against 23 g [T]) | [about £10](https://thepihut.com/products/2000mah-3-7v-lipo-battery) [S] | Useful mass and more runtime. Check that it fits. [Pi Hut lists 0.5C discharge](https://thepihut.com/products/2000mah-3-7v-lipo-battery), 1 A |
| Thicker floor, more walls | a few g | filament only | Useful strength |
| Bonded dish base ring, PETG 3.6 mm | +7.2 g [C] (`buildability.md`) | pennies | Uses the 115 mm height limit |

Do not use lead (the school rules require safe materials [T]).

## 2. Servo

Needed: at least 172 N mm measured at 4.2 V, with 0.29 to 0.39 N catches (`v6_no_ring.txt`). Adverse peak 86.5 N mm, so the 2x pass mark is 173.

| Servo | Catalogue torque | Scaled to 4.2 V [C, linear, A] | / 86.5 | Mass | Price | Changes |
|---|---|---:|---:|---|---|---|
| Weak clone SG90 | 1.2 kgf cm | 103 | 1.19 | 9 g | low | none, but fails 2x |
| Genuine TowerPro SG90 | [1.8 at 4.8 V](https://thepihut.com/products/towerpro-servo-motor-sg90-analog) | 154.5 | 1.79 | 9 g | [£4](https://thepihut.com/products/towerpro-servo-motor-sg90-analog) | none; below 172 on paper |
| TowerPro SG92R | [2.5 at 4.8 V](https://thepihut.com/products/servo-motor-sg92r-micro) | 214.5 | 2.48 | 9 g | [£4](https://thepihut.com/products/servo-motor-sg92r-micro) | check spline and horn fit, case height. Already in workbook |
| MG90S (metal) | [1.8 at 4.8 V](https://www.flyingtech.co.uk/product/mg90s-metal-gear-micro-servo-9g/) | 154.5 | 1.79 | [13.4 g](https://coolcomponents.co.uk/products/mg90s-analog-metal-gear-servo) (+4.4) | [£4.50 to £6](https://coolcomponents.co.uk/products/mg90s-analog-metal-gear-servo) | +4.4 g; spline differs maybe; no torque gain |
| TowerPro MG90D (metal) | [2.1 at 4.8 V](https://hobbyking.com/en_us/towerpro-mg90d-mini-digital-servo-2-4kg-0-08sec-13g.html) | 180 | 2.08 | 13 g | [£7 to £8.70](https://thepihut.com/products/towerpro-servo-motor-mg90d-metal-gear) | listed as 23T spline, so the captive horn must change. Margin is thin |
| TowerPro MG92B (metal) | [3.1 at 5 V](https://servodatabase.com/servo/towerpro/mg92b) | 255 | 2.9 | 13.8 g | not found | case may be taller than the cradle allows; sources disagree on spline |

- Spline: [SG92R listed as 20T, 4.8 mm, with a fake warning](https://servodatabase.com/servo/towerpro/sg92r). I found no trustworthy SG90 figure. Measure the real horn before printing the horn insert.
- Case: nominal 22.8 x 12.2 x 28.5 mm. It varies between sellers. Measure it against the 33 x 13 x 28 envelope and the cradle.
- Stall current: not specified by the maker. Reported values for SG90 run [360 mA measured](https://protosupplies.com/product/servo-motor-micro-sg90/) to [500 to 750 mA](https://www.yorku.ca/professor/drsmith/?p=4620); MG90S [about 700 mA](https://protosupplies.com/product/servo-motor-micro-mg90s/). Plan for 1 A [A] and measure.
- Supply: the [bq25185 + TPS61023 board gives 5 V, 1 A max](https://learn.adafruit.com/adafruit-bq25185-usb-dc-solar-charger-with-5v-boost-board?view=all) and warns it will stall if more than 200 mA is drawn at switch-on. A stalling servo shares that 1 A with the flight computer and radio. Options: servo on the 5 V boost with a 470 to 1000 uF capacitor [A]; servo straight off the LiPo (3.7 to 4.2 V, the torque model's case) with common ground and a capacitor; move the servo only after start-up.
- Torque at 5 V would be about 19% higher than at 4.2 V [C, A], and cord loads in a jam rise with it.
- Power [C]: 3 hours on 1200 mAh allows at most 400 mA average from the cell, less in practice. 0.75 A at 5 V draws about 1.2 A from a 3.7 V cell at 85% efficiency [A], for the 1 to 2 s of movement.

## 3. Bill of materials and budget

Workbook [T]: spent £100, planned total £349.36, headroom £50.64. Its category subtotals add to £345.36, £4 short (the website line). It includes the £50 kit, the £4 website and a ground-only breadboard. The school rule excludes ground support equipment [T], so ask whether test tools count.

V6 items not clearly budgeted (all [A] prices unless linked):

| Item | Qty, size | Price | Note |
|---|---|---|---|
| Braided UHMWPE cord, 0.3 mm | 1 spool | [£11 to £23](https://pricespy.co.uk/c/fishing-lines?offset=132), or school stock | Model uses 33 N/mm [A]. Check the strength on the label |
| Nylon monofilament, about 0.10 to 0.12 mm (LINK) | 1 spool | £3 to £8 | See 3.1 |
| Steel pin, 2.5 mm (floor pin), 1.5 mm (lock) | a few, or rod | £2 to £5 | |
| Hinge pins, keeper spring, catch parts | CATCH/LOCK line: ____ | ____ | owned by other jobs |
| Magnet and plug for the lock hub | LOCK line: ____ | ____ | |
| PETG, PA6-GF, TPU 85A filament | about 90 g used per can [C] | £3 to £8 share | workbook has £10 for PLA |
| Spare servo | 1 | £4 | |
| Heat-set inserts, screws, epoxy | set | £3 to £8 | |
| INA219 current sensor (test tool) | 1 | [£7.70 to £9.60](https://thepihut.com/products/voltage-current-sensor-ina219-breakout) | STEMMA QT version plugs into the Feather |
| Luggage scale, 50 kg | 1 | [£9 to £10](https://www.argos.co.uk/search/luggage-scale/) | coarse steps; fine for 50 N, not for catch force |
| Kitchen scale 1 g / pocket scale 0.1 g | borrow | £0 | price not searched |

Rough V6 addition: £20 to £40 without test tools [C from A]. That fits inside £50.64 but with little spare.

### 3.1 LINK material data (for the link owner; not a design)
- Nylon tensile modulus [2.6 to 3 GPa](https://www.goodfellow.com/usa/copolymer-nylon-6-66-filament-1000026242) [S]; elongation at break about [35% for a 0.5 mm nylon 6 monofilament](https://exhibitorsearch.messefrankfurt.com/images/original/document_downloads/10000008202601/512583/1769076580947_3582763668.pdf) [S, check which sheet; search attributed it to Shakespeare]. The torque model assumes 20%.
- k = EA/L for 0.10 mm at 5 mm free length: 4 to 6 N/mm using E 2.6 to 4 GPa [C]. Fine fishing line may differ.
- Diameter for 5.75 N at an assumed 700 MPa: about 0.10 mm [C, A]. Knots lower strength and change stiffness by an unknown amount. No trustworthy knot, creep or wet-strength number for this size was found.
- Nylon absorbs water and creeps, so make links from one spool, test on the day, and do not leave them tensioned in storage [A].

## 4. Bench test methods (options)

| Test | Simple method | Better method | Record | Pass mark |
|---|---|---|---|---|
| Stall torque at 4.2 V | Printed lever, arm pushes down on a kitchen scale; T = grams x 0.00981 x arm mm | Hang a water bottle and add water until it stops | N mm, 3 runs | at least 172 N mm (701 g at 25 mm) [C] |
| Current | Multimeter 10 A range in series | INA219 logged by the Feather ([3.2 A max](https://thepihut.com/products/adafruit-ina219-high-side-dc-current-sensor-breakout-26v-3-2a-max)); may miss short peaks | peak and moving mA, rail V | rail does not reset the Feather; peak below supply rating [A] |
| Supply for 4.2 V | freshly charged 1S LiPo, read the voltage | adjustable bench supply set to 4.2 V, 1 A limit (do not limit lower when measuring stall) | V under load | 4.2 +/- 0.1 |
| Hinge friction | tilt leg horizontal, hang thread loops at the pad | scale pulling slowly | grams to move, both ways | difference/2 recorded; no number set by the model; compare three legs |
| Catch force | pocket scale pushes leg at Z42 | thread and water cup | N, 10 releases per leg | 0.29 to 0.34 N (SG90) or to 0.39 N (SG92R) [from torque file] |
| Lock pin seating | open 20 times, try to fold by hand | add a feeler or phone video | seated count, fold force | 20/20 [A]; fold force: LOCK line ____ |
| Link break load | tie as built, hang bottle, add water slowly | 10 samples | N at break, spread | all within 5.0 to 6.5 N [torque file] |
| One-leg jam | clamp one leg with tape, run | repeat at 0, 45, 90 deg | which link broke, other angles | other two reach 135; limit: a jam in the last about 10 deg does not break the link |
| 20 g hold | load each mass with 19x its own weight extra, or 20x total (battery 23 g = 4.5 N, whole can 320 g = 63 N) [C] | swing can on a strong cord in a clear area: a = 4 x pi^2 x f^2 x r, 20 g at r 0.5 m is 3.2 rev/s. Hazardous, not recommended without a teacher | movement, cracks, catch release | nothing moves or breaks. A static load is not the same as launch shock |
| Drop | from 1 m, then higher, onto grass, parachute packed or fitted | timed descent from a supervised stairwell or window over a known height | m/s, damage, legs open | 10 to 15 m/s [T]; still works after |
| 50 N parachute attachment | hang 5.1 kg (5 L water plus about 100 g) from the lines [C], 30 s, feet clear | luggage scale reading held at 5.5 kg | load, stretch, damage | holds 50 N with no damage; suggest 60 N proof [A] |

Safety for all: glasses, short stalls (2 s or less, then rest), a box under hanging weights, no charging or crushing a damaged LiPo.

Descent sum for the parachute [C], rho 1.225, Cd 0.75 [A], 325 g, flat diameter: 10 m/s 0.30 m; 12 m/s 0.25 m; 15 m/s 0.20 m. Impact speed 10 m/s equals a 5.1 m drop with no drag.

## 5. Print tolerance and the 0.3 mm arm gap
- Third-party guides for a 0.4 nozzle give about [0.3 to 0.5 mm for moving fits](https://www.snapmaker.com/blog/3d-printing-tolerances) and [warn that first-layer squash can fuse gaps](https://www.sovol3d.com/blogs/news/fdm-3d-printing-tolerances-clearances-how-to-design-parts-that-fit). 0.3 mm is at the low end.
- Coupon: a short slice of shell wall with hinge and arm stub at gaps 0.20, 0.25, 0.30, 0.35, 0.40, 0.50 mm, same orientation, material and profile as the flight parts. Feeler gauges to measure. Record the smallest gap that swings freely under its own weight 10 times, then again after sand or grit and after a humid day [A].
- Orientation: shell upright, so the hoop direction is strong and layer joints carry axial loads. Arms flat on their side, so layers run along the arm.
- Strength [S]: [Bambu PETG HF XY 34, Z 23 MPa](https://botland.com.pl/img/art/inne/25540_karta_produktu.pdf); [PA6-GF XY 75, Z 27 MPa, dried and annealed](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/886/product_id/2694). Your prints will differ.
- Creep: PETG creeps under steady load and print direction matters ([2025 study](https://www.mdpi.com/2073-4360/17/15/2075)); I did not extract a number. Do not rely on a printed part holding a stored spring load for weeks. TPU 85A creep and strength: no trustworthy number found.
- Print PA6-GF dry.

## 6. Not found or unverified
- Sourced densities for the actual filaments; TPU 85A data; SG90 spline count; measured stall current for the actual servo; knot strength, creep and wet strength of fine nylon; prices for pins, nylon line, hardware and scales (marked [A]).
- Whether the V5 export matches current Onshape. I did not open Onshape.
- Real masses. Weigh every part and replace these tables.
