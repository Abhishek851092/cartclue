import numpy as np
from geomdl import BSpline,utilities
from pyfastnoiselite.pyfastnoiselite import FastNoiseLite
def lid(points):
 c=BSpline.Curve();c.degree=3;c.ctrlpts=points;c.knotvector=utilities.generate_knot_vector(c.degree,len(points));c.sample_size=600
 x,y=np.array(c.evalpts).T
 return np.interp(np.linspace(-1,1,139),x,y)
hi=lid([[-1,-.037],[-.89,-.024],[-.72,.055],[-.41,.114],[.05,.119],[.45,.092],[.81,.058],[.95,.014],[1,.007]])
lo=lid([[-1,-.037],[-.94,-.06],[-.81,-.046],[-.61,-.075],[-.17,-.088],[.36,-.081],[.83,-.036],[.93,.005],[1,.007]])
g=FastNoiseLite();g.seed=392
xy=np.mgrid[:512,:512].reshape(2,-1).astype('f')
def noise(freq):
 g.frequency=freq;return g.gen_from_coords(xy).reshape(512,512)
np.savez('data9.npz',hi=hi,lo=lo,skin=.54*noise(.028)+.35*noise(.16)+.3*noise(.49))
