from base import *
shadowdep=ctx.depth_texture((2048,2048));shadowdep.compare_func='';shadowdep.repeat_x=shadowdep.repeat_y=False
sh=ctx.framebuffer(depth_attachment=shadowdep)
S=glm.perspective(radians(131.),1.,.079,8.)*glm.lookAt(V(1.61,1.41,1.09),V(.48,1.16,0),Y)
p['S'].write(S.to_bytes());p['shadow'].value=4;p['mirror'].value=5
p['vp'].write(S.to_bytes());p['loc'].value=1;p['eye'].value=(1.61,1.41,1.09)
sh.use();sh.clear();put(apt);put(door,T(-.65,0,0));shadowdep.use(4)
ref=ctx.texture((960,540),3);ref.repeat_x=ref.repeat_y=False
rf=ctx.framebuffer([ref],ctx.depth_renderbuffer((960,540)))
def track(keys):
 t,*a=np.array(keys).T
 pos=CubicSpline(t,np.array(a[:3]).T);focal=PchipInterpolator(t,a[-1])
 bases=[]
 for r in keys:
  m=glm.lookAt(V(*r[1:4]),V(*r[4:7]),V(sin(r[7]),cos(r[7]),0));bases.append(m3(m))
 rot=RotationSpline(t,Rotation.from_matrix(bases))
 def at(t):
  u=rot(t).as_matrix();pt=V(*pos(t));return pt,pt-V(*u[2]),V(*u[1]),float(focal(t))
 return at
street=track([[0,.85,.24,2.7,1.45,.12,-6,-.028,45],[1.36,.38,.51,-.86,1.39,1.59,-8,-.012,50],[2.75,-.24,1.43,-4.55,1.06,3.18,-10,.02,52],[3.5,-.42,1.76,-5.98,1.48,4.06,-12,.011,50]])
radio=track([[3.5,.5,1.23,1.97,1.34,1.253,.88,.017,38],[4.27,.36,1.24,1.8,1.19,1.145,.75,-.01,36],[4.75,.28,1.28,1.78,.829,1.19,.535,-.06,44]])
hall=track([[4.75,-.62,1.39,3.75,.41,1.324,0,-.048,48],[5.59,-.413,1.46,3.13,.01,1.43,0,-.02,46],[6.73,-.2,1.53,2.17,.039,1.534,.0,.017,44],[7.61,-.041,1.6,1.24,.018,1.606,.068,.012,41],[8.5,.009,1.61,.329,0,1.61,.095,-.015,35]])
def actor(t):
 u=E((t-8.5)/.936);rise=E((t-9.11)/.918);hit=sum(exp(-((t-b)/(.084 if t<b else .111))**2) for b in (10.25,10.53,11.53))
 inhale=sin(3.8*t)
 root=T(-.092*(1-u),.012*inhale,-.962-.21*(1-u)+.027*hit)*R(.16*(1-u)+.076*rise)*T(0,.9,0)*R(.116*(1-u)+.032*rise,X)*T(0,-.9,0)
 put(torso,root);put(hood,root*T(0,1.5,0)*R(.29*(1-E((t-8.85)/.78))-.046*rise+.036*inhale,X)*R(-.16*(1-u)+.053*sin(3*t))*R(.109*E((t-11.66)/.53),Z)*T(0,-1.5,0))
 for s in [-1,1]:
  a=V(.241*s,1.391,0);b=V(.302*s,1.102,.02);d=V(.268*s,.815,.119+.044*sin(t*4))
  if s==-1:
   a.y+=.042*rise
   # smooth elbow pole and two-bone IK
   d=V(-.29+.183*rise-.066*sin(pi*rise),.82+.738*rise+.033*hit,.078+.394*rise+.092*hit+.177*sin(pi*rise))
   axis=glm.normalize(d-a);mid=(d+a)*.5;pole=V(-.35,-1,.421)
   b=mid+glm.normalize(pole-axis*glm.dot(axis,pole))*math.sqrt(max(.0001,.326**2-glm.length(mid-a)**2))
  a,b,d=[V(root*glm.vec4(q,1)) for q in (a,b,d)]
  seg(upper,a,b);seg(lower,b,d)
  put(glove,T(*d)*R((pi*(1-rise)+.56*rise+.34*hit) if s==-1 else pi,X)*R(.34*s)*R(.103*hit,Z))
def render(t):
 loc=0 if t<3.5 else 2 if 8.5<=t<12.25 else 1
 bolt=sum(exp(-((t-x)/.066)**2) for x in [2.61,2.83,6.62,6.87,8.55,9.07,11.67])
 if t<8.5:
  eye,look,up,a=(street if t<3.5 else radio if t<4.75 else hall)(t)
  if t<3.5:foc=1.9+6*E((t-.28)/1.91)
  elif t<4.75:foc=1.27-.193*E((t-3.65)/.64)
  else:
   move=V(.022*sin(4.8*t),.021*sin(9.86*t),0)*(1-E((t-7.3)/.93));eye+=move;look+=move*.48;foc=eye.z-.1
 elif loc==2:
  f=E((t-8.52)/1.16);eye=V(.018,1.694,-.121);look=V(-.049,1.378+.118*f,-1.12);a=68-7*f;foc=.873-.529*E((t-9.75)/.54)+.194*E((t-11.61)/.57);up=Y
 else:
  f=E((t-12.25)/1.13);eye=V(.056,1.598,1.221);look=V(.096,1.577-.598*f,0);a=61-5*f;foc=1.11-.694*f;up=V(.041*sin(3*t),1,0)
 vp=glm.perspective(radians(a),W/H,.021,175.)*glm.lookAt(eye,look,up)
 ctx.enable(gl.DEPTH_TEST);ctx.disable(gl.BLEND)
 p['loc'].value=loc;p['bolt'].value=bolt;p['tt'].value=t;p['eye'].value=tuple(eye)
 if loc==0:
  rf.use();rf.clear(.265,.392,.486);p['reflection'].value=True
  p['vp'].write((vp*glm.scale(I,V(1,-1,1))).to_bytes());put(city);ref.use(5)
 fb.use();fb.clear(.265,.392,.486);p['reflection'].value=False;p['vp'].write(vp.to_bytes())
 if loc==0:
  put(city);ctx.enable(gl.BLEND);ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);rainprog['VP'].write(vp.to_bytes());rainprog['t'].value=t;rainmesh.render(gl.LINES)
 else:
  put(apt);put(door,T(-.65,0,0))
  if loc==2:actor(t)
  elif t>=12.25:selfhand(t)
 ctx.disable(gl.BLEND);ctx.disable(gl.DEPTH_TEST);final.use();color.use(1);dep.use(2);finish['foc'].value=foc;finish['indoor'].value=loc;quad.render(vertices=3)
 im=cv2.cvtColor(np.frombuffer(final.read(components=3,alignment=1),np.uint8).reshape(H,W,3)[::-1],cv2.COLOR_RGB2BGR)
 sm=cv2.resize(im,(W//5,H//5),interpolation=cv2.INTER_AREA);b=cv2.subtract(sm,(100,97,96,0))
 glow=cv2.addWeighted(cv2.GaussianBlur(b,(0,0),4),.74,cv2.GaussianBlur(b,(0,0),14),.59,0)
 im=cv2.addWeighted(im,1.04,cv2.resize(glow,(W,H)),1.,-6)
 if loc==2:
  im=cv2.addWeighted(im,.69,cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),.31,0)
  im[::4]=cv2.multiply(im[::4],(.76,.76,.76,0))
  if t<8.65 or min(abs(t-x) for x in [10.25,10.53,11.53])<.052:
   for j in range(8):
    h=random.randrange(0,H-32);im[h:h+14]=np.roll(im[h:h+14],random.randrange(-43,43),axis=1)
  cv2.putText(im,'CAM  07    /    EAST HALL',(130,199),cv2.FONT_HERSHEY_DUPLEX,.96,(218,227,215),1,cv2.LINE_AA)
  if t%1<.75:cv2.circle(im,(101,189),9,(19,35,244),-1,cv2.LINE_AA)
 if loc==0 or (loc==1 and t<5):
  pt=vp*glm.vec4(*((2.6,5.72,-11.74,1.) if loc==0 else (1.61,1.41,1.09,1.)))
  x0=int(W*.5*(1+pt.x/pt.w));y0=int(H*.5*(1-pt.y/pt.w))
  if 0<x0<W and 0<y0<H:
   layer=np.zeros((270,480,3),np.uint8)
   for sigma,rgb in [(6,(9,25,164)),(21,(2,9,54)),(53,(3,4,14))]:
    if loc==1:rgb=(rgb[2]*.25,rgb[2]*.68,rgb[2]*1.09)
    y,x=np.ogrid[:270,:480]
    layer=cv2.add(layer,(np.exp(-((x-x0/4)**2+(y-y0/4)**2)/(2*sigma**2))[:,:,None]*np.array(rgb)).astype('uint8'))
   im=cv2.add(im,cv2.resize(layer,(W,H)))
 if t>=14.5:im[:]=0
 else:
  grain=rng.integers(0,14 if loc==2 else 9,(H,W),dtype='uint8')
  im=cv2.addWeighted(im,1,cv2.cvtColor(grain,cv2.COLOR_GRAY2BGR),1,-7 if loc==2 else -4)
 im[:126]=0;im[-126:]=0
 return im
if len(sys.argv)==1:
 for j,t in enumerate([.05,1.62,3.38,3.61,4.39,5.19,6.54,8.07,8.88,9.5,10.25,11.85,12.85,13.51,14.35]):cv2.imwrite('f%02d.jpg'%j,render(t))
else:
 for j in range(int(sys.argv[1]),int(sys.argv[2])):
  im=render(j/24)
  if j%12==0:cv2.imwrite('o%03d.jpg'%j,im);print(j,file=sys.stderr)
  sys.stdout.buffer.write(im.tobytes())
