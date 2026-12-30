# V5 airbrake: material FEA (29 December 2026)

Question: what should each part of the fold-out ring be made of?
This is **static FEA of the ribs and of the open ring**. It does not simulate the unfolding, and nothing here has been tested on hardware.

![Solved shapes](shapes.png)

## Suggested set

| Part | Now | Suggested | Why |
|---|---|---|---|
| Six spring ribs | 0.08 x 6 mm 301 steel, 100° preform | 0.25 x 6 mm glass-epoxy moulded to 90° | 2.5x the opening torque at start (10.0 against 4.0 N·mm), safety 1.8 against 1.2 |
| Ribs, easier to make | | 0.10 x 6 mm blue tempered spring steel, 90° | 7.4 N·mm, safety 1.46. Opens against full pressure at 12.5 m/s, not at 15 m/s. Rusts |
| Pleated panels | 50 µm PET | 23 µm PET (50 µm also works) | About 1/8 of the crease stiffness, thinner pack. Film stress averages 16 MPa or less in the worst region, local peaks about 23 MPa, against roughly 100 MPa for PET at 5% stretch |
| Six fins | 100 µm PET | 50 µm PET, not a stretchy film | Fins set the open angle, so they must not stretch. Halving them makes room for the strip |
| Fin lines | nothing | **new:** 0.08 x 6 mm steel (or 0.10 mm glass-epoxy) straight strip, hinged at the root | See below |
| Twelve stays | unspecified elastic | natural latex thread, about 0.72 mm free diameter, 21.4 mm free length, stretched to 4x its length when open | 0.8 N, 44% of break stretch, thins to 0.33 mm when packed (the packing map allows 0.40 mm). A 3x thread would pack to 0.45 mm, too thick |

The stays pull inwards on the fin lines, so those lines are squeezed lengthways. If the film and fin there carry no compression, the lip falls in to about R54 and the ring keeps only 51-54% of its drawn area. With a stiff strip it stays at R80 and 77-87%.

Stronger ribs are a trade: they open harder and hold more area at peak load (68% against 55% for the drawn steel ribs with strips), but they pull the lip further between the fins at nominal load (78% against 87%).

## Rejected
- **301 steel 0.10 mm or thicker:** past yield when packed (safety 0.96).
- **Pultruded carbon 0.5 mm, printed PETG, PET strip 0.25 mm or thicker:** overstressed when packed, some are also too thick. PET 0.19 mm survives but is weak.
- **Beryllium copper 0.10 mm:** works (5.2 N·mm, safety 1.44) but weaker than blue steel at the same thickness.
- **Nitinol 0.20 mm:** works (9.9 N·mm) but needs heat setting.
- **Spring ribs on the fin lines (one strip doing both jobs):** steel and copper buckle past yield at the bend. Glass-epoxy survives but packs to R33.12, outside Ø66.
- **Stays moved to the rib tips:** the ribs get dragged past the open angle.
- **Nylon, LDPE or TPU fins:** the ring gets pulled over. These runs did not converge, so treat this as a warning, not a number. Nylon panels with PET fins did converge (82% area).

## Limits
- **Validation:** beam within 0.04% of theory. Inflated membrane within 0.6%, 0.14% on the finer mesh. Force against energy slope within 1e-6 %.
- **Mesh:** one layout converged on both meshes (PET 50, steel ribs, fin strips: 87.0% and 86.4%). Fine-mesh runs of the suggested ribs (at 80°) did not converge, so open area is quoted as a range.
- **Film is treated as unable to carry compression.** A real creased fin joint has some stiffness, so the drawn layout may do better than 54%. A mock-up will show it.
- **Peak load** (15 m/s with a factor of 2, 2.9x nominal) leaves about 60-70% area with the stronger ribs. The panels bulge upwards between the fins.
- **Packing:** the suggested set reaches R32.95 with normal creases, but R33.12 if creases are springy, which breaks the Ø66 limit. The drawn design has the same problem (R33.25). Uses the stacking map from `../Astros - SG90 recovery/ring-extension/packing.py`, read only.
- **Assumed values:** glass-epoxy (20 GPa, 400 MPa), blue steel yield (85% of 1700 MPa tensile), nylon stiffness, LDPE, TPU, crease stiffness, stress loss in storage. Check them against the supplier's sheet.
- **Not covered:** friction, film inertia, unsteady air, tilt, fatigue. Stronger ribs also push about 2.5x harder on the cord and release pin, which need rechecking.

## Files
`fea.py` solvers, `validate.py` checks, `study.py` and `preform.py` sweeps, `picture.py` image. `ribs.csv`, `stays.csv`, `films_folding.csv`, `packing.csv`, `cone.csv`, `strips.csv`, `films.csv`, `mixed.csv`, `preform_sweep.csv` results. `mesh.csv`, `final.csv`, `preform_fine*.csv` are the fine-mesh runs. **Ignore any row where `ok` is False.**

## Property sources
- 301 full hard, 965 MPa yield, 193 GPa: https://www.upmet.com/sites/default/files/products/datasheet/301-fh-datasheet.pdf
- 1.1274 / C100S strip, 1700-1950 MPa tensile: https://nederland.bossard.com/files/JevekaMerken/HS/nl/Material_information_HS.pdf
- C17200, 965-1205 MPa yield, 125-130 GPa: https://azom.com/article.aspx?ArticleID=6326
- Nitinol modulus range 41-75 GPa: https://confluentmedical.com/wp-content/uploads/2026/06/Material-Data-Sheet-Superelastic-2026-V6.pdf and lower plateau 138 MPa: https://fwmetals.com/materials/nitinol/superelastic-nitinol
- Pultruded carbon strip: https://media.easycomposites.eu/datasheets/EC-TDS-Carbon-Fibre-Pultrusions.pdf
- PET film: https://www.sushengpolymer.com/media/pdf/aU6pI0_Mylar-A-92-guage-.pdf
- Kapton HN: https://www.electro-wind.com/web-files/DuPont/Literature/Kapton-summary-of-properties.pdf
- Silnylon thickness and strength: https://cdn.shopify.com/s/files/1/0261/6507/files/1.1_oz_Silnylon.pdf
- Natural latex: https://therubbercompany.com/wp-content/uploads/2024/03/RC0314-S-Latex-Rubber-Sheet-Grade-S-V2.pdf

Values were read from search summaries of these pages, not from the full documents.
