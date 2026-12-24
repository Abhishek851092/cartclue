import opensimplex as o,numpy as np
o.seed(73)
r=np.arange(256)
a=sum(o.noise2array(r/u,r/u)*w for u,w in [(22,.25),(7,.16),(2.4,.19),(.93,.24)])
np.save('rough.npy',np.clip(a+.49,0,1).astype('f'))
