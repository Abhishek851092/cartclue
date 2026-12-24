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
 z*=np.clip((1-r+.01+.023*a)*6,.085,1)*np.clip((r-.316+.022*c)*12,.025,1)
 return np.stack((z*(.082+.059*(r<fold)),z*(.079+.014*(r<fold)),z*(.058-.027*(r<fold))),-1)
pores=gaussian_filter(np.random.randn(512,512),.83,mode='wrap')
skin=.4*noise((512,512),(16,16),(True,True))+.49*noise((512,512),(128,128),(True,True))+.43*pores
from Bezier import Bezier
from poisson_disc import Bridson_sampling
def arc(p,n):
 return Bezier.Curve(np.linspace(0,1,n).tolist(),np.asarray(p,float))
def border(segments):
 p=np.vstack([arc(seg,80)[:-1] for seg in segments]+[np.array([[1,.017]])])
 return np.interp(u,p[:,0],p[:,1])
hi=border([[(-1,-.031),(-1,-.019),(-.93,-.022),(-.863,-.011)],[(-.863,-.011),(-.64,.037),(-.48,.069),(-.19,.071)],[(-.19,.071),(.29,.076),(.77,.051),(1,.017)]])
lo=border([[(-1,-.031),(-.999,-.046),(-.912,-.045),(-.837,-.041)],[(-.837,-.041),(-.66,-.037),(-.57,-.07),(-.083,-.073)],[(-.083,-.073),(.44,-.078),(.89,-.015),(1,.017)]])
dots=Bridson_sampling(np.array([512,512]),radius=5.7,k=12)
def strata():
 a=np.zeros((512,512))
 for px,py in dots:
  a[int(px),int(py)]=np.random.uniform(.3,1.3)
 return gaussian_filter(a,1.7,mode='wrap')*5-gaussian_filter(a,.77,mode='wrap')*3.6
skin=.55*skin+.83*strata()
def groom(side):
 pts=Bridson_sampling(np.array([.81,.171]),radius=.0108,k=14)
 hairs=[]
 for x,y in pts:
  t=x/.81; a=(y/.171-.5)*2
  if np.random.rand()>min(1,(t*6.5)**1.7+.015,(1.09-t)*5)*(1-.86*abs(a)**2):continue
  h=.182+.085*np.sin(t*3.28-.36)+a*(.089-.033*t)+side*.009+.004*np.sin(t*39)
  h+=.025*(1-t)-.046*t*t
  dx=np.random.uniform(.066,.15)*(.39+.74*np.sin(t*2.3))
  dy=(.068*np.exp(-t*4)-.047*t-.024*a+np.random.normal(0,.019))
  hairs.append(arc([(x,h),(x+.22*dx,h+.62*dy+.016),(x+.67*dx,h+dy+.01),(x+dx,h+dy)],9))
 return np.array(hairs)
l,r=groom(-1),groom(1)
print('pores and brow curves',len(dots),len(l),len(r))
np.savez('study.npz',hi=hi,lo=lo,u=u,iris=[iris(),iris()],skin=skin,left=l,right=r)
