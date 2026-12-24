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
street=track([[0,2.37,5.71,-10.27,2.62,5.67,-12.,.017,31],[1.28,1.84,5.61,-10.12,2.18,5.48,-12.33,-.006,34],[2.52,1.06,5.34,-10.07,1.19,5.95,-17.3,-.023,36],[3.5,.42,5.13,-10.52,.22,6.13,-19.31,-.009,37]])
radio=track([[3.5,.5,1.23,1.97,1.26,1.153,.88,.017,26],[4.27,.36,1.24,1.8,1.18,1.105,.75,-.01,25],[4.75,.28,1.28,1.78,1.11,1.122,.72,-.028,29]])
hall=track([[4.75,-.62,1.39,3.75,.41,1.324,0,-.036,36],[5.59,-.413,1.46,3.13,.01,1.43,0,-.02,36],[6.73,-.2,1.53,2.17,.039,1.534,.0,.017,37],[7.61,-.041,1.6,1.24,.018,1.606,.068,.012,41],[8.5,.009,1.61,.329,0,1.61,.095,-.015,35]])
import json
animation=json.load(open('pose.json'))
capture=dict(np.load('take.npz'))
def actor(t):
 b=animation[min(89,max(0,int(round((t-8.5)*24))))]
 def mat(k):return glm.mat4(*np.array(b[k][2]).T.ravel().tolist())
 i=int(39+(t-8.5)*120+.5)
 g=1-E((t-9.06)/.53)
 def joint(j):return V(*capture[j][min(i,180)])
 chest=mat('Chest')
 neck=joint('Neck')
 delta=(neck-V(9.18,20.8,neck.z))*.055
 delta.z=(neck.z-capture['Neck'][152,2])*.056
 axis=joint('LeftArm')-joint('RightArm')
 twist=-atan2(axis.z,axis.x)
 motion=T(*delta)*T(0,1.405,0)*R(twist)*R(atan2(axis.y,axis.x),Z)*T(0,-1.405,0)
 def interp(m,n,g):
  qa=glm.quat_cast(m);qb=glm.quat_cast(n)
  return T(*V(glm.mix(m[3],n[3],g)))*glm.mat4_cast(glm.slerp(qa,qb,g))
 wr=T(.015,0,-1.029)
 root=interp(chest,motion,g)
 put(torso,wr*root)
 head=glm.inverse(chest)*mat('Head')
 hm=wr*root*head*T(0,1.65,0)*R(-.09*E((t-9.3)/.8),X)*R(-.10+.08*sin(t*4))*T(0,-1.65,0);put(hood,hm);expression(t,hm)
 for id,side in [('0','Right'),('1','Left')]:
  a,c,d=[V(wr*glm.vec4(*b[k+id][0],1)) for k in ['Arm','Elbow','Wrist']]
  shoulder=V(wr*motion*glm.vec4(-.237 if id=='0' else .237,1.411,0,1))
  elbow=shoulder+.315*glm.normalize(joint(side+'ForeArm')-joint(side+'Arm'))
  wrist=elbow+.304*glm.normalize(joint(side+'Hand')-joint(side+'ForeArm'))
  a,c,d=[glm.mix(u,v,g) for u,v in [(a,shoulder),(c,elbow),(d,wrist)]]
  put(caparm,T(*a));put(pad,T(*c));seg(upper,a,c);drape(t,c,d)
  mm=glm.mat4(glm.mat3(mat('Wrist'+id)))
  hand(t,T(*d)*mm*R(pi,X)*R(3.28 if id=='0' else -.24,Y),id=='1')
def render(t):
 loc=0 if t<3.5 else 2 if 8.5<=t<12.25 else 1
 bolt=sum(exp(-((t-x)/.066)**2) for x in [2.61,2.83,6.62,6.87,8.55,9.07,11.67])
 if t<8.5:
  eye,look,up,a=(street if t<3.5 else radio if t<4.75 else hall)(t)
  if t<3.5:foc=1.43+11.6*E((t-1.14)/1.37)
  elif t<4.75:foc=1.25+.11*E((t-3.65)/.64)
  else:
   move=V(.022*sin(4.8*t),.021*sin(9.86*t),0)*(1-E((t-7.3)/.93));eye+=move;look+=move*.48;foc=eye.z-.1
 elif loc==2:
  f=E((t-8.52)/1.16);eye=V(.018,1.709,-.125);look=V(-.049,1.494+.096*f,-1.12);a=42+12*f-9*E((t-11.54)/.7);foc=1.74-.99*E((t-8.49)/.94)-.412*E((t-9.91)/.36)+.371*E((t-11.61)/.49);up=Y
 else:
  f=E((t-12.25)/1.13);eye=V(.056,1.598,1.221);look=V(.096,1.577-.598*f,0);a=56-4*f;foc=1.11-.608*f;up=V(.041*sin(3*t),1,0)
 vp=glm.perspective(radians(a),W/H,.021,175.)*glm.lookAt(eye,look,up)
 ctx.enable(gl.DEPTH_TEST);ctx.disable(gl.BLEND)
 p['loc'].value=loc;p['bolt'].value=bolt;p['tt'].value=t;p['eye'].value=tuple(eye)
 fb.use();fb.clear(.265,.392,.486);p['reflection'].value=False;p['vp'].write(vp.to_bytes())
 if loc==0:
  ctx.disable(gl.DEPTH_TEST);bg['inv'].write(glm.inverse(vp).to_bytes());bg['cameraPosition'].value=tuple(eye);bg['flash'].value=bolt;bgquad.render(vertices=3)
  ctx.enable(gl.DEPTH_TEST);put(city);ctx.enable(gl.BLEND);ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);rainprog['VP'].write(vp.to_bytes());rainprog['t'].value=t;rainmesh.render(gl.LINES)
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
 for j,t in enumerate([9.5,10.25,12.15,13.6,14.3]):cv2.imwrite('f%02d.jpg'%j,render(t))
else:
 for j in range(int(sys.argv[1]),int(sys.argv[2])):
  im=render(j/24)
  if j%12==0:cv2.imwrite('o%03d.jpg'%j,im);print(j,file=sys.stderr)
  sys.stdout.buffer.write(im.tobytes())
