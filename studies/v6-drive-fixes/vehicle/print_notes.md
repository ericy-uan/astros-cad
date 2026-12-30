# V6 print notes

For a 0.4 mm nozzle. Settings are starting points **[A]**, not tested by us. Use the maker's temperatures. Lengths in mm.

## 1. Do this first: the arm gap coupon

The arm is 6.0 wide and its fork is 6.6 wide, so there is **0.30 each side** in CAD. Printing errors eat this gap:

| Case | Gap left each side (calculated) |
|---|---:|
| Perfect print | 0.30 |
| Arm 0.10 fat, slot 0.10 tight | 0.20 |
| Arm 0.20 fat, slot 0.30 tight | 0.05, it will rub or stick |
| Arm 0.10 thin, slot 0.10 wide | 0.40 |

A [printing guide](https://www.snapmaker.com/blog/3d-printing-tolerances) suggests 0.3 to 0.5 for moving parts, so 0.30 is at the tight end.

**Files:** `coupon_fork.stl` and `coupon_arm.stl`, made by `make_coupons.py`. The fork has six slots. The **taller end cheek marks the tightest slot**.

| Slot from the tall end | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Slot width | 6.4 | 6.5 | 6.6 | 6.7 | 6.8 | 7.0 |
| Gap each side | 0.20 | 0.25 | **0.30** | 0.35 | 0.40 | 0.50 |

1. Print the fork as it stands, and the arm flat. No supports. Use the same PETG, printer and settings as the flight parts. If the slicer shows separate pieces, merge them.
2. Let them cool. Measure the arm in three places and each slot with feeler gauges.
3. Run a 2.0 drill through the fork holes by hand, and 2.1 through the arm. Fit a 2.0 steel pin.
4. Try each slot. Hold the fork in the air, lift the arm level and let go. It must drop until it meets the base (about 30 degrees), ten times out of ten.
5. Dust with fine sand, tap clean and try again.
6. Print a second set another day. Use the worse result.

| Smallest slot that swings freely | What to do |
|---|---|
| 0.20 | Keep 0.30 |
| 0.25 or 0.30 | Ask for 0.40 in CAD, then test again |
| 0.35 or more | Fix the printer first: flow, first layer, slot size setting |

Do not go past 0.40 without checking the CAD. The shell slot is 6.8, so the arm has only 0.40 each side there.

**Record:** arm ____ slot 3 measured ____ smallest free slot ____ date ____

## 2. How to print each part

| Part | Material | Which way up | Notes |
|---|---|---|---|
| Shell with floor | PETG | Floor on the bed, upright | 1.8 wall = 4 lines of 0.45. Layers 0.2. Seam away from slots and hinge holes. Small brim, trimmed off. Slot tops bridge 6.8 |
| Lid | PETG | Flat top on the bed | Try the fit in a 10 tall ring of shell first |
| Leg arms x3, plus 3 spares | PETG, or PA6-GF as the lock job asks: team to decide | Flat on the side, hinge hole pointing up | All solid. Layers run along the leg, which is its strong direction, and the holes come out round |
| Soles x3 | TPU 85A | Contact face on the bed | Slow, dry filament. Test the key in one arm first |
| Fairleads x3 | PETG | As drawn, foot on the bed | Tiny. Print several at once so each layer can cool |
| Servo cradle | PA6-GF | Base on the bed | SUPPORT job to confirm: ____ |
| Drum | PETG | ____ | Cords and support jobs to decide |
| Catch parts | ____ | ____ | CATCH job |
| Lock parts | ____ | ____ | LOCK job |

Printed PETG is weaker between layers. One maker lists [34 MPa along and 23 MPa across](https://botland.com.pl/img/art/inne/25540_karta_produktu.pdf). So avoid bending thin upright pieces, and do not use sparse infill in legs or hinges.

## 3. Fits

| Joint | Do this |
|---|---|
| Hinge pin Ø2.0 in the shell | Drill 2.0 in the fork, light push fit. The independent review found the pin cannot be fitted as drawn: it needs a Ø2.1 hole through the wall on the +Y side at X28, Z10.5, plugged afterwards. Put it in CAD |
| Hinge pin Ø2.0 in the arm | Drill 2.1, must spin freely. This adds 0.05 of play, so tell the LOCK job |
| Hinge pin shape | The V5 pin is thinned to about Ø1.1 in the middle for old springs. V6 has no springs, so a plain Ø2.0 pin is stronger. Check it in CAD |
| Catch, lock and cord holes | Their jobs' files are still changing. Read them just before you print |
| Lock pin holes | Drill or ream, do not trust the print. Size from the LOCK job: ____ |
| Servo slot | Measure your servo first. SUPPORT job: ____ |
| Strip holes in the spine | Ø3.2 for M3, at least 6 from any edge, 15 apart, both at Z42 or higher |

- Turn small drills by hand. A power drill melts PETG and pulls the hole off line.
- First-layer squash makes the bottom edge fat. Use the slicer's "elephant foot" setting (start at 0.15) or scrape the edge.

## 4. Size limits

- The folded V5 model measures **65.8 across**. The limit is 66.0, so there is only 0.1 each side. A small blob can fail it.
- Make a ring with a **66.0 hole**, check it with calipers, and pass the finished can through it with the cords fitted.
- The can is 111 tall. The limit is 115.

## 5. Materials

- **PETG:** dry it if it strings. Do not leave the can in a hot car.
- **PA6-GF:** dry it before printing and store it sealed. Damp nylon is much weaker and bends more. It needs a hardened steel nozzle, because glass fibre wears out brass. Sand it **wet**, wearing a mask and gloves.
- **TPU 85A:** dry, slow, short feed path.
- **Weigh every part** and type the mass into `mass_v6.py`. Shell expected about 55 g (51 to 59). Much lighter means there are gaps inside.
- Print one full shell as a practice before the flight one.
