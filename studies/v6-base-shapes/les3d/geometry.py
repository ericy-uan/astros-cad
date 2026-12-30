"""Independent numpy version of the body geometry (mm), used for pictures and to check the solver's solid mask."""
import numpy as np
def surf(i, r):
    cup = lambda f, rim=-4: np.where(r < 30.2, f, rim)
    dish = lambda h, rim: rim + h - ((1024 + h*h) / (2*h) - np.sqrt(np.maximum(0, ((1024 + h*h) / (2*h))**2 - r*r)))
    arc = lambda R: np.where(r <= 32 - R, 0, R - np.sqrt(np.maximum(0, R*R - (r - 32 + R)**2)))
    if i == 'C7': return np.where((r < 8) | ((r > 10) & (r < 19)) | ((r > 21) & (r < 30.2)), 0., -4.)
    return {'B0': lambda: 0*r, 'K1': lambda: arc(3), 'K2': lambda: arc(8), 'K3': lambda: -4 + r/8, 'C1': lambda: -r/8, 'C2': lambda: dish(4, -4), 'C3': lambda: cup(0), 'D1': lambda: cup(0), 'D2': lambda: cup(0),
            'C4': lambda: cup(4), 'C5': lambda: cup(12), 'C6': lambda: dish(28, -4), 'C3b': lambda: cup(0, -3.6), 'D1b': lambda: cup(0, -3.6), 'C2b': lambda: np.where(r < 12, 0, -144.022 + np.sqrt(144.022**2 - np.minimum(r, 40)**2))}[i]()
def inside(job, x, y, z):
    i, s = job['shape'], np.radians(job.get('tilt', 0)); dz = z - 55
    x, z = (np.cos(s)*x - np.sin(s)*dz, np.sin(s)*x + np.cos(s)*dz + 55) if s else (x, z)
    r = np.hypot(x, y)
    if i.startswith('CYL'): return (r < 32) & (z < float(i[3:])*64) & (z > 0)
    m = z > surf(i, r)
    if i in ('D1', 'D1b'):
        for k in range(3): a = k*np.pi/3 + .13; m |= (abs(-x*np.sin(a) + y*np.cos(a)) < .8) & (z > (-4 if i == 'D1' else -3.6)) & (z <= 0)
    if i == 'D2':
        for k in range(6): a = k*np.pi/6 + .13; m &= ~((abs(-x*np.sin(a) + y*np.cos(a)) < 2) & (z < 0) & (r > 30.2))
    return m & (r < 32) & (z < 111)
