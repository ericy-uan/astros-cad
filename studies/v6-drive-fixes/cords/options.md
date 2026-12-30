# Cords, weak links and length setting: options and data (V6, no brake ring)

No design is picked here. Nothing is bench tested. Tags: [G] from geometry in the .fs files, [S] sourced (link), [C] calculated here, [A] assumed, [F] from the project's v6_no_ring.txt (itself calculated).

## 0. Requirements carried in
- Peak normal cord force 3.84 N adverse; break target 5.0-6.5 N with knots (model accepts 4.5-8 N). [F]
- Link stiffness 4-8 N/mm. Bare stiff cord sees 10.2 N in normal opening. [F]
- Cord length match 0.08 mm. 12.2 deg of leg per mm of cord. [F]
- Cord travel 11.07 mm, taut servo angle 84.6 deg, limit in the .fs 120 deg. [G]

## 1. Geometry: where a link can sit (affects every concept)
| Segment | Length | What passes |
|---|---|---|
| Buried lead in drum, anchor R4 to rim | 6.15 mm [C] | Turns with drum, never meets fairlead |
| Free run, drum tangent to fairlead | 15.76 mm [G/C] | Winds onto drum, moves 11.07 mm |
| Wrap on fairlead post R1.25 | 25 deg [G] | |
| Run, fairlead to hub | 9.93 mm [C] | Moves 11.07 mm toward fairlead |
| Hub wrap R4.7 x 135 deg | 11.07 mm [G] | Unwraps |

- A link in the free run that touches neither drum nor fairlead must be shorter than 15.76 - 11.07 = **4.69 mm, including both knots and stretch**. [C] A 4.8-7 mm link does not fit there.
- A link in the fairlead-to-hub run cannot stay clear: 9.93 is less than 11.07. [C]
- So a link must (a) be allowed to run onto the drum or over the fairlead, (b) sit in the 6.15 mm drum lead, or (c) sit in the leg arm beyond the hub.
- Knot clearance [G]: fairlead groove is 1.4 mm high (Z5.1-6.5). Drum groove is 1.0 mm wide with a 0.5 mm lip beyond cord centre. A knot in 0.1 mm line is about 0.3 mm [A] and should pass. A knot or crimp over about 0.9 mm would ride on the drum lips [A].
- All three cords share one drum groove at Z5.8, so a loose broken end can meet a neighbour's wrap. [G]

## 2. Material data

### Nylon tippet (small spools, fly fishing)
| Item | Diameter | Rated break | Source |
|---|---|---|---|
| Rio Powerflex 8X | 0.076 mm | 1.5 lb = 6.7 N | [S](https://www.rioproducts.com/products/powerflex-tippet) |
| Rio Powerflex 7X | 0.102 mm | 2.4 lb = 10.7 N | [S](https://farbank.com/products/rio-powerflex-tippet) |
| Price, 30 yd spool | | about GBP 5.49 (seen as low as 2.75) | [S](https://flytyingcompany.co.uk/rio-powerflex-tippet.html), [S](https://fishingmegastore.com/tippet-material/rio-powerflex-tippet-material-30yd-spool~1064.html) |

These ratings and diameters come from search summaries of retail and maker pages. Rated break divided by nominal area gives 1.3-1.5 GPa, high for nylon, so real diameters may be larger than the label. [C] Measure both.

- Elongation at break: nylon 25-35%, fluorocarbon 23-30% (maker blog, not a test report) [S](https://www.varivas.fishing/how-to-select-fishing-line/). Shimadzu measured nylon line stretching about 36-41 mm on 200 mm (18-21%, my division) [S](https://shimadzu.com/an/industries/chemicals/textile/strength-testing-of-various-fi/index.html).
- Young's modulus for tippet: **no trustworthy number found.**
- Knots: angler tests give 82-96% retained for good terminal knots [S](https://www.popsci.com/story/diy/tie-the-strongest-fishing-knots/). Overhand (wind) knot about 50-60% [A], not sourced.
- Wet: nylon rope loses about 10-20% (rope data, not tippet; search summary of [S](https://www.wilhelmsen.com/ships-service/ropes/water-absorption-in-nylon-tails/)). Game and Fish notes monofilament absorbs water and swells [S](https://www.gameandfishmag.com/editorial/which-fishing-line-is-right-for-you/363897).
- Creep: no percent-against-time data found for nylon monofilament. Rope creep grows with the log of time [S](https://www.sintef.no/globalassets/project/eera-deepwind-2022/posters/installation_t-a-nygaard.pdf).
- Length with temperature: PA6 70-100e-6 /K (moulded/stock, not drawn fibre) [S](https://www.apsoparts.com/media/downloads/asset//std.lang.all/0_/en/PA6_00_003_00_EN.pdf). At 80e-6 and 20 K: 5 mm link moves 0.008 mm; a whole 45.7 mm nylon cord moves 0.073 mm, nearly the whole tolerance. [C]
- Length with humidity: **no trustworthy axial swelling figure found.** If it were 1% [A], a 5 mm link moves 0.05 mm and a whole nylon cord 0.46 mm. Test this.

### Link estimates, secant stiffness k = F_break / (elongation x free length) [C on A: linear to break]
| Line, free length | 25% elongation | 35% | Break, knot 60-90% | Same, wet -15% |
|---|---|---|---|---|
| 8X, 5 mm | 5.3 N/mm | 3.8 | 4.0-6.0 N | 3.4-5.1 N |
| 8X, 6.15 mm | 4.3 | 3.1 | 4.0-6.0 | 3.4-5.1 |
| 7X, 5 mm | 8.5 | 6.1 | 6.4-9.6 | 5.4-8.2 |
| 7X, 6.15 mm | 6.9 | 5.0 | 6.4-9.6 | 5.4-8.2 |

- 8X: stiffness suits, but the low wet/knot end (3.4 N) is **below** the 3.84 N normal peak.
- 7X: needs a deliberately weak knot (overhand, 50-60% gives 5.3-6.4 N dry [C on A]).
- Real nylon curves are not straight and stiffen or soften with rate and pre-stretch. Pull-test 10 knotted samples, dry and wet.

### Travel check [C]
Servo angle = (11.07 + F/k) / 7.5 rad.
| k N/mm | stretch at 2.2 N (about end load) | servo | stretch at 3.84 N | servo |
|---|---|---|---|---|
| 1 | 2.20 | 101 deg | 3.84 | 114 deg |
| 2 | 1.10 | 93 | 1.92 | 99 |
| 4 | 0.55 | 89 | 0.96 | 92 |
| 6 | 0.37 | 87 | 0.64 | 90 |
| 8 | 0.28 | 87 | 0.48 | 88 |

All are inside 120 deg. A jammed leg's link at 6.5 N and 4 N/mm needs 1.6 mm extra (12.5 deg) before it breaks. [C] A jam in roughly the last 10 deg does not break it; the other legs still get home. [F]

### Cord between drum and hub
| Option | Data | Notes |
|---|---|---|
| UHMWPE braid 0.3 mm | Model uses 33 N/mm [F]. 100 m class about GBP 16 (Spiderwire 0.30, 110 m, PriceSpy figure from a search summary, exact page not confirmed) | Knots can cut HMPE to 40-50% and slip (rope data) [S](https://www.ussailing.org/wp-content/uploads/2018/01/Dyneema-Spectra-Lifeline-Revision-Jan-2014.pdf). Still far above 8 N |
| UHMWPE creep | SK75 rope about 0.1% per month at 20% of break [S](https://www.samsonrope.com/docs/default-source/technical-bulletins/tb_understanding-creep_mar2012_web.pdf) | 8 N is a small fraction of break, so negligible [A] |
| Thin fluorocarbon as link | 0.104 mm, 2 lb (Seaguar Grand Max, FishUSA table) [S](https://www.fishusa.com/Seaguar-JDM-Grand-Max/) | Less water uptake than nylon [A], no number found. Reported to take a permanent set [S](https://www.epicflyrods.com/blogs/news/15472069-cutting-through-the-bullshit-the-mono-vs-fluoro-debate) |

## 3. Weak-link concepts

| Concept | Parts, cost | Force / stiffness | For | Against / unknown | Broken end |
|---|---|---|---|---|---|
| A. Short mono link in the drum lead (6.15 mm), braid onward | 1 spool, about GBP 5 | table above | Never meets fairlead; drum-end anchor already exists | Knot at rim winds on drum; drum port radius is 0.6, lead shape may need a slot; some stretch shares into wrapped cord | About 40 mm of loose braid left on the leg side, lying near the shared groove: needs a catch or check |
| B. Short mono link in free run, knot allowed onto drum | same | same | Easy to inspect and replace | Link partly wraps as it winds, so stiffness changes; only 4.69 mm if it must not | Two shorter tails |
| C. Mono link in a channel up the leg arm, beyond the hub | same; printed channel | 20 mm of 7X: about 2.1 N/mm at 25% [C]; 30 mm: 1.4 | Long link, easy to tie, away from drum | Too soft for the 4-8 target unless thicker line with a weak knot; arm is only 6 x 5 mm; hub holes change. Hub belongs to "cords", leg clearance near slot to "stow" | Long drum-side cord winds through fairlead and hub exit: snag risk |
| D. Whole cord in nylon mono, no separate link | 1 spool | 0.102 mm x 45.7 mm: about 0.9 N/mm at 25%, breaks as per knots [C] | Fewest joints | Too soft (servo near 120 deg), humidity and temperature move the whole length past 0.08 mm | Long tails |
| E. Preloaded extension spring per cord, nothing breaks | RS PRO 751-663: 4 mm OD x 27.2 free, 0.36 wire, 4.26 N initial, 0.06 N/mm, max 95.7 mm [S](https://docs.rs-online.com/a2b5/0900766b8150d848.pdf); price not found, sold in packs [S](https://uk.rs-online.com/web/p/extension-springs/0751663) | Jam: 4.26 + 0.06 x 11.07 = 4.9 N [C]. Torque about 58 + 37 = 95 N mm against clone 103 [C, rough] | Resets itself, testable every time, no creep tuning, no broken end | 27 mm long and 4 mm OD: only the arm could take it, walls about 0.5 mm, **fit not shown, may be impossible**. Only 1.11x over 3.84 N; initial tension tolerance unknown. Rigid below 4.26 N, so length errors raise force to about that value. Stainless 821-396 is 3.55 N, too low |
| F. Small stiff extension spring as anchor spring plus separate link | RS stainless 26.4 x 3.5: 13.1 N initial, 0.75 N/mm [S](https://uk.rs-online.com/web/p/extension-springs/0821469) | Initial tension above link force: does nothing | - | Listed only to rule it out. Project's compression spring (0.40 wire, OD 2.4, 7.7 N/mm) [F] is another route but adds parts; no stock part checked |
| G. Magnet breakaway | 3x2 N42 0.27 kg = 2.6 N, 3x3 2.8 N [S](https://www.first4magnets.com/product/3mm-dia-x-2mm-thick-n42-neodymium-magnet-027kg-pull-19458) | Too weak at 3 mm; larger not checked | Resettable | No compliance, shock sensitive at 20 g, may disturb the lock-pin magnet |
| H. Sewing thread, or printed notched tab (PA6/TPU) | pennies | **No trustworthy break data found** | Cheap | Printed tabs vary with layer and moisture [A]; thread stretch unknown |

Jam side load on the shaft scales with link break force: 4.4 N at 5.0 N, 5.9 N at 6.5 N [F]; about 7.3 N at 8 N [C, pro rata].

## 4. Setting length to 0.08 mm
| Method | Resolution | Parts | Notes |
|---|---|---|---|
| 1. Set on the assembled can under equal weights, then glue | Depends on friction, not tested | 3 equal weights (about 50-100 g), ring to hold legs folded, CA glue | Equal tension on every cord; no added parts; not re-adjustable |
| 2. Same, but trap the tail with a small screw or wedge | same | M2 screw or printed wedge per cord | Re-adjustable. Clamp the braid, not the mono. Price not searched |
| 3. Screw adjuster (M2, 0.4 mm pitch) | 1/8 turn = 0.05 mm [C] | screw and insert per cord | Fine and repeatable; space in hub/arm not shown |
| 4. Eccentric or slotted fairlead | about 0.43 mm cord per mm of sideways post movement [C, 25 deg bend] | turns a printed post into a part | Fine adjustment; disturbs verified cord path |
| 5. Pre-tied cords on a two-peg board | knot placement about +-0.5 mm [A] | printed jig | Not good enough alone; useful to make blanks |

Knots bed in under first load by more than 0.08 mm [A], so proof-load each tied cord (about 3 N, below link break) **before** final setting.

Tolerance relief to check: because legs rest on integral stops and the link stretches, a little servo over-travel brings all three home even with mismatch; the v6 model already shows all home with one cord 0.08 mm out (command 87.2 against 84.6 taut) [F]. The 0.08 mm limit comes from the lock window, so confirm with the lock owner.

FDM: do not rely on printed holes or peg positions to 0.08 mm; typical +-0.1-0.2 mm [A].

## 5. Generic assembly and jig (works with methods 1-3; not a chosen design)
1. Cut braid blanks. Tie the link or spring on using the peg board. Proof-load to about 3 N for 1 minute.
2. Anchor the drum ends. Thread through fairlead and hub.
3. Fit the servo horn and drive the servo to the stow command plus the chosen slack. Do not move the shaft by hand.
4. Put the printed ring over the can to hold all three legs folded.
5. Turn the can so each tail can hang over a smooth edge with its weight (weights on all three together).
6. Tap the can, wait, glue or clamp each tail. Trim to under 2 mm [A].
7. Check: drive slowly to open and note the command at which each leg first touches its stop. 1 deg of leg is about 0.08 mm. All three within 1 deg [C].
8. Stow with cords slack and unloaded so the nylon does not creep in storage (detents hold the legs).

Snag control when slack [A]: stowed slack of 0.55 mm [G] is small, but check by shaking with the shell off that braid cannot leave the 1.0 mm drum groove or drop below the fairlead foot. A drum skirt or cover would be in "cords" space only above radius 2.5.

## 6. Tests needed before choosing
1. Force-extension of 10 knotted link samples (7X and 8X), dry, wet 2 h, and at 0 C and 40 C. A kitchen scale and ruler or a luggage scale with a screw stage will do.
2. Length change of a 5 mm and a 45 mm mono sample, dry against wet.
3. Jam test on one assembled station: link breaks, others reach stop, where the loose end goes.
4. 20 g / drop test with stowed cords.
5. Measure real line diameters.
