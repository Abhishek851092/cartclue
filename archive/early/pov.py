import os
os.environ['LP_NUM_THREADS']='5'
import numpy as np,cv2,moderngl as gl,glm,random,sys,math,time
from math import sin,cos,pi,radians,atan2,acos
from functools import lru_cache
cv2.setNumThreads(1)
W,H=1280,720
ctx=gl.create_standalone_context(backend='egl')
p=ctx.program(vertex_shader="""#version 330
uniform mat4 vp;uniform mat4 model;
in vec3 pos,n,col;in float mat;out vec3 w,N,C;flat out int M;
void main(){vec4 u=model*vec4(pos,1);w=u.xyz;N=mat3(model)*n;C=col;M=int(mat);gl_Position=vp*u;}""",fragment_shader="""#version 330
in vec3 w,N,C;flat in int M;uniform vec3 eye;uniform float tt;uniform int loc;uniform sampler2D tex;
out vec4 result;
float hash(vec2 p){vec3 p3=fract(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
vec3 light(vec3 u,vec3 rgb,vec3 n,vec3 v,float spec){
vec3 d=u-w;float a=dot(d,d);d=normalize(d);
return rgb*(.1+max(0.,dot(d,n))+spec*pow(max(0.,dot(n,normalize(d+v))),27.))/(.38+a);}
void main(){vec3 n=normalize(N),v=normalize(eye-w);float r=length(eye-w);
vec2 uv=abs(n.y)>.55?w.xz:vec2(abs(n.x)>.55?w.z:w.x,w.y);
float noise=texture(tex,uv*.21).r;
float gr=texture(tex,uv*1.9).r;
vec3 c=C*(.78+.31*noise+.19*gr);
float sp=M==4?3.:.28;
vec3 sky=vec3(.32,.52,.62);
vec3 a=vec3(.095,.14,.19)+max(n.y,0.)*vec3(.12,.19,.24);
vec3 warm=vec3(1.,.39,.135),cold=vec3(.26,.72,1.);
if(loc==0 || w.z>10.){
a+=max(dot(n,normalize(vec3(-.55,.62,-.42))),0.)*vec3(.48,.65,.79);
if(M==2){vec2 q=uv/vec2(1.21,1.55);vec2 f=fract(q);if(f.x>.16&&f.x<.85&&f.y>.21&&f.y<.87){
c=vec3(.033,.075,.11)+vec3(.055,.085,.095)*hash(floor(q));
if(hash(floor(q)+floor(w.xz*.033))>.984){c=vec3(.8,.44,.18);a=vec3(1.);}}}
if(M==3){float x=w.x+(.5-noise)*.85+(.5-gr)*.24;
a+=vec3(.35,.53,.64)*max(0.,1.-abs(x)/7.)+.45*noise;
a+=vec3(4.,.19,.03)*exp(-abs(x-2.6)*3.)*smoothstep(-9.,2.,w.z);
if(abs(abs(w.x)-.14)<.05||abs(abs(w.x)-4.)<.09)c=vec3(.86,.64,.25);
if(abs(w.x)<5.&&fract(w.x*.9)>.44&&abs(w.z+10.)<1.8)c=vec3(.6);}
}else{
sky=vec3(.045,.104,.135);
if(w.z>-.12){
a+=light(vec3(1.65,2.35,2.45),warm*4.,n,v,sp)+light(vec3(-1.22,2.55,6.2),cold*5.,n,v,sp)+light(vec3(.95,1.55,.38),cold*1.25,n,v,sp);
a+=cold*max(0.,w.z-5.)*.48;
}else{
float dx=floor(w.x/4.+.5)*4.;
a+=light(vec3(dx,2.55,-1.6),cold*3.2,n,v,sp)*(.91+.06*sin(tt*23.));
a+=light(vec3(-.88,1.62,-.3),vec3(1.,.14,.035)*1.65,n,v,sp);
a+=light(vec3(3.,1.9,-2.55),warm*2.8,n,v,sp);
sky=vec3(.08,.19,.23);}
if(M==3){float x=w.x+.07*noise+.04*gr;
a+=cold*.7*pow(max(0.,1.-abs(x-round(x/4.)*4.)),3.)+warm*1.4*exp(-abs(x-1.56)*3.);
if(w.z>0.&&fract(uv.x*3.)<.025)c*=.48;}
if(M==5){c*=.65+.45*texture(tex,vec2(uv.x*3.,uv.y*.18)).r;}
if(M==6){c*=.8+.2*step(.5,fract((uv.x+uv.y)*95.));}
a*=.46+.54*smoothstep(0.,.45,w.y+max(n.y,0.));
}
vec3 finalc=c*a+pow(1.-abs(dot(n,v)),4.)*.06*cold;
if(M==1)finalc=C;if(M==6&&C.r>.9)finalc=mix(finalc,vec3(.97,.75,.08),.69);
float fog=1.-exp(-r*(loc==0?.045:.045));finalc=mix(finalc,sky,fog);
result=vec4(finalc,1.);}
""")
tex=ctx.texture((512,512),1,np.random.default_rng(1).integers(0,255,(512,512),dtype='u1').tobytes());tex.build_mipmaps();tex.use()
fb=ctx.simple_framebuffer((W,H),components=4);fb.use();ctx.enable(gl.DEPTH_TEST)
V=glm.vec3;I=glm.mat4(1);X=V(1,0,0);Y=V(0,1,0);Z=V(0,0,1)
def T(x,y,z):return glm.translate(I,V(x,y,z))
def R(a,n=Y):return glm.rotate(I,a,n)
def m3(m):return np.array(m,dtype='f')[:3,:3]
@lru_cache(None)
def shape(k):
 q=[]
 if k==0:
  for i in range(3):
   for s in [-1,1]:
    n=[0]*3;n[i]=s
    for u,v in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:
     a=n[:];a[(i+1)%3]=u;a[(i+2)%3]=v;q.append(a+n)
 else:
  for i in range(k*2):
   for j in range(k):
    for f,h in [(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)]:
     th=pi*(i+f)/k;ph=pi*((j+h)/k-.5);q.append([cos(th)*cos(ph),sin(ph),sin(th)*cos(ph)]*2)
 return np.array(q,'f')
parts=[]
def obj(x,y,z,sx,sy,sz,c,m=0,k=0,tr=I):
 a=shape(k);out=np.empty((len(a),10),'f');sc=np.array([sx,sy,sz],'f')*.5
 out[:,:3]=(a[:,:3]*sc+[x,y,z])@m3(tr).T+np.array(tr[3])[:3];out[:,3:6]=(a[:,3:]/sc)@m3(tr).T;out[:,6:9]=c;out[:,9]=m;parts.append(out)
def ball(x,y,z,sx,sy,sz,c,m=0,tr=I):obj(x,y,z,sx,sy,sz,c,m,7,tr)
def limb(a,b,w,c,m=6,ratio=1):
 d=V(b)-V(a);l=glm.length(d);u=glm.normalize(d);r=glm.mat4_cast(glm.quat(Y,u));ball(0,0,0,w,l+w*.52,w*ratio,c,m,T(*((V(a)+V(b))*.5))*r)
def pack():
 vbo=ctx.buffer(np.vstack(parts));parts.clear();return ctx.vertex_array(p,[(vbo,'3f 3f 3f 1f','pos','n','col','mat')])
def put(g,m=I):
 p['model'].write(m.to_bytes());g.render()
black=(.038,.047,.061);steel=(.27,.32,.35);wall=(.41,.47,.48);white=(.84,.87,.83);red=(1,.08,.018);ice=(.62,.94,1);honey=(1,.73,.33);wood=(.36,.17,.084);tape=(1,.65,.08);suit=(.116,.162,.175)
random.seed(25);rnd=random.uniform
obj(0,-.12,-20,50,.23,130,(.34,.39,.42),3)
for side in [-1,1]:
 obj(8*side,.08,-25,4,.16,115,steel)
 for j in range(15):
  z=13-j*8.4;w=rnd(8,14);h=rnd(19,73);x=side*(9+w*.5+rnd(0,2))
  obj(x,h*.5,z,w,h,8.32,random.choice([steel,(.32,.26,.22),(.27,.34,.37)]),2)
  for u in [-4,-2,0,2,4]:obj(x-side*w*.5,h*.5,z+u,.21,h,.19,steel)
  for y in [4,4.4,8,12,h]:obj(x,y,z,w+.62,.26,8.55,steel)
  obj(9.1*side,2,z,1.,3.9,8.2,black,2)
  if j%2:obj(8.62*side,3.55,z,.05,.085,7.,honey if j%3 else ice,1)
  obj(6.5*side,2.9,z,.12,5.8,.12,black);obj(5.86*side,5.8,z,1.44,.13,.33,black);obj(5.3*side,5.71,z,.5,.06,.3,honey,1)
for z,x in [(-12,2.6),(-39,-2.6)]:
 obj(0,6,z,15,.12,.14,black);obj(x,5.25,z,.62,1.58,.45,(.54,.29,.04))
 for j in range(3):
  ball(x,5.72-.48*j,z+.24,.395,.395,.17,red if j==0 else black,int(j==0))
  obj(x,5.94-.48*j,z+.35,.54,.055,.42,black)
for i in range(14):
 x=random.choice([-4.8,4.9,3.5,-3]);z=-4-i*4.8;tr=T(x,0,z)*R(rnd(-.32,.32));c=(.93,.48,.04) if i%3==0 else steel
 obj(0,.64,0,1.91,.72,4.45,c,tr=tr);obj(0,1.13,0,1.71,.72,2.64,black,tr=tr);obj(0,1.52,0,1.8,.08,2.67,c,tr=tr)
 for s in [-1,1]:
  for j in [-1,1]:
   ball(.93*s,.38,1.43*j,.28,.76,.76,black,tr=tr);obj(.83*s,1.28,1.26*j,.09,.49,.08,c,tr=tr)
  obj(.67*s,.75,2.23,.44,.17,.05,(.44,.028,.01),tr=tr)
 if i%3==0:obj(0,1.68,0,.75,.25,.3,honey,1,tr=tr)
obj(0,30,-80,16,60,15,steel,2)
city=pack()
# apartment 
obj(0,-.1,4,42,.2,22,(.26,.22,.18),3)
obj(0,2.95,4,44,.13,22,steel)
for s in [-1,1]:
 obj(s*2.05,1.46,2.9,.2,2.92,6,wall)
 obj(s*1.35,1.46,0,1.4,2.92,.16,wall)
 obj(s*.69,1.14,0,.09,2.34,.33,wood,5)
 for y in [.1,.94,2.78]:
  obj(s*1.93,y,3,.12,.12,6,wood,5);obj(s*1.33,y,.1,1.21,.12,.09,wood)
 for i in range(12):
  obj(1.91*s,.49,.5*i,.04,.88,.475,wood,5)
 for j in range(3):
  z=1.22+1.8*j
  obj(1.91*s,1.83,z,.09,1.04,.86,black)
  obj(1.855*s,1.83,z,.03,.92,.74,(.44,.36,.25))
  obj(1.832*s,1.83,z,.025,.78,.61,steel,2)
  for v in range(5):obj(1.81*s,1.54,z-.23+v*.11,.013,rnd(.09,.63),.08,black)
obj(0,2.6,0,1.42,.69,.18,wall);obj(0,2.29,0,1.48,.1,.33,wood)
# console table lamp, radio, scattered books
obj(1.52,.82,.61,.73,.09,1.08,wood,5)
for x in [1.23,1.81]:
 for z in [.19,1.01]:obj(x,.41,z,.065,.82,.065,black)
for j in range(4):obj(1.42,.89+j*.051,.82,.44,.045,.28,random.choice([steel,wood,white]),tr=T(.07*j,0,-.11*j)*R(-.052*j))
obj(1.64,1.18,.47,.05,.63,.05,steel)
ball(1.64,.9,.47,.32,.08,.32,black)
for j in range(13):obj(1.64,1.33+j*.027,.47,.48-.012*j,.026,.48-.012*j,honey,1)
for x in [-1.8,-1.62,-1.46]:
 obj(x,.4,.43,.28,.8,.46,wood)
 for j in range(18):limb((x,.76,.43),(x+rnd(-.38,.38),rnd(1,1.83),.43+rnd(-.2,.27)),.059,(.08,.25,.16))
for z in [2,4.7,7.7]:
 obj(0,2.83,z,.86,.08,.26,black);obj(0,2.78,z,.78,.03,.16,ice,1)
obj(1,1.54,.135,.39,.52,.11,black);obj(1,1.6,.196,.326,.27,.021,(.05,.46,.62),1)
for i in range(7):obj(.91+.022*i,1.38,.196,.009,.052,.02,steel)
ball(1.12,1.38,.197,.035,.035,.018,red,1)
# window
obj(0,1.5,10.63,11,3,.2,(.3,.51,.64),1)
for x in np.arange(-4.7,5,.61):obj(x,.76,10.37,.59,rnd(.85,3.2),.3,steel,2)
for x in range(-4,5):obj(x,1.5,9,.055,3,.09,black)
for y in [.26,1.93]:obj(0,y,9,10,.072,.08,black)
obj(-1,.77,8.61,2.7,.12,.66,wood)
for j in range(15):obj(rnd(-2,.12),.88,8.6,.18,.1,.21,black)
for x in [-1.85,-.15]:obj(x,.4,8.6,.1,.8,.12,black)
# exterior hallway
obj(0,1.43,-3.26,45,2.94,.14,(.33,.47,.46))
for s in [-1,1]:obj(11*s,1.46,0,18,2.94,.19,wall)
for x in range(-20,21,4):
 obj(x,2.8,-1.67,1.73,.15,.53,black);obj(x,2.7,-1.67,1.6,.044,.37,ice,1)
 for z in [-.16,-3.13]:
  if x!=0 or z< -1:
   obj(x,1.16,z,1.47,2.32,.16,black)
   obj(x,1.08,z+.09*(-1 if z> -1 else 1),1.24,2.16,.18,(.15,.23,.22),5)
   ball(x+.42,1.07,z+.21*(-1 if z> -1 else 1),.11,.11,.13,honey,4)
 for z in [-.18,-3.08]:
  for y in [.08,.92,2.55]:
   if x or z< -1:obj(x,y,z,4,.064,.1,black)
 for i in range(12):obj(x-1.94+i*.33,.46,-3.11,.043,.87,.16,steel)
for x in [-19,19]:obj(x,1.35,-1.55,.18,2.9,3.4,black)
# outside bell and indicator
obj(-.91,1.46,-.13,.215,.42,.15,black);ball(-.91,1.42,-.209,.093,.093,.035,red,1)
for j in range(5):obj(-.91,1.54+j*.019,-.206,.138,.006,.01,steel)
obj(-1.45,2.2,-.24,.34,.16,.17,red,1)
for side in [-1,1]:
 obj(3.68*side,1.45,7.67,.18,2.91,3.48,wall)
 for y in [.16,.69,1.22,1.75,2.28]:
  obj(3.38*side,y,7.59,.56,.07,2.76,wood)
  for j in range(23):
   h=rnd(.26,.45);obj(3.34*side,y+.035+h/2,6.34+.11*j,.35,h,.098,random.choice([steel,wood,black,white]))
 obj(2.84*side,1.46,6.,1.79,2.92,.12,wall)
apt=pack()
# hinged front door origin at left
obj(.65,1.125,0,1.3,2.25,.108,wood,5)
for s in [-1,1]:
 for x in [.355,.945]:
  for y,h in [(.58,.77),(1.64,.93)]:
   obj(x,y,s*.062,.51,h,.04,black);obj(x,y,s*.079,.472,h-.05,.034,(.26,.12,.061),5)
   obj(x,y,s*.097,.39,h-.13,.015,wood,5)
 obj(1.138,1.08,.113*s,.133,.37,.036,black);ball(1.14,1.06,.156*s,.088,.08,.12,honey,4);obj(1.055,1.06,.2*s,.215,.039,.038,honey,4)
 ball(.65,1.61,.068*s,.059,.059,.057,honey,4)
 obj(.65,1.95,-.084,.29,.133,.043,black)
# brass 7
obj(.65,1.98,-.109,.054,.012,.008,honey);obj(0,0,0,.011,.077,.008,honey,tr=T(.659,1.946,-.109)*R(-.34,Z))
door=pack()
def arm(a,b,d):
 limb(a,b,.135,suit);limb(b,d,.122,suit)
 for f in [.51,.75]:
  a1=glm.mix(V(b),V(d),f);a2=glm.mix(V(b),V(d),f+.023);limb(a1,a2,.133,tape)
def hand(fist=False):
 ball(0,0,0,.095,.069,.13,black)
 for j in range(4):
  xx=(j-1.5)*.021;L=.078-abs(j-1)*.012
  if fist:
   ball(xx,-.003,-.044,.026,.078,.048,suit);ball(xx,-.033,-.02,.025,.03,.058,black)
  else:
   limb((xx,.006,-.033),(xx*1.21,.015,-.042-L*.6),.022,suit)
   limb((xx*1.21,.015,-.042-L*.6),(xx*1.3,-.004,-.04-L),.021,black)
 limb((-.036,-.003,.013),(-.067,-.013,-.032),.029,suit);limb((-.067,-.013,-.032),(-.061,-.03,-.064),.025,black)
 return pack()
fist=hand(True);palm=hand()
def E(t):t=min(1,max(0,t));return t*t*(3-2*t)
def mix(a,b,t):return glm.mix(V(a),V(b),float(t))
def ghost(t):
 step=E((t-18)/4.25);ph=(1-step)*13.6;lift=E((t-22.3)/1.4)
 x=0;y=abs(sin(ph))*.039;z=0
 for s in [-1,1]:
  a=(s*.123,.93+y,0);f=s*sin(ph);b=(s*.12,.54+.05*abs(f),.12-f*.2);d=(s*.13,.12+max(0,s*cos(ph))*.09*abs(f),-.34*f)
  limb(a,b,.19,black);limb(b,d,.151,black);ball(d[0],d[1],d[2]+.04,.18,.19,.32,black)
 ball(0,1.21+y,0,.582,.82,.394,suit,6)
 for j in range(4):ball(0,1.03+.12*j+y,0,.565,.22,.408,suit,6)
 obj(0,1.26+y,.212,.021,.54,.023,black)
 ball(0,1.68+y,0,.43,.53,.446,black);ball(0,1.684+y,.111,.373,.419,.303,(.012,.016,.02),4)
 for s in [-1,1]:
  a=(s*.267,1.482+y,.013);b=(s*.322,1.152+y,.054+.08*s*sin(ph));d=(s*.29,.899+y,.092+.196*s*sin(ph))
  if s==-1:b=mix(b,(-.34,1.22,.25),lift);d=mix(d,(-.28,1.48,.48),lift)
  arm(a,b,d);ball(*d,.132,.177,.122,black)
 return pack()
def cam(t):
 if t<4.9:
  return (1.4-.28*t,1.42+.52*t,5-2*t),(.2+.29*t,3+.37*t,-11),67-t*1.8,0
 if t<10:
  u=t-4.9;yaw=pi-3.14*E((t-8.11)/1.84);a=(.08+.11*u,1.65,6.6+.11*u);return a,V(a)+V(sin(yaw),-.085,-cos(yaw)),67,0
 if t<16.6:
  u=t-10;z=6.4-.58*u;return (.21*sin(u*.86),1.63,z),(0,1.43,0),61-u,1
 if t<19:
  f=E((t-16.6)/2.57);return mix((.354,1.59,2.39),(.996,1.6,.373),f),(.997,1.586,.104),55,1
 if t<25 or t>=58:
  j=E((t-21.9)/2) if t<25 else .7
  return (.56,2.37,-.25),(-.24,1.39,-1.52),76-j*33,0
 if t<31:
  h=E((t-25)/1.15)-E((t-29.45)/1.4);return (.5,1.57,1.63),(.38+.14*h,1.4-.66*h,.06),64-11*h,0
 if t<35:
  u=t-31;return (.08,1.64,1.93-u*.16),(.08,1.52,.07),58-2*u,0
 if t<38.6:
  h=E((t-35)/2.1);return (.13,1.4,.95-.24*h),(.44,1.078,.1),59-12*h,0
 if t<43.8:
  f=E((t-38.6)/5.2);return (.18,1.62,1.11-3.08*f),(.22+1.9*f,1.48,-3.78),69,1
 if t<46.6:
  yaw=1.57+pi*.51*E((t-44.45)/1.54);a=(.12,1.66,-1.91);return a,V(a)+V(sin(yaw),-.08,-cos(yaw)),75,0
 if t<51.8:
  f=E((t-46.6)/2.97);return mix((.11,1.65,-1.89),(-.594,1.62,-.82),f),mix((0,1.47,0),(-.864,1.468,-.124),f),63,1-f
 u=E((t-51.8)/2.6);return (-.235+.1*u,1.597,-1.02+.241*u),(-.09,1.55,.0),65-u*9,0
rng=np.random.default_rng(42)
rain=rng.random((1220,4))
mask=np.mgrid[-1:1:H*1j,-1:1:W*1j];vig=(1.-.24*(mask**2).sum(axis=0)).astype('f');del mask
def frame(t):
 cityshot=t<4.9;feed=19<=t<25 or t>=58
 pos,look,fov,walk=cam(t);pos=V(pos);look=V(look)
 if not feed:
  pos+=V(.012*sin(4*t)+.042*walk*sin(5*t),.009*sin(3*t)+.033*walk*sin(10*t),.008*cos(3*t))
  look+=V(.016*sin(3.62*t),.009*cos(2.6*t),0)
  if 44.6<t<45:pos.y+=.06*sin(t*75)*(45-t)*2.5
 view=glm.lookAt(pos,look,V(.012*sin(t*2.4)+.016*walk*sin(5*t),1,0));vp=glm.perspective(radians(fov),W/H,.022,175.)*view
 p['eye'].value=tuple(pos);p['loc'].value=int(not cityshot);p['tt'].value=t;p['vp'].write(vp.to_bytes())
 fb.clear(.32,.52,.62)
 put(city if cityshot else apt)
 if not cityshot:
  theta=1.55*(E((t-37.58)/2.88)-E((t-43.96)/.69))
  put(door,T(-.65,0,0)*R(theta))
 if feed:
  u=t if t<25 else 24;step=E((u-18)/4.25);gg=ghost(u)
  put(gg,T(-3.82*(1-step),0,-1.4-.58*(1-step))*R(.96*(1-step)))
  gg.release()
 if 25<=t<31 or 35<=t<38.6 or 48.6<t<51.8 or 54.6<t<58:
  close=False;rot=I
  if t<31:
   f=E((t-25.27)/1.4)-E((t-29.34)/1.18)
   elbow=(.83,1.177,1.51);d=mix((.802,.55,1.32),(.463,1.388+.016*sin(5*t),1.148),f);rot=R(.54)*R(.39+.14*sin(3*t),X)*R(.31*sin(4*t),Z)
  elif t<40:
   f=E((t-35.1)/1.93)-E((t-37.51)/1.05)
   elbow=(.72,.865,.966);d=mix((.67,.65,.75),(.462,1.103,.292),f);close=37.034<t<37.92;rot=R(.3)*R(-.28,X)*R(-.37*E((t-37.04)/.48),Z)
  elif t<53:
   f=E((t-48.67)/1.29)-E((t-50.13)/1.08);elbow=(-1.,1.1,-.868);d=mix((-1.06,.83,-.72),(-.914,1.42,-.349),f);rot=R(pi)
  else:
   f=E((t-54.8)/.87);kn=sum(math.exp(-((t-q)/.065)**2) for q in [56,56.26,57.24]);close=True;elbow=(-.54,1.21,-.71);d=mix((-.55,.78,-.61),(-.27,1.52,-.306+.13*kn),f);rot=R(pi)*R(.63-.26*kn,X)
  arm((elbow[0],elbow[1]-.35,elbow[2]),elbow,d);g=pack();put(g);g.release();put(fist if close else palm,T(*d)*rot)
 raw=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape((H,W,3))[::-1]
 img=cv2.cvtColor(raw,cv2.COLOR_RGB2BGR)
 if cityshot or 4.9<=t<8.9:
  for x,y,k,l in rain:
   yy=int((y+t*(1.2+1.28*k))%1*H);xx=int(((x-.22*t*(1.2+1.28*k))%1)*W)
   m=int(k*16+3);cv2.line(img,(xx,yy),(xx-m//4,yy+m),(150,136,110) if cityshot else (104,94,75),1,cv2.LINE_AA)
 # optical diffusion
 sm=cv2.resize(img,(320,180),interpolation=cv2.INTER_AREA)
 bloom=cv2.GaussianBlur(cv2.subtract(sm,(112,112,112,0)),(0,0),5)
 img=cv2.addWeighted(img,1.09,cv2.resize(bloom,(W,H)),.83,-3)
 if feed:
  yellow=cv2.inRange(img,(0,109,146),(87,255,255))
  gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
  img=cv2.merge([cv2.convertScaleAbs(gray,alpha=1.29,beta=7),cv2.convertScaleAbs(gray,alpha=1.22,beta=9),cv2.convertScaleAbs(gray,alpha=.74,beta=4)])
  img[yellow>0]=(47,191,245)
  img[::3]=cv2.multiply(img[::3],(.62,.62,.62,0))
  if t<19.25 or t>59.14:
   for i in range(16):
    h=random.randrange(0,670);img[h:h+13]=np.roll(img[h:h+13],random.randrange(-80,80),axis=1)
  def label(s,x,y):cv2.putText(img,s,(x,y),cv2.FONT_HERSHEY_DUPLEX,.78,(224,232,223),1,cv2.LINE_AA)
  label('CAM 07    /    EAST HALL',95,123);label('03:17:%02d'%int((t-19 if t<25 else t-58+5)+10),1035,609)
  if t%1<.69:cv2.circle(img,(71,115),9,(29,39,247),-1)
 if 31.9<t<34.9:
  for x,txt in [(365,'OPEN IT'),(751,'WALK AWAY')]:
   cv2.putText(img,txt,(x,551),cv2.FONT_HERSHEY_DUPLEX,1.03,(220,240,245),2,cv2.LINE_AA)
  cv2.line(img,(640,511),(640,562),(183,183,183),2);cv2.line(img,(374,587),(374+int(528*(34.9-t)/3),587),(62,168,250),3)
 if 0.2<t<4.55:
  cv2.putText(img,'M A N H A T T A N     /     D A Y   1 0 9 6',(74,602),cv2.FONT_HERSHEY_SIMPLEX,.68,(219,231,243),1,cv2.LINE_AA)
 grain=rng.integers(0,12 if not feed else 32,(H,W),dtype='uint8')
 img=cv2.addWeighted(img,1,cv2.cvtColor(grain,cv2.COLOR_GRAY2BGR),1,-5 if not feed else -15)
 img=cv2.multiply(img,cv2.merge([vig]*3),dtype=cv2.CV_8U)
 img[:74]=0;img[-74:]=0
 if t>59.48:img[:]=0
 return img
if __name__=='__main__':
 if len(sys.argv)==1:
  for i,t in enumerate([1,4,6,11,15.5,18.5,19.1,21,24,27.4,33,37.3,39.7,42,44,46,50,56]):
   cv2.imwrite('test%02d.jpg'%i,frame(t))
 else:
  for f in range(int(sys.argv[1]),int(sys.argv[2])):sys.stdout.buffer.write(frame(f/24).tobytes())
