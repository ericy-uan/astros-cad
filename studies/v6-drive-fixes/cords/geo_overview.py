import sys; sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]); from geo_common import *
for n,t in M.items():
    c,bad=comps(t)
    lo,hi=bb(t)
    r=np.hypot(t[...,0],t[...,1])
    print(f"{n!r:55} tris {len(t):6} comps {len(c)} openedges {bad} vol {vol(t):9.2f} lo {lo} hi {hi} r {r.min():.2f}-{r.max():.2f}")
    if len(c)>1:
        for x in c: print("      comp",bb(x),round(vol(x),3))
