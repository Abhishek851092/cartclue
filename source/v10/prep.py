import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter,map_coordinates
from perlin2d import generate_perlin_noise_2d as noise
np.random.seed(271)
x=[-1,-.94,-.83,-.67,-.42,-.14,.16,.43,.68,.87,.96,1]
t=np.arange(320)*np.pi/160
u=-np.cos(t)
hi=PchipInterpolator(x,[-.024,-.014,.002,.037,.067,.081,.078,.065,.045,.022,.012,.006])(u)
lo=PchipInterpolator(x,[-.024,-.035,-.031,-.042,-.06,-.072,-.069,-.056,-.036,-.014,-.003,.006])(u)
def iris():
 n=lambda a,b:noise((256,1024),(a,b),(False,True))
 y,x=np.indices((256,1024))
 a=n(4,64);b=n(8,128);c=n(8,256)
 f=map_coordinates(a+.73*b+.6*c,[y,(x+n(4,16)*8)%1023],order=3)
 r=y/255
 fold=.56+.042*n(1,32)
 z=np.clip(.82+f*.94+.23*n(16,128)+.37*np.exp(-((r-fold)/.024)**2),.13,2.2)
 z*=np.clip((1-r+.01+.023*a)*6,.085,1)*np.clip((r-.35+.02*c)*12,.025,1)
 return np.stack((z*(.082+.059*(r<fold)),z*(.079+.014*(r<fold)),z*(.058-.027*(r<fold))),-1)
pores=gaussian_filter(np.random.randn(512,512),.83,mode='wrap')
skin=.4*noise((512,512),(16,16),(True,True))+.49*noise((512,512),(128,128),(True,True))+.43*pores
np.savez('study.npz',hi=hi,lo=lo,u=u,iris=[iris(),iris()],skin=skin)
