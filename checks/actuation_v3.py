"""Review nominal Astros V3 geometry and the provisional mass budget.

Run with Python 3. This file does arithmetic only. No CAD is created or changed.
Lengths in mm. Densities in g/cm^3. All material choices remain assumptions.
"""
from math import pi, sqrt, hypot


def annulus(od, bore, height):
    return pi * (od**2 - bore**2) * height / 4


def mass(volume, density):
    return volume * density / 1000


steel, copper, plastic = 7.85, 8.96, 1.24
stroke = 3.5
head_top = 12.5 + 1.5
gap = 20.3 - 16.5
land = 3 - 2.1
wire = 0.10
travel = 2.0
# Ideal geometry without manufacturing tolerances or dynamic deflection.
checks = {
    "folded diameter mm": 2 * hypot(32.5, 3),
    "pole gap at maximum lift mm": gap - stroke,
    "lifted tab clearance above head mm": 11 + stroke - head_top,
    "cam flat height mm": land,
    "cam clearance at ramp entrance mm": 0.2 + 2.1 - travel,
    "minimum nominal engagement at flat mm": travel - 0.2,
    "wire gap per turn mm": 0.4 / 3 - wire,
    "post head clearance over spring OD radially mm": 19 - 4.5 / 2 - 16,
    "radial guide play mm": (2.6 - 2.5) / 2,
    "foam compression from seated height percent": 100 * stroke / 17.3,
    "leg stop peak Z mm": 7 - 2.5 * sqrt(2) + 1.25,
}
for name, value in checks.items():
    print(f"{name}: {value:.4f}")
assert abs(gap - stroke - 0.3) < 1e-8
assert abs(17.5 - 14 - stroke) < 1e-8
assert abs(0.4 + wire - 0.5) < 1e-8
assert all(v > 0 for v in checks.values())

plate = annulus(26, 6.4, 2.5)
poles = annulus(13, 6.4, 8.5) + annulus(26, 23, 8.5)
core = poles + plate - annulus(1.8, 0, 2.5)
pack = annulus(23, 13, 8.2)
guide = annulus(6, 0, 28.8) + annulus(10, 6, 8.5)
cap = annulus(32, 1.8, 2)
posts = 3 * (annulus(2.5, 0, 15) + annulus(4.5, 0, 1.5))
# Small machining deductions on the keeper and axles are ignored.
# Reserve the stop stock as three full rectangular blocks.
items = {
    "baseline landing gear including TPU": 79.41,
    "steel armature": mass(plate, steel),
    "steel pot core": mass(core, steel),
    "winding at 60 percent copper and 40 percent polymer": mass(pack, .60*copper + .40*plastic),
    "polymer post, shoulder and cap": mass(guide + cap, plastic),
    "three steel stop pins": mass(posts, steel),
    "floor stock upper estimate": mass(3*3.5*5.6*checks["leg stop peak Z mm"], plastic),
    "spring set and fixings allowance": 6,
    "local leads and strain relief allowance": 3,
    "other flight equipment estimate": 178,
}
for name, value in items.items():
    print(f"{name}: {value:.3f} g")
total = sum(items.values())
print(f"estimate {total:.2f} g, upper margin {350-total:.2f} g, above minimum {total-300:.2f} g")
print(f"moving plate plus original keeper at 20 g: {(items['steel armature']+5.74)*20*9.80665/1000:.2f} N")
print("No allowance here proves a strength, power, mass or release requirement.")
