from world7 import *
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
 coat(t,wr*root);put(torso,wr*root)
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
def actions(t):
 if 19<=t<25:
  actor(float(np.interp(t,[19,20.5,21.75,23.5,25],[8.5,9.46,9.7,10.11,10.16])))
 if 25<=t<31:selfhand(12.31+(t-25)*.47)
 if 35<=t<37.5:
  f=E((t-35.44)/1.68)
  d=V(.362+.033*f,.681+.334*f,.442-.160*f)
  b=d+V(.197,-.23,.21);seg(upper,b+V(.14,-.18,.34),b)
  drape(12.25+f,b,d);hand(13.68-.66*E((t-36.9)/.52),T(*d)*R(-.96,X)*R(.22,Z))
 if 48.45<=t<51:
  f=E((t-48.51)/1.48)-E((t-50.13)/.84)
  d=V(-.651-.223*f,1.004+.416*f,-.572+.151*f)
  b=d+V(-.19,-.198,-.273)
  seg(upper,b+V(-.15,-.27,-.31),b);drape(12.4+f,b,d);hand(9.68,T(*d)*R(pi/2,X)*R(pi,Y),press=True)
 if 55<=t<58:
  h=sum(exp(-((t-u)/.077)**2) for u in [56,56.26,57.24])
  f=E((t-55)/.83)
  d=V(-.317+.161*f,1.023+.399*f+.032*h,-.64+.233*f+.141*h)
  b=d+V(-.168,-.247,-.218)
  seg(upper,b+V(-.16,-.22,-.37),b);drape(9.25+t-55,b,d);hand(9.5+.57*f,T(*d)*R(.65,X)*R(.22,Z))
 if t>=58:actor(11.61+.59*E((t-58)/1.42))

def render(t):
 cam=19<=t<25 or t>=58
 loc=0 if t<5 else 2 if cam or 40<=t<45 or 47<=t<58 else 1
 bolt=sum(exp(-((t-x)/.07)**2) for x in [3.64,3.91,8.15,11.07,19.19,21.13,24.1,32.78,38.03,44.7,58.6])
 angle=1.56*E((t-37.46)/2.48)*(1-E((t-44.21)/.41))
 up=Y
 if t<5:
  eye,look,up,a=street(t*.695);foc=1.45+13*E((t-1.3)/2.1)
 elif t<8:
  eye,look,up,a=radio(3.5+(t-5)*.386);foc=1.32
 elif t<13:
  eye,look,up,a=hall(4.75+(t-8)*.51);foc=eye.z-.1
 elif t<15.7:
  hit=sum(exp(-((t-u)/.059)**2) for u in [13.18,13.44,14.42])
  eye=V(.292+.063*(t-13),1.34+.014*sin(2*t),.57-.052*(t-13));look=V(.588,1.402+.009*hit,.146);a=33;foc=.477-.06*(t-13)
 elif t<19:
  eye,look,up,a=hall(6.89+.485*(t-15.7));foc=eye.z-.115
 elif cam:
  f=E((t-19)/1.44);g=E((t-21.59)/2.34)
  eye=V(.018,1.709,-.125);look=V(-.038-.101*g,1.51+.083*f-.279*g,-1.12)
  a=49+4*f-10*g;foc=1.83-1.07*f-.29*g
  if t>=58:look=V(-.026,1.6,-1.12);a=33-8*E((t-58)/1.36);foc=.745
 elif t<31:
  f=E((t-25)/2.1);g=E((t-27)/3.8)
  eye=V(.056+.107*g,1.598,1.221-.113*g);look=V(.096+.05*f,1.577-.55*f+.029*sin(4*t),0);a=56-11*f-8*g;foc=1.11-.622*f-.134*g;up=V(.04*sin(3*t)+g*.147,1,0)
 elif t<35:
  f=E((t-31)/4);eye=V(-.15+.18*f,1.54,2.32-.84*f);look=V(.08,1.38+.08*f,0);a=43;foc=eye.z-.1
 elif t<37.5:
  f=E((t-35)/2.5);eye=V(.012+.143*f,1.228,.644-.137*f);look=V(.411,1.087,.18);a=32;foc=.594-.175*f
 elif t<40:
  f=E((t-37.5)/2.5);eye=V(.18-.07*f,1.592,1.94-.97*f);look=V(.41-.4*f,1.437,-.84);a=54;foc=1.83+1.27*f
 elif t<44.625:
  f=E((t-40)/3.15);g=E((t-40.58)/1.17)-E((t-41.72)/1.62);k=E((t-43.35)/1.27)
  eye=V(.091+.026*sin(6*t),1.57+.026*sin(9*t),.955-2.41*f)
  yaw=1.24*g-3.13*k;look=eye+V(sin(yaw),-.07,-cos(yaw));a=61;foc=2.8+2*g-1.45*k
 elif t<47:
  f=E((t-44.625)/2.37);eye=V(.73+.236*f,1.064+.056*f,1.33+.081*f);look=V(1.067,.91,1.2);a=29;foc=.439-.101*f
 elif t<51:
  f=E((t-47)/2.49);eye=V(-.23-.53*f,1.58-.082*f,-1.29+.571*f);look=V(-.54-.369*f,1.493-.056*f,0);a=44-10*f;foc=1.21-.679*f
 elif t<55:
  f=E((t-51)/3.99);eye=V(-.37+.356*f,1.54+.067*f,-1.24+.851*f);look=V(0,1.61,-.085);a=44-12*f;foc=-eye.z-.136
 else:
  eye=V(.045,1.618,-.97);look=V(-.071,1.486,0);a=53;foc=.587
 if t>5 and not cam:
  sway=V(.006*sin(3*t)+.002*sin(8*t),.009*sin(2.77*t),0)
  eye+=sway;look+=sway*.42;up.x+=.009*sin(3.61*t)
 vp=glm.perspective(radians(a),W/H,.021,175.)*glm.lookAt(eye,look,up)
 ctx.enable(gl.DEPTH_TEST);ctx.disable(gl.BLEND)
 p['loc'].value=loc;p['bolt'].value=bolt;p['tt'].value=t;p['eye'].value=tuple(eye)
 fb.use();fb.clear(.265,.392,.486);p['reflection'].value=False;p['vp'].write(vp.to_bytes())
 if loc==0:
  ctx.disable(gl.DEPTH_TEST);bg['inv'].write(glm.inverse(vp).to_bytes());bg['cameraPosition'].value=tuple(eye);bg['flash'].value=bolt;bgquad.render(vertices=3)
  ctx.enable(gl.DEPTH_TEST);put(city);ctx.enable(gl.BLEND);ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);rainprog['VP'].write(vp.to_bytes());rainprog['t'].value=t;rainmesh.render(gl.LINES)
 else:
  put(apt);put(door,T(-.65,0,0)*R(-angle))
  actions(t)
 ctx.disable(gl.BLEND);ctx.disable(gl.DEPTH_TEST);final.use();color.use(1);dep.use(2);finish['foc'].value=foc;finish['indoor'].value=loc;quad.render(vertices=3)
 im=cv2.cvtColor(np.frombuffer(final.read(components=3,alignment=1),np.uint8).reshape(H,W,3)[::-1],cv2.COLOR_RGB2BGR)
 sm=cv2.resize(im,(W//5,H//5),interpolation=cv2.INTER_AREA);b=cv2.subtract(sm,(100,97,96,0))
 glow=cv2.addWeighted(cv2.GaussianBlur(b,(0,0),4),.74,cv2.GaussianBlur(b,(0,0),14),.59,0)
 im=cv2.addWeighted(im,1.02,cv2.resize(glow,(W,H)),.76,-3)
 if cam:
  im=cv2.addWeighted(im,.69,cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR),.31,0)
  im[::4]=cv2.multiply(im[::4],(.76,.76,.76,0))
  if t<19.16 or t>59.12 or abs(t-58)<.1:
   for j in range(8):
    h=random.randrange(0,H-32);im[h:h+14]=np.roll(im[h:h+14],random.randrange(-43,43),axis=1)
  cv2.putText(im,'CAM  07    /    EAST HALL',(90,130),cv2.FONT_HERSHEY_DUPLEX,.62,(218,227,215),1,cv2.LINE_AA)
  if t%1<.75:cv2.circle(im,(68,123),6,(19,35,244),-1,cv2.LINE_AA)
 if loc==0 or (loc==1 and 5<=t<8):
  pt=vp*glm.vec4(*((2.6,5.72,-11.74,1.) if loc==0 else (1.61,1.41,1.09,1.)))
  x0=int(W*.5*(1+pt.x/pt.w));y0=int(H*.5*(1-pt.y/pt.w))
  if -240<x0<W+240 and 0<y0<H:
   layer=np.zeros((270,480,3),np.uint8)
   for sigma,rgb in [(6,(23,46,195)),(21,(4,16,72)),(53,(3,4,14))]:
    if loc==1:rgb=(rgb[2]*.25,rgb[2]*.68,rgb[2]*1.09)
    y,x=np.ogrid[:270,:480]
    layer=cv2.add(layer,(np.exp(-((x-x0*.375)**2+(y-y0*.375)**2)/(2*sigma**2))[:,:,None]*np.array(rgb)).astype('uint8'))
   im=cv2.add(im,cv2.resize(layer,(W,H)))
 if t>=59.45:im[:]=0
 else:
  grain=rng.integers(0,14 if loc==2 else 9,(H,W),dtype='uint8')
  im=cv2.addWeighted(im,1,cv2.cvtColor(grain,cv2.COLOR_GRAY2BGR),1,-7 if loc==2 else -4)
 im[:84]=0;im[-84:]=0
 return im
if len(sys.argv)==1:
 for j,t in enumerate([5.5,8.5,14,17.5,19.6,21.7,24.5,27,29,32,36,38.8,40.2,42,44.5,45.8,47.7,49.96,51.7,54.6,56,58.7]):cv2.imwrite('s%02d.jpg'%j,render(t))
else:
 for j in range(int(sys.argv[1]),int(sys.argv[2])):
  im=render(j/24)
  if j%24==0:cv2.imwrite('check%04d.jpg'%j,im);print(j,file=sys.stderr)
  sys.stdout.buffer.write(im.tobytes())
