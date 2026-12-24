import cv2,numpy as np,sys,math
cv2.setNumThreads(3);flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
w=1920;h=1080
y,x=np.mgrid[:h,:w].astype('f')
coords=np.stack([x,y],-1);prev=None
z=np.array([0,9,24,50,80,115,168,204,236,255])
def curve(c):
 return np.interp(np.arange(256),z,c).astype('uint8')
lut=np.stack([curve(c) for c in [[6,12,26,55,90,126,180,212,233,247],[4,9,23,54,88,125,179,216,239,250],[3,7,20,51,86,127,184,221,245,253]]],axis=-1)[None]
import PyOpenColorIO as o
config=o.Config.CreateFromFile('/usr/share/blender/datafiles/colormanagement/config.ocio')
proc=config.getProcessor(o.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX')).getDefaultCPUProcessor()
dec=np.arange(256,dtype='f')/255
dec=dec**1.89*(1.03+2.8*dec**4)
def grade_ocio(img):
 rgb=np.ascontiguousarray(dec[img[:,:,::-1]])
 proc.applyRGB(rgb)
 return cv2.addWeighted(cv2.LUT(cv2.convertScaleAbs(rgb,alpha=260,beta=-1)[:,:,::-1],lut),.78,img,.22,0)
lift=curve([0,12,31,59,88,120,169,204,236,255])
def grade(i,img):
 global prev
 t=i/24
 small=cv2.cvtColor(cv2.resize(img,(480,270),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
 if prev is not None and i not in [0,84,114,204,294,348]:
  vel=flow.calc(small,prev,None);vel=cv2.GaussianBlur(vel,(7,7),1.4)
  vel=cv2.resize(np.clip(vel,-10,10),(w,h))
  a=cv2.remap(img,coords+vel*.64,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  b=cv2.remap(img,coords-vel*.64,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  img=cv2.addWeighted(img,.36,cv2.addWeighted(a,.5,b,.5,0),.64,0)
 prev=small
 if i<348:
  img=grade_ocio(img)
  if i>=204:img=cv2.LUT(img,lift)
  # small optical diffusion
  blur=cv2.resize(img,(480,270),interpolation=cv2.INTER_AREA)
  sm=cv2.GaussianBlur(blur,(41,9),9,2)
  img=cv2.addWeighted(img,.952,cv2.resize(sm,(w,h)),.055,-.5)
  if 84<=i<204:
   for j in range(68):
    u=(j*313+t*(3+j%6))%w;v=(j*463-15*t+17*math.sin(t+j))%h
    l=math.exp(-((u-1390)/551)**2)*(.35+.34*math.sin(t*1.7+j))+0.035
    c=int(84*l);a,b=int(u),int(v);patch=img[b:b+2,a:a+2];patch[:]=cv2.add(patch,(c*.74,c,c*1.06,0))
 img[:126]=0;img[-126:]=0
 return img
if len(sys.argv)>1:
 cap=cv2.VideoCapture('../v5/raw.mp4')
 for i in range(360):
  if i==204:cap=cv2.VideoCapture('raw.mp4')
  ok,f=cap.read();assert ok
  sys.stdout.buffer.write(grade(i,f).tobytes())
else:
 for i in [0,96,144,228,288,324]:
  p=cv2.imread('o%03d.jpg'%i)
  if p is not None:prev=None;cv2.imwrite('g%d.jpg'%i,grade(i,p))
