"""Stress in the thin webs beside the lock pin. 2D plane stress, 0.1 mm squares, one material, no layers.
A rough estimate, not proof: the round holes are stair-stepped, so read averages first and peaks as +/-20%.
mm, N, MPa. Run: python -B check_web.py"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

def solve(xr, zr, solid, fixed, loads, E, h=.1, nu=.35):
    """loads: (centre, radius, (Fx, Fz) per mm of thickness), pushed onto the half of the hole edge it faces"""
    nx, nz = round((xr[1]-xr[0])/h), round((zr[1]-zr[0])/h)
    X, Z = np.meshgrid(xr[0]+h*(np.arange(nx)+.5), zr[0]+h*(np.arange(nz)+.5), indexing='ij')
    on = solid(X, Z); I, J = np.where(on)
    node = lambda i, j: i*(nz+1)+j
    con = np.stack([node(I, J), node(I+1, J), node(I+1, J+1), node(I, J+1)], 1)
    D = E/(1-nu**2)*np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1-nu)/2]])
    def B(s, t):
        dN = np.array([[-(1-t), (1-t), (1+t), -(1+t)], [-(1-s), -(1+s), (1+s), (1-s)]])/4*2/h
        b = np.zeros((3, 8)); b[0, 0::2] = dN[0]; b[1, 1::2] = dN[1]; b[2, 0::2] = dN[1]; b[2, 1::2] = dN[0]; return b
    g = 1/math.sqrt(3); K = sum(B(s, t).T@D@B(s, t) for s in (-g, g) for t in (-g, g))*h*h/4
    dof = np.stack([2*con, 2*con+1], 2).reshape(len(con), 8); n = 2*(nx+1)*(nz+1)
    A = coo_matrix((np.tile(K.ravel(), len(con)), (np.repeat(dof, 8, 1).ravel(), np.tile(dof, (1, 8)).ravel())), (n, n)).tocsr()
    F = np.zeros(n); px = xr[0]+h*np.repeat(np.arange(nx+1), nz+1); pz = zr[0]+h*np.tile(np.arange(nz+1), nx+1)
    used = np.zeros(n//2, bool); used[con] = True
    for c, r, f in loads:
        d = np.hypot(px-c[0], pz-c[1]); f = np.array(f); u = f/np.hypot(*f)
        w = np.where(used & (d < r+1.5*h), ((px-c[0])*u[0]+(pz-c[1])*u[1])/np.maximum(d, .01), 0).clip(0); w /= w.sum()
        F[0::2] += w*f[0]; F[1::2] += w*f[1]
    free = np.repeat(used & ~fixed(px, pz), 2); U = np.zeros(n); U[free] = spsolve(A[free][:, free].tocsc(), F[free])
    s = U[dof]@(D@B(0, 0)).T
    p1 = (s[:, 0]+s[:, 1])/2+np.hypot((s[:, 0]-s[:, 1])/2, s[:, 2])
    return X[on], Z[on], s, p1

def web(res, a, b, pull):
    """average and highest stress along pull, on the straight line between hole edges a and b"""
    x, z, s, p1 = res; a, b = np.array(a), np.array(b); u = np.array(pull)/np.hypot(*pull); L = np.hypot(*(b-a))
    out = []
    for q in np.linspace(.05, .95, 19):
        p = a+q*(b-a); i = np.hypot(x-p[0], z-p[1]).argmin()
        out.append(s[i, 0]*u[0]**2+s[i, 1]*u[1]**2+2*s[i, 2]*u[0]*u[1])
    return L, float(np.mean(out)), float(np.max(out))

def share(L, a, s): return ((4+6*a/L)*s-(6+12*a/L)*s*s/L/2)/L     # part of the pin load in the first s mm (elastic)
R = 2*math.sqrt(2); q = math.sqrt(.5); P = 100.
cases = (('5 g shared', 45), ('5 g one leg', 149), ('20 g shared', 181), ('20 g one leg', 595))

print('CHEEK (PETG, 2.7 thick) beside the pin hole. Load tries to fold the leg.')
f1 = share(4.9, .3, 2.4)
print('  pin load carried inside the cheek itself: %.2f x the pin force; hinge pin reaction taken as 0.75 x [assumed]' % f1)
for name, bore, pin_hole in (('drilled as listed, hinge bore 2.0', 1.0, 1.05), ('hinge bore opened to 2.1', 1.05, 1.05)):
    def solid(x, z): return ((x > 24.5) | ((x > 23.6) & (z < 14.9))) & (np.hypot(x-26, z-12.5) > pin_hole) & (np.hypot(x-28, z-10.5) > bore)
    res = solve((23.6, 31.6), (2.5, 18.5), solid, lambda x, z: (z < 2.51) | (x > 30.4),
                [((26, 12.5), pin_hole, (-f1*P*q/2.7, -f1*P*q/2.7)), ((28, 10.5), bore, (.75*P*q/2.7, .75*P*q/2.7))], 2000.)
    n = np.array([-q, q]); c1, c2 = np.array([26, 12.5]), np.array([28, 10.5])
    L, m, top = web(res, c1-n*pin_hole, c2+n*bore, (1, 1)); Lo, mo, to = web(res, c1+n*pin_hole, c1+n*3.35, (1, 1))
    print('  %-34s web to hinge %.2f mm: average %.1f, highest %.1f MPa per 100 N | outer side %.2f mm: %.1f, %.1f' % (name, L, m, top, Lo, mo, to))
    print('     '+' | '.join('%s: %.0f avg, %.0f high' % (t, m*f/100, top*f/100) for t, f in cases))

print('ARM HUB beside the socket. The real answer lies between these two slices.')
f2 = share(4.2, .3, 1.8); a = math.radians(268.5); S = np.array([28+R*math.cos(a), 10.5+R*math.sin(a)]); n = np.array([math.cos(a), math.sin(a)])
def solid(x, z):
    hub = (np.hypot(x-28, z-10.5) < 4.5) | ((x > 25.5) & (x < 30.5) & (z > 10.5)) | (np.hypot(x-S[0], z-S[1]) < LUMP)
    return hub & (np.hypot(x-S[0], z-S[1]) > 1.15) & (np.hypot(x-28, z-10.5) > 1.05)
def hub_case(outer, load, note):
    global LUMP; LUMP = outer
    res = solve((23, 33), (5, 26), solid, lambda x, z: z > 25.9, [(S, 1.15, (-load*P, 0)), ((28, 10.5), 1.05, (load*P*1.1, 0))], 4000.)
    L, m, top = web(res, S-n*1.15, np.array([28, 10.5])+n*1.05, (1, 0)); Lo, mo, to = web(res, S+n*1.15, S+n*outer, (1, 0))
    print('  %s: web to hinge %.2f mm average %.1f, highest %.1f MPa per 100 N | outer web %.2f mm: %.1f, %.1f' % (note, L, m, top, Lo, mo, to))
    print('     '+' | '.join('%s: %.0f avg, %.0f high' % (t, max(m, mo)*f/100, max(top, to)*f/100) for t, f in cases))
hub_case(2.3, f2/2.1, 'cautious, front 2.1 mm takes %.2f x the load alone' % f2)
hub_case(2.3, 1/4.2, 'hopeful, load spread evenly along the socket')
