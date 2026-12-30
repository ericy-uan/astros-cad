# Astros simulation archive — 26 December 2026

**Newer studies, 30 December 2026:** [V6 base shapes](v6-base-shapes/README.md) · [V6 leg drive fixes](v6-drive-fixes/README.md) · [V6 leg drive review](v6-servo-drive/README.md) · [V5 fold-out ring, not passed](v5-ring/README.md) · [V5 SG90 routing](sg90-recovery) · [Main integration measurements](v6-main/checkpoints/README.md)

Start here: [browser overview](overview.html) (or read this Markdown index). The archive consolidates completed results and code from the recent Astros landing-gear task. [Original preliminary study](https://github.com/ericy-uan/astros-cad/tree/63261d7406e287869b6bf174dba2d2ab4a7b547d/studies). The V4 update uses measured changes in the Onshape export volumes and includes new assembly checks. The underlying native geometry remains in Onshape.

## Results at a glance

| Study / check | Archived outputs | Result / status |
|---|---|---|
| V3 geometric and mass arithmetic | [Script](../checks/actuation_v3.py), [CAD history](../README.md) | Provisional 320.13 g; arithmetic checks only. |
| Parameter sweep of passive base/fin/brake concepts | [171 rows](passive-base/candidates.csv), [model](passive-base/study.py) | 168 configurations plus 3 controls; flat-base proposal selected within model assumptions. Predicted 12.426 m/s versus 12.500 m/s baseline, not flight data. |
| Nominal geometry and slot sweep | [541 rows](passive-base/sweep.csv), [geometry diagram](passive-base/geometry.svg) | Earlier 21-part input with simplified later hardware bounds; clearance study, not actual V4 assembly collision result. |
| Descent response | [363 rows](passive-base/response.csv) | Three six-second model traces; baseline and mass/exposure scenarios. |
| Aerodynamic sensitivity | [45 rows](passive-base/sensitivity.csv) | Uncertainty scenarios, not confidence intervals; extra mass and flow exposure can erase small speed gain. |
| Pitch and tether moments | [84 rows](passive-base/moments.csv) | Positive panel-only tilt moment under the model, conditional tether restoring moment; not a full vehicle stability simulation. |
| Hinge aerodynamic load | [408 rows](passive-base/hinge.csv) | 3 reference speeds × 136 angles; model load only, no measured actuation margin. |
| V4 actual-geometry motion | [1,623 rows](passive-base/v4_motion.csv), [script](passive-base/check_v4.py), [run log](passive-base/v4_run.txt) | Three expected stop contacts at 135°; no other contacts recorded with the stated exclusions and sampled poses. |

## Read or reproduce

- [V4 passive-drag report and interactive calculator](passive-base/Astros%20study.html) — offline HTML.
- [Technical study notes, assumptions and limitations](passive-base/README.md).
- [V4 verification record](passive-base/V4_VERIFICATION.md) — includes the locked endpoint checks and input hashes.
- [Performance figure](passive-base/performance.png) and [geometry figure](passive-base/geometry.png).
- [Plot generator](passive-base/plots.py) and [HTML report builder](passive-base/build_report.py).
- [Pre-actuation history](../history/01-landing-gear.md), [V3 checks and engineering record](../README.md).

For the local Downloads package, use the `local-inputs/` folder for the STL ZIP inputs and read its `README.md`. Raw CAD exports are deliberately not in the GitHub repository. 

The passive aerodynamic study is a reduced-order calculation, not CFD. Native mate animations and sampled geometric interference checks are not dynamic deployment simulations. No actual descent, structural impact, electromagnetic force, or physical validation has been established. [Measured changes](passive-base/volumes.csv) add an estimated 4.07 g. [View the lower shell and brakes](passive-base/assembly.png).
