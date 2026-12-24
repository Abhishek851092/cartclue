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
street=track([[0,3.76,5.75,-9.84,2.17,5.64,-12.1,.026,40],[1.35,2.05,5.489,-9.486,2.32,5.16,-12.67,-.009,44],[2.75,.28,5.203,-9.34,.41,3.82,-16.98,-.022,47],[3.5,-.58,4.81,-9.74,-.6,3.16,-18.63,-.018,48]])
radio=track([[3.5,.5,1.23,1.97,1.34,1.253,.88,.017,38],[4.27,.36,1.24,1.8,1.19,1.145,.75,-.01,36],[4.75,.28,1.28,1.78,.829,1.19,.535,-.06,44]])
hall=track([[4.75,-.62,1.39,3.75,.41,1.324,0,-.048,48],[5.59,-.413,1.46,3.13,.01,1.43,0,-.02,46],[6.73,-.2,1.53,2.17,.039,1.534,.0,.017,44],[7.61,-.041,1.6,1.24,.018,1.606,.068,.012,41],[8.5,.009,1.61,.329,0,1.61,.095,-.015,35]])
import json
animation=json.load(open('pose.json'))
def actor(t):
 b=animation[min(89,max(0,int(round((t-8.5)*24))))]
 wr=T(.015,0,-1.064)
 def mat(k):return glm.mat4(*np.array(b[k][2]).T.ravel().tolist())
 put(torso,wr*mat('Chest'));put(hood,wr*mat('Head'))
 for i in ['0','1']:
  a,c,d=[V(wr*glm.vec4(*b[k+i][0],1)) for k in ['Arm','Elbow','Wrist']]
  put(caparm,T(*a));put(pad,T(*c));seg(upper,a,c);seg(lower,c,d)
  mm=glm.mat4(glm.mat3(mat('Wrist'+i)))
  put(glove,T(*d)*mm*R(pi,X)*R(.24 if i=='0' else -.24,Y))
def render(t):
 loc=0 if t<3.5 else 2 if 8.5<=t<12.25 else 1
 bolt=sum(exp(-((t-x)/.066)**2) for x in [2.61,2.83,6.62,6.87,8.55,9.07,11.67])
 if t<8.5:
  eye,look,up,a=(street if t<3.5 else radio if t<4.75 else hall)(t)
  if t<3.5:foc=1.81+11.6*E((t-1.06)/1.43)
  elif t<4.75:foc=1.27-.193*E((t-3.65)/.64)
  else:
   move=V(.022*sin(4.8*t),.021*sin(9.86*t),0)*(1-E((t-7.3)/.93));eye+=move;look+=move*.48;foc=eye.z-.1
 elif loc==2:
  f=E((t-8.52)/1.16);eye=V(.018,1.709,-.125);look=V(-.049,1.398+.139*f,-1.12);a=71-4*f;foc=.873-.529*E((t-9.75)/.54)+.194*E((t-11.61)/.57);up=Y
 else:
  f=E((t-12.25)/1.13);eye=V(.056,1.598,1.221);look=V(.096,1.577-.598*f,0);a=59-6*f;foc=1.11-.694*f;up=V(.041*sin(3*t),1,0)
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
 im=cv2.addWeighted(im,1.02,cv2.resize(glow,(W,H)),.76,-3)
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
  if -240<x0<W+240 and 0<y0<H:
   layer=np.zeros((270,480,3),np.uint8)
   for sigma,rgb in [(6,(23,46,195)),(21,(4,16,72)),(53,(3,4,14))]:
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
