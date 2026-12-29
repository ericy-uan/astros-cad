# Main integration measurements

[Main before the SG90 change](https://cad.onshape.com/documents/e838913d37944bf528a59db3/v/157b2abfc141185c7c04ce32/e/ac1d79908e7505e28be45f65) is the rollback point. Open the original [deployed assembly](https://cad.onshape.com/documents/e838913d37944bf528a59db3/v/157b2abfc141185c7c04ce32/e/aa09980533eb7a89a33f4409) to see the curved brakes.

These are reference exports for comparison. Do not print these ZIPs as sets. They include reference hardware and the V6.0 layout has duplicate motion poses.

| Source | Geometry from the exported solids |
| --- | --- |
| Main before the change | 36 bodies. Three 6 mm arms, each with its original curved brake and radial web. Maximum brake radius 32.70 mm. Central magnetic release still present. |
| V6.0 | 54 bodies. Includes 15 posed copies. Drive uses one vertical SG90. The outer brake wings are suppressed here. |
| Native cup trial | 40 bodies, of which Part 40 is the separate rim. OD 64 mm, ID 60.4 mm, thickness 3.6 mm, Z −3.70 to −0.10. Height including the original lid is 114.70 mm. |

The 2 mm pin axis through each original fork is blocked by the outer wall. At the first station that wall runs from Y +11.303 to +15.477 at X 28, Z 10.5. Access, cord retention and lock engagement must be checked on the combined geometry.

In the 64 cells per diameter comparison at Reynolds number 53,300, the flat cylinder gave Cd 0.7920 ± 0.0036, C3 0.8398 ± 0.0081 and D1 0.8419 ± 0.0033. These are 4 mm reference cups without legs. Their sampling intervals overlap. C3 leaves access to the servo screw and can be printed separately. A 3.6 mm rim leaves space for a 0.1 mm bond layer and 0.3 mm height allowance. Verify a physical build with the Ø66 by 115 mm gauge.

Inventory files use millimetres, millimetres cubed and individual part coordinates. Run `python tools/parts.py Main-before-SG90.zip` from the parent folder to repeat a measurement. Requires Python, NumPy, Trimesh and Rtree.
