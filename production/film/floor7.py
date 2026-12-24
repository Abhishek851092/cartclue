from math import exp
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
in vec3 w,N,C;flat in int M;uniform vec3 eye;uniform float tt,bolt;uniform int loc;uniform sampler2DArray tex,decor,lighting;uniform mat4 S;uniform sampler2D face,normal;uniform sampler2D shadow,mirror;uniform bool reflection;out vec4 result;
float hash(vec2 p){vec3 a=fract(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
vec2 envUV(vec3 d){return vec2(atan(d.z,d.x)/6.283185+.5,acos(clamp(d.y,-1.,1.))/3.14159265);}
vec3 env(vec3 dir,float layer){
float base=loc==0?0.:6.;
return texture(lighting,vec3(envUV(dir),base+layer)).rgb*(loc==0?1.:6.7);
}
vec3 lamp(vec3 l,vec3 rgb,vec3 n,vec3 v,float gloss){
vec3 d=l-w;float a=dot(d,d);d=normalize(d);float h=max(0.,dot(n,normalize(d+v)));
return rgb*(.055+max(0.,dot(d,n))+gloss*pow(h,48.))/(.27+a);}
void main(){
if(reflection&&w.y<.012)discard;vec3 n=normalize(N),v=normalize(eye-w);float r=length(eye-w);
vec2 uv=abs(n.y)>.64?w.xz:abs(n.x)>.64?w.zy:w.xy;
int id=7;float scale=2.4;
if(M==2){id=3;scale=2.5;}if(M==3){id=loc==0?0:4;scale=loc==0?4.:2.8;}
if(M==5){id=1;scale=1.55;}if(M==6){id=6;scale=.85;}
if(M==8){id=2;}if(M==9){id=5;scale=.53;}
vec2 aUV=M==5?uv.yx:uv;vec3 tx=texture(tex,vec3(aUV/scale,id)).rgb;
vec3 nm=texture(tex,vec3(aUV/scale,id+8)).xyz*2.-1.;
float detail=dot(tx,vec3(.3,.5,.2));vec3 c=C*(.58+detail*1.22);
if(M==2)c=C*(.32+detail*1.74);
if(M==5)c=mix(c,tx*.82,.52);
if(M==6||M==9)c=C*(.65+detail*1.55);
vec3 U=abs(n.x)>.64?vec3(0.,0.,1.):vec3(1.,0.,0.);
vec3 B=abs(n.y)>.64?vec3(0.,0.,1.):vec3(0.,1.,0.);
n=normalize(n+(U*nm.x+B*nm.y)*(M==4?.05:.56));
if(M>=20){
vec4 t=texture(decor,vec3(C.xy,M-20));
if(t.a<.36 || C.z==3.)discard;
c=t.rgb;
if(dot(n,v)<0.)n=-n;
}
float glint=M==4?5.:M==9?1.6:.18;
vec3 cold=vec3(.41,.75,1.),warm=vec3(1.,.55,.245);
vec3 sky=vec3(.291,.409,.503);
vec3 a=vec3(.12,.16,.19);
if(loc==0){
a+=vec3(.42,.53,.68)*(.26+max(0.,dot(n,normalize(vec3(.38,.85,-.56)))))*(1.+bolt);
if(M==2){
vec2 q=uv/vec2(1.64,3.25);vec2 f=fract(q);
if(f.x>.21&&f.x<.79&&f.y>.23&&f.y<.86){
float b=hash(floor(q));c=vec3(.059,.124,.168)*(.2+1.39*b)+w.y*.0018;
if(b>.933)c=vec3(.81,.55,.285)*(.6+.4*sin(b*170.));
if(abs(f.y-.55)<.014||abs(f.x-.5)<.009||f.y>.831||f.x<.237)c*=.18;
a=vec3(.84);}
}
if(M==3){
float m=texture(tex,vec3(w.xz*.1,7)).r;
float x=w.x+nm.x*.51+nm.y*.26+.029*sin(w.z*61.+tt*4.);
float puddle=smoothstep(.35,.56,m);
c*=.55;
if(abs(abs(w.x)-.115)<.046)c=vec3(.74,.54,.13);
if(abs(w.x)<5.9&&fract(w.x*.88)>.41&&abs(w.z+9.8)<1.32)c=vec3(.69,.67,.6)*detail*1.85;
a=vec3(.39,.46,.57);
c+=vec3(.29,.43,.55)*smoothstep(5.,.25,abs(x))*(.26+puddle+.4*nm.x+.58*bolt);
c+=vec3(1.05,.045,.01)*exp(-abs(x-2.6)*2.8)*(.41+puddle)*(.53+.45*sin(w.z*31.+nm.x*7.));
float sh=length((w.xz-vec2(-2.85,-2.35))*vec2(.84,.38));c*=.08+.92*smoothstep(.81,1.39,sh);
}
if(M==4||M==10){a+=vec3(.46,.59,.69)*pow(max(0.,dot(normalize(vec3(.15,.9,-.3)),reflect(-v,n))),6.);c+=.12*max(n.y,0.);}
if(M==10){
vec3 reflected=reflect(-v,n);
float column=fract(12.*reflected.x+2.*reflected.z);
float pane=fract(18.*reflected.y);
if(column<.18 || pane<.23)c*=.39;
c+=vec3(.08,.148,.21)*smoothstep(-.17,.4,reflect(-v,n).y);}
}else if(loc==1){
sky=vec3(.035,.053,.066);a*=.65;
vec4 h=S*vec4(w,1.);
vec3 m=h.xyz/h.w*.5+.5;
float sha=1.;
if(h.w>0.&&m.x>0.&&m.x<1.&&m.y>0.&&m.y<1.){sha=.0;
for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){
float sm=texture(shadow,m.xy+vec2(j,k)*.00097).r;
sha+=smoothstep(-.00001,.0017,sm+.0012-m.z)/9.;}}
a+=lamp(vec3(1.61,1.41,1.09),warm*.69,n,v,glint)*(.22+.78*sha)*(.89+.047*sin(tt*15.)+.044*sin(tt*25.));
a+=lamp(vec3(-1.31,2.23,2.76),cold*(.85+bolt*3.1),n,v,glint);
a+=lamp(vec3(.93,1.58,.32),cold*.012,n,v,glint);
float stripe=smoothstep(.1,.2,fract(w.y*5.9+w.x*.93+w.z*1.7));
a+=cold*stripe*(.083+.48*bolt);a*=.78+.13*stripe; a*=.78+.28*smoothstep(.0,.33,abs(w.x)-.65); if(M==4)a*=.71;
if(M==3){c+=cold*.42*exp(-abs(w.x)*3.)*exp(-w.z*1.22)+warm*.24*exp(-abs(w.x-1.54)*3.8);}
if(M==5){a*=.55+.24*smoothstep(.1,1.9,w.y);}
}else{
sky=vec3(.052,.078,.119);
a*=.6;
a+=lamp(vec3(.2,2.35,-1.88),cold*2.65,n,v,glint);
a+=lamp(vec3(-1.29,1.89,-.74),vec3(1.,.19,.052)*2.3,n,v,glint);
a+=lamp(vec3(1.35,1.48,-.7),cold*.61,n,v,glint);
a*=.95+.045*sin(41.*tt)-.62*bolt;
if(M==6||M==9){a+=vec3(.37,.53,.68)*pow(1.-abs(dot(v,n)),3.)*.74;}
}
float fog=1.-exp(-r*(loc==0?.038:.034));vec3 finalc=c*a;
if(M==1)finalc=C;
if(M==1&&loc==0&&C.r>.94&&C.g<.2)finalc=vec3(1.,.032,.014);
if(M==2&&loc==0)finalc*=vec3(.74,.79,.89);
if(M==3&&loc==1)finalc*=.67;
if(M>=20&&C.z==2.)finalc=vec3(1.,.88,.42);
if(M>=20&&C.z==4.)finalc=vec3(.51,.81,1.);
if(M==3&&loc==0&&!reflection){
vec2 q=gl_FragCoord.xy/vec2(1280.,720.);
vec2 xy=uv*2.6;
vec2 center=fract(xy)-.5;
float phase=fract(tt*1.91+hash(floor(xy))*10.);
float ring=length(center)-phase*.427;
float ripple=(1.-phase)*exp(-abs(ring)*22.)*sin(ring*119.);
q+=center*ripple*.14;
q+=nm.xy*.064+sin(w.z*114.+tt*12.)*.0007;
float wet=texture(tex,vec3(uv*.112,7)).r;
finalc=mix(finalc*.79,texture(mirror,q).rgb,.18+.57*smoothstep(.33,.58,wet));}

if(M==12)finalc=vec3(.007,.009,.012);
if(M==6&&C.r>.9){
float stripe=texture(tex,vec3(uv*5.,7)).r;
finalc=mix(finalc,vec3(.67,.415,.074),.42)*(.23+stripe*.94);
}
if(loc==2 && (M==6||M==9||M==4)){
float edge=pow(1.-abs(dot(n,v)),2.3);
finalc+=vec3(.094,.147,.202)*edge*(.5+.5*n.x)+vec3(.32,.106,.046)*edge*max(0.,-n.x);
}
if(M==4&&loc==1)finalc*=vec3(.84,.76,.69)*(.55+texture(tex,vec3(uv*4.,7)).r);
if(M==4)finalc+=C*.27*pow(1.-abs(dot(v,n)),2.);
if(M!=1 && M!=12 && !(M>=20 && C.z>1.)){
 float nv=clamp(abs(dot(n,v)),0.,1.);
 vec3 diff=env(n,0.);
 vec3 re=reflect(-v,n);
 float rough=M==4?.24:M==10?.09:M==3?.32:M==9?.52:.77;
 float u=1.+rough*4.;
 vec3 spec=mix(env(re,floor(u)),env(re,ceil(u)),fract(u));
 float fr=.04+.96*pow(1.-nv,5.);
 vec3 tint=loc==0?vec3(.58,.78,.96):loc==2?vec3(.42,.7,.91):vec3(.63,.57,.48);
 finalc+=sqrt(max(vec3(0),spec))*mix(vec3(1),C,M==4?.51:0.)*tint*(fr+.071)*(1.-rough)*.67;
 finalc+=c*tint*sqrt(max(vec3(.001),diff))*(loc==0?.21:.205);
}
if(loc==0){
 if(M==1&&C.g<.18){
 vec2 s=(w.xy-vec2(w.x<0.?-2.6:2.6,5.72))*48.;
 float cells=length(fract(s)-.5);
 finalc=vec3(1.,.067,.018)*(.33+.94*smoothstep(.46,.07,cells))*(1.1-.36*length(s)/9.);}
 float haze=clamp(.03+w.y*.005,.02,.29);
 sky+=haze*mix(vec3(.124,.125,.159),vec3(.47,.46,.46),bolt);
 if(M!=1){float dirt=texture(tex,vec3(uv*1.7,7)).r;
 finalc*=vec3(.57,.62,.67)*(.56+dirt*.95);
 finalc+=vec3(.6,.026,.001)*exp(-length(w-vec3(2.60,5.72,-11.72))*7.6);
 }
}
if(M==16){if(w.y<1.478)discard;
 vec3 albedo=texture(face,C.xy).rgb;
 vec3 bump=texture(normal,C.xy).rgb*2.-1.;
 vec3 nn=normalize(N+vec3(bump.xy*.68,0.));
 float rim=pow(1.-abs(dot(nn,v)),2.);
 float left=max(.0,dot(nn,normalize(vec3(-1.,-.29,.32)))+.09);
 float right=max(.0,dot(nn,normalize(vec3(.97,.23,.61)))+.09);
 float vis=smoothstep(.076,.184,w.z+1.029-.01*(w.y-1.64));
 vec3 hue=left*vec3(1.18,.48,.25)+right*vec3(.45,.83,1.32);
 float under=1.-smoothstep(1.68,1.80,w.y);
 finalc=albedo*(.091+hue*(.13+.57*under)*(.51+.49*vis))+.033*rim*hue;
 finalc+=vec3(.34,.5,.66)*pow(max(0.,dot(nn,normalize(vec3(.53,.2,1.)))),30.)*.095;
 finalc*=.94+.036*sin(41.*tt)-.61*bolt;
}
if(loc!=0 && w.z<-.23 && M!=1 && M!=16){
 float pool=pow(.5+.5*cos(w.x*1.5708),2.);
 float blink=1.-.48*exp(-pow(abs(tt-40.76)*19.,2.))-.37*exp(-pow(abs(tt-41.04)*32.,2.));
 if(w.z< -2.6||abs(w.x)>1.8||w.y<.2){
 finalc=finalc*.36+c*vec3(.28,.55,.71)*(.12+.95*pool)*blink*(.35+.57*w.y);
 if(w.y<.2) finalc+=vec3(.056,.119,.15)*pool*exp(-abs(w.z+1.6)*2.);
 }
 fog=1.-exp(-r*.049);
}
if(loc!=0 && M==1 && w.z<-.14 && C.g<.18)finalc*=tt>49.94&&tt<50.34?.32:1.;
if(M==16) finalc*=.46+.57*(1.-smoothstep(1.56,1.76,w.y));
if(loc==1&&M==4&&w.y<.93&&w.y>.9)finalc=finalc*.38+vec3(.105,.068,.03);
if(loc==2 && w.z>-.36 && M!=1)finalc*=vec3(.48,.56,.66);
if(loc==2 && w.z>-.32 && M==4)finalc*=.52;

if(w.y<.035 && abs(w.x)<.72){
 float xx=w.x/(1.+.58*w.z);
 float ramp=smoothstep(13.16,13.91,tt);
 float foot=smoothstep(.064,.086+w.z*.065,abs(xx+.171-.034*sin(tt*4.4)))*smoothstep(.057,.078+w.z*.069,abs(xx-.191+.94*(1.-ramp)));
 float strength=exp(-w.z*2.18)*(1.-smoothstep(.52,.68,abs(xx)));
 if(M==1) finalc=vec3(.8,.94,1.12)*foot;
 else finalc=finalc*.36+vec3(.38,.68,.91)*strength*(.069+foot*.89)*(.54+texture(tex,vec3(w.xz*2.,4)).r);
}
result=vec4(mix(finalc,sky,fog),1.);}
""")
names=['asphalt_02','dark_wood','blue_plaster_weathered','dark_brick_wall','dark_wooden_planks','denim_fabric','fabric_leather_01','grey_plaster']
tex=ctx.texture_array((1024,1024,16),3,b''.join(cv2.imread(f+s+'.jpg')[:,:,::-1].tobytes() for s in ('Diffuse','nor_gl') for f in names));tex.build_mipmaps();tex.use(0)
# Filament image-based lighting
maps=[]
for env in ['berlin','night']:
 for file in ['amb/'+env+'/irradiance.hdr']+['ibl/'+env+'/m%d.hdr'%j for j in range(5)]:
  buf=cv2.imread(file,-1)
  maps.append(cv2.resize(buf,(512,256))[:,:,::-1].astype('f2').tobytes())
illum=ctx.texture_array((512,256,12),3,b''.join(maps),dtype='f2')
illum.filter=(gl.LINEAR,gl.LINEAR);illum.use(6);p['lighting'].value=6

color=ctx.texture((W,H),3);dep=ctx.depth_texture((W,H));dep.compare_func='';fb=ctx.framebuffer([color],dep);fb.use();ctx.enable(gl.DEPTH_TEST)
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
black=(.046,.052,.054);steel=(.27,.32,.35);wall=(.41,.47,.48);white=(.84,.87,.83);red=(1,.08,.018);ice=(.62,.94,1);honey=(1,.73,.33);wood=(.36,.17,.084);tape=(1,.65,.08);suit=(.065,.079,.091)
random.seed(25);rnd=random.uniform
for z,x in [(-12,2.6),]:
 obj(0,6.13,z,15,.12,.14,black);obj(x,5.25,z,.62,1.58,.45,(.28,.164,.047))
 for j in range(3):
  ball(x,5.72-.48*j,z+.24,.395,.395,.17,red if j==0 else black,int(j==0))
  pass
def surface(P,col,m=0,tr=I):
 a,b,_=P.shape;nn=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-12)
 flip=np.sum(nn*(P-P.mean(axis=(0,1))),axis=2).mean()
 if flip<0:nn=-nn
 out=np.zeros((a,b,10),'f');out[:,:,:3]=P@m3(tr).T+np.array(tr[3])[:3];out[:,:,3:6]=nn@m3(tr).T;out[:,:,6:9]=col;out[:,:,9]=m
 ii=np.arange(a*b).reshape(a,b)[:-1,:-1].ravel()
 parts.append(out.reshape(-1,10)[(ii[:,None]+[0,1,b,1,b,b+1]).ravel()])
def loft(rows,col,m=0,tr=I,fold=0,ns=44,ex=1):
 th=np.linspace(0,2*pi,ns+1)[None,:];y,rx,rz,dz=np.array(rows).T[:,:,None]
 f=1+fold*(np.cos(th*9+y*32)*.58+.34*np.sin(5*th-y*41)+.28*np.sin(14*th+y*26))
 def powr(a):return np.sign(a)*abs(a)**ex
 surface(np.stack([rx*f*powr(np.cos(th)),y+th*0,dz+rz*f*powr(np.sin(th))],-1),col,m,tr)
def cyl(radius,height,c,m,tr):
 loft([(-height*.5,.0001,.0001,0),(-height*.49,radius,radius,0),(height*.49,radius,radius,0),(height*.5,.0001,.0001,0)],c,m,tr,ns=24)
# street furniture, traffic signal, rain gutters, cabling, railings
for z in [-12]:
 x=2.6 if z==-12 else -2.6
 for k in [-1,1]:
  cyl(.097,6.24,steel,4,T(6.22*k,3.12,z))
  cyl(.187,.47,black,0,T(6.22*k,.24,z))
 for y in [6.31,6.56]:
  for j in range(41):
   def q(j):
    u=j/41;return V(-8.7+17.4*u,y+.92*(2*u-1)**2,z+.26*sin(pi*u))
   v=q(j+1)-q(j)
   obj(0,0,0,.02,glm.length(v)+.009,.02,black,tr=T(*((q(j)+q(j+1))*.5))*glm.mat4_cast(glm.quat(Y,glm.normalize(v))))
 for j in range(3):
  y=5.72-.48*j
  for r,z1 in [(.239,.24),(.216,.27),(.194,.284)]:
   cyl(r,.043,(.085,.093,.102) if r>.195 else red if j==0 else black,1 if j==0 and r<.195 else 0,T(x,y,z+z1)*R(pi/2,X))
  for k in range(4):
   ball(x+(-.254 if k%2 else .254),y+(.197 if k<2 else -.197),z+.239,.029,.029,.017,steel,4)
  # curved visor
  th=np.linspace(-.24,pi+.24,43)
  surface(np.array([[x+.246*np.cos(th),y+.246*np.sin(th),np.full_like(th,z+.259+d)] for d in [0,.18,.325]]).transpose(0,2,1),black)
# Additional overhead electrical lines
for k in range(5):
 for j in range(62):
  def wire(u):
   return V(-22+u*44,7.6+k*.43+(.22+.1*k)*(2*u-1)**2-1.71*sin(u*pi),-18-k*3.21+(u-.5)*(k*6-12))
  q0=wire(j/62);v=wire((j+1)/62)-q0
  obj(0,0,0,.024,glm.length(v)+.012,.024,black,tr=T(*(q0+v*.5))*glm.mat4_cast(glm.quat(Y,glm.normalize(v))))
for k in range(4):
 for j in range(13):
  angle=rnd(-.22,pi+.22);x=2.6+.246*cos(angle);y=5.72-k*.48+.246*sin(angle)
  if k<3:ball(x,y,-11.41,.005,rnd(.007,.021),.006,steel,4)
city=pack()
# GroundProjectedEnv from pmndrs three-stdlib, adapted to the OpenGL camera
src=open('ground.ts').read()
fn=src[src.index('float diskIntersect'):src.index('#include <common>')].replace('vec3 project()','vec3 project(vec3 vWorldPosition)')
bg=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){vec2 p=vec2(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1);gl_Position=vec4(p,.99999,1);uv=p;}""",fragment_shader="""#version 330
in vec2 uv;out vec4 color;uniform mat4 inv;uniform vec3 cameraPosition;uniform float flash,t;uniform sampler2D pano;
const float radius=57.,height=4.7;
"""+fn+"""
void main(){
 vec4 s=inv*vec4(uv,.5,1.);
 vec3 ray=normalize(s.xyz/s.w-cameraPosition);
 vec3 u=normalize(project(ray));
 vec2 q=vec2(.644+atan(u.x,-u.z)/6.283185,acos(u.y)/3.141593);
 vec3 hdr=texture(pano,q).rgb;
 float l=dot(hdr,vec3(.33,.51,.16));
 vec3 c=mix(hdr,vec3(l),.63);
 c=pow(max(c,vec3(0)),vec3(.55))*vec3(.50,.68,.79);
 float fog=.38*exp(-abs(ray.y+.026)*11.)+.07;
 c=mix(c,vec3(.38,.52,.63),fog);
 c*=.87+.74*flash;
 color=vec4(c,1);
}""")
bgquad=ctx.vertex_array(bg,[])
hdr=cv2.imread('city.hdr',-1)
pano=ctx.texture((8192,4096),3,hdr[:,:,::-1].astype('f2').tobytes(),dtype='f2');del hdr
pano.use(9);bg['pano']=9

obj(0,-.1,4,42,.2,22,(.26,.22,.18),3)
obj(0,2.95,4,44,.13,22,steel)
for s in [-1,1]:
 obj(s*2.05,1.46,2.9,.2,2.92,6,wall,8)
 obj(s*1.35,1.46,0,1.4,2.92,.16,wall,8)
 obj(s*.69,1.14,0,.09,2.34,.33,wood,5)
 for y in [.1,.94,2.78]:
  obj(s*1.93,y,3,.12,.12,6,wood,5);obj(s*1.33,y,.1,1.21,.12,.09,wood)
 for i in range(12):
  obj(1.91*s,.49,.5*i,.04,.88,.475,wood,5)
 for j in range(1,3):
  z=1.22+1.8*j
  obj(1.91*s,1.83,z,.09,1.04,.86,black)
  obj(1.855*s,1.83,z,.03,.92,.74,(.44,.36,.25))
  obj(1.832*s,1.83,z,.025,.78,.61,steel,2)
  for v in range(5):obj(1.81*s,1.54,z-.23+v*.11,.013,rnd(.09,.63),.08,black)
obj(0,2.6,0,1.42,.69,.18,wall,8);obj(0,2.29,0,1.48,.1,.33,wood)
import trimesh
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation,RotationSpline
imgmap={};imgs=[]
def asset(key,x,y,z,sc=1,rot=0):
 s=trimesh.load(key+'/'+key+'.gltf',process=False)
 rotm=m3(R(rot))
 for m in s.dump():
  mat=m.visual.material
  name=mat.name
  if mat.baseColorTexture is None:continue
  if name not in imgmap:
   imgmap[name]=len(imgs)
   img=np.array(mat.baseColorTexture.convert('RGBA'));imgs.append(cv2.resize(img,(1024,1024))[::-1].tobytes())
  v=np.empty((len(m.vertices),10),'f');v[:,:3]=m.vertices@rotm.T*sc+[x,y,z];v[:,3:6]=m.vertex_normals@rotm.T;v[:,6:8]=m.visual.uv
  v[:,8]=2 if name.endswith('flame') else (3 if name.endswith('glass') and key.startswith('vintage') else 4 if name.endswith('glass') else 0)
  v[:,9]=20+imgmap[name];parts.append(v[m.faces.ravel()])
asset('vintage_radio_transceiver',1.18,.901,.752,1.03,-.57)
asset('vintage_oil_lamp',1.61,.9,1.09,1.01)
asset('potted_plant_02',-1.31,.014,.89,1.64,-1.)
asset('wooden_bookshelf_worn',-1.62,0,2.56,1.12,pi/2)
asset('vintage_cabinet_01',1.617,0,2.98,1,-pi/2)
asset('industrial_wall_lamp',.988,1.968,-3.135,.84,0)
asset('industrial_wall_lamp',-.963,1.968,-3.135,.84,0)
ball(1.61,1.419,1.09,.031,.083,.031,(1.,.93,.59),1)
for rr in [.024,.028]:
 for j in range(2):cyl(rr,.005,honey,4,T(1.61,1.383+.301*j,1.09))
at=ctx.texture_array((1024,1024,len(imgs)),4,b''.join(imgs));at.build_mipmaps();at.use(3);p['decor']=3
# desk with shaped wood panels
obj(1.435,.862,.784,1.06,.075,1.275,wood,5)
for y in [.77,.28,.12]:obj(1.45,y,.768,.97,.066,1.18,wood,5)
for x in [.99,1.86]:
 for z in [.241,1.29]:
  loft([(.01,.036,.036,0),(.054,.06,.06,0),(.102,.046,.046,0),(.16,.038,.038,0),(.286,.051,.051,0),(.35,.04,.04,0),(.65,.064,.064,0),(.71,.053,.053,0),(.89,.048,.048,0)],wood,5,T(x,0,z))
for j in range(65):
 x=.98+rnd(-.08,.27); z=rnd(.239,1.3); b=rnd(.018,.068)
 obj(0,0,0,.021,.121,b,random.choice([wood,black,steel,wall]),tr=T(1.01,.372,z)*R(rnd(-.135,.135),X))
# natural brass fittings & cables
for j in range(6):
 x=.983-.031*j;obj(x,1.41,.147,.012,.044,.006,black)
for x in [-.85,.86]:
 for y in [.11,.168,2.479,2.55,2.615]:obj(x,y,.122,.08,.025,.072,wood,5)
for j in range(6):
 x=-1.42+j*.116;obj(0,0,0,.092,.069,.003,(.69,.62,.47),tr=T(x,1.896+rnd(-.043,.056),.093)*R(rnd(-.15,.15),Z))
for j in range(12):
 obj(0,0,0,.24,.002,.29,wall,tr=T(rnd(-1,1),.004+j*.0004,rnd(.22,2.88))*R(rnd(-1.4,1.4)))
# exterior hallway
obj(0,1.43,-3.26,45,2.94,.14,(.33,.47,.46))
for s in [-1,1]:obj(11*s,1.46,0,18,2.94,.19,wall,8)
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

for s in [-1,1]:
 for u in range(4):
  obj((.69+.034*u)*s,1.17,.147-.016*u,.043,2.34+.069*u,.065,wood,5)
  obj(0,2.33+u*.034,.147-.016*u,1.54,.038,.056,wood,5)
obj(0,.016,.088,1.28,.024,.046,ice,1)
for j in range(7):
 obj(-1.79,.13,1.74+.24*j,.19,.26,.19,wood,5)
for x in np.arange(-1.8,2,.068):obj(x,2.77,-1.66,.02,.05,.49,black)
# key and keyring
for j in range(40):
 a=j*2*pi/40
 ball(1.066+.028*cos(a),.906,1.18+.028*sin(a),.006,.004,.006,steel,4)
for j in range(2):
 m=T(1.066,.906+j*.005,1.197)*R(.64-j*.83)
 cyl(.017,.004,honey,4,m)
 obj(0,0,.044,.014,.004,.065,honey,4,tr=m)
 for k in range(5):obj(.009,0,.046+.006*k,.009+.004*sin(k*2),.004,.004,honey,4,tr=m)
for j in range(14):
 z=-.42-j*.18
 for x in [-8,6]:obj(x,1.46,z,.05,2.85,.043,black)
for side in [-1,1]:
 for y in [2.56,2.65,2.74]:
  cyl(.035,33,steel,4,T(0,y,-1.62+side*1.22)*R(pi/2,Z))
for j in range(36):
 x=rnd(-9,9);z=rnd(-3,-.19)
 obj(0,0,0,rnd(.08,.17),.001,rnd(.12,.27),wall,tr=T(x,.006,z)*R(rnd(-2,2)))
for j in range(2):
 cyl(.011,.008,steel,4,T(-.91,1.28+j*.36,-.207)*R(pi/2,X))
for r in [.068,.056]:
 cyl(r,.015,steel if r>.06 else black,4,T(-.91,1.42,-.202)*R(pi/2,X))
apt=pack()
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
for j in range(26):
 a=j/25;ball(1.20+.226*a,1.42-.064*sin(a*pi),.154,.035,.015 if j%2 else .031,.017,honey,4)
for x in [1.195,1.444]:obj(x,1.42,.125,.073,.095,.057,honey,4)
for r,z in [(.047,.09),(.039,.108),(.032,.119),(.021,.126)]:
 cyl(r,.013,honey if r>.022 else black,4,T(.65,1.61,z)*R(pi/2,X))
for x in [.37,.93]:
 for y in [.58,1.64]:
  for k in range(3):
   obj(x,y,.101+k*.003,.392-.023*k,(.645 if y<1 else .807)-.023*k,.012,wood,5)
for j in range(12):
 a=pi*j/6
 ball(.65+.042*cos(a),1.61+.042*sin(a),.102,.004,.004,.004,black)
for radius,zz,cc in [(.058,-.11,(.29,.196,.094)),(.047,-.12,(.09,.071,.052)),(.038,-.13,(.33,.218,.126)),(.031,-.138,(.034,.046,.06)),(.019,-.143,(.042,.081,.097))]:
 cyl(radius,.013,cc,4 if radius>.033 else 9,T(.65,1.61,zz)*R(pi/2,X))
ball(.657,1.62,-.151,.006,.005,.002,ice,1)
door=pack()
def E(t):t=min(1,max(0,t));return t*t*(3-2*t)
def mix(a,b,t):return glm.mix(V(a),V(b),float(t))
jacket=(.097,.128,.144);rubber=(.061,.067,.069)
# Rain shell, folds and zip
rows=[(.745,.253,.157,0),(.77,.29,.166,0),(.798,.29,.16,0),(.834,.27,.161,0),(.91,.26,.15,0),(1,.262,.156,0),(1.04,.247,.146,0),(1.096,.232,.146,0),(1.14,.249,.15,0),(1.185,.231,.142,0),(1.245,.244,.153,0),(1.286,.252,.153,0),(1.324,.254,.165,0),(1.38,.268,.148,0),(1.424,.282,.145,0),(1.46,.263,.127,0),(1.502,.189,.119,0),(1.533,.124,.107,0)]
def coat(t,m):
 h=np.linspace(.745,1.533,45)[:,None];th=np.linspace(0,2*pi,49)[None,:]
 H,A,B,_=np.array(rows).T
 l=fabric[min(155,max(0,round((t-8.5)*24)))]
 d=np.c_[l,l[:,0]]*np.abs(np.cos(th))+.006*np.sin(6*th+h*40)*np.cos(th)+.005*np.cos(13*th-17*h)
 a=np.interp(h,H,A)+d;b=np.interp(h,H,B)+d+.005*np.sin(t*4)*np.sin((h-.745)*4)
 surface(np.stack([a*np.cos(th),np.broadcast_to(h,d.shape),b*np.sin(th)],2),jacket,6)
 put(pack(),m)
for row,other in zip(rows,rows[1:]):
 y,_,z,_=row;Y1,_,z1,_=other
 limb((0,y,z+.009),(0,Y1,z1+.009),.017,rubber,9)
for j in range(47):
 y=.81+j*.014; z=np.interp(y,np.array(rows)[:,0],np.array(rows)[:,2]);obj(0,y,z+.022,.012,.004,.002,steel,4)
for s in [-1,1]:
 limb((s*.094,1.47,.143),(s*.102,1.205,.177),.009,black,9)
 ball(s*.102,1.2,.177,.016,.041,.017,steel,4)
 limb((s*.10,.896,.157),(s*.208,1.067,.099),.028,rubber,9)
 limb((s*.134,1.432,.115),(s*.277,1.39,.029),.012,steel,6)
 for j in range(3):ball(s*.166,1.31+.019*j,.133,.044,.009,.009,steel)
 limb((s*.12,.846,0),(s*.132,.421,.01),.193,black)
 limb((s*.132,.45,.01),(s*.16,.11,.024),.156,black)
 ball(s*.16,.084,.083,.172,.185,.32,rubber,9)
torso=pack()
# double shell hood, opening faces +Z
loft([(1.408,.17,.17,0),(1.44,.215,.205,0),(1.49,.205,.19,0),(1.6,.163,.123,-.001),(1.74,.165,.131,0),(1.793,.139,.128,0),(1.837,.093,.091,0),(1.853,.02,.017,0)],suit,6,fold=.044)
q=np.linspace(0,2*pi,89)[None,:];f=np.linspace(0,1,17)[:,None]
xx=np.cos(q)*(.108+.061*f)*(1+.035*np.sin(7*q+f*6))
yy=1.636+(.155+.061*f)*np.sin(q)+.006*np.sin(4*q-f*4)
zz=.233-f**2*.19+.023*np.sin(q)+.022*np.sin(4*q+f*4)
surface(np.stack([xx,yy,zz],-1),suit,6)
# tailored hood return and soft neck gaiter
surface(np.stack([xx[0:1]*(1-f*.18),1.63+(yy[0:1]-1.63)*(1-f*.13),zz[:1]-.158*f],-1),(.021,.023,.026),6)
for j in range(88):
 limb((xx[0,j],yy[0,j],zz[0,j]),(xx[0,j+1],yy[0,j+1],zz[0,j+1]),.007,rubber,9)
human=trimesh.load('head.glb',process=False).to_geometry()
v=np.zeros((len(human.vertices),10),'f')
v[:,:3]=human.vertices*.053+[0,1.587,.126]
v[v[:,1]<1.497,0]*=.59;v[v[:,1]<1.497,2]*=.55
v[:,3:6]=human.vertex_normals
v[:,6:8]=human.visual.uv
v[:,9]=16
import igl,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from pygltflib import GLTF2
def drawmesh(arr,faces,mat):
 arr[:,3:6]=igl.per_vertex_normals(arr[:,:3].astype(float),faces)
 parts.append(arr[faces.ravel()]);put(pack(),mat)
facebuf=v.copy()
faces=human.faces.astype(np.int64)
pts=np.array(human.vertices)
x,y,z=pts.T
def weight(a,b,c,d):
 return np.exp(-((abs(x)-a)/c)**2-((y-b)/d)**2)*np.clip(z,0,1)
L=igl.cotmatrix(pts,faces)
D=spsolve((sp.eye(len(x))-.52*L).tocsc(),np.stack([weight(.48,1.95,.39,.21),weight(.61,1.57,.36,.17),weight(.41,.51,.31,.19),weight(0,.10,.78,.33)],1))
def expression(t,m):
 a=facebuf.copy()
 blink=sum(exp(-((t-u)/.076)**2) for u in [9.29,10.65,11.81])
 scowl=E((t-9.21)/.53)-E((t-10.7)/.6)
 smile=E((t-11.31)/.73)
 a[:,1]+=D@np.array([-.012*scowl+.004*smile,-.006*blink,.012*smile,-.005*scowl])
 a[:,0]+=.004*np.sign(x)*D[:,2]*smile
 a[:,2]+=.003*D[:,0]*scowl
 drawmesh(a,faces,m)
g=GLTF2().load('right.glb');blob=g.binary_blob()
def acc(i):
 a=g.accessors[i];buf=g.bufferViews[a.bufferView]
 return np.frombuffer(blob,{5126:'f',5123:'H',5121:'B'}[a.componentType],offset=(buf.byteOffset or 0)+(a.byteOffset or 0),count=a.count*{'VEC3':3,'VEC4':4,'SCALAR':1}[a.type]).reshape(a.count,-1)
joints=-np.array([n.translation for n in g.nodes[:25]])[:,::-1]
hp=-acc(0)[:,::-1]-joints[0];joints-=joints[0].copy()
indices=acc(3);weights=acc(4);hf=acc(5).reshape(-1,3).astype(np.int64)
def hand(t,m,other=False,press=False):
 frac=.34 if other else .22+.78*E((t-9.22)/.67)-.36*E((t-11.65)/.54) if t<12.25 else .79-.68*E((t-12.83)/.82)+.32*E((t-13.81)/.56)
 h=hp.copy()
 for k in [5,10,15,20]:
  bend=np.clip(frac+.05*(k/5-2)+.04*sin(6*t+k),0,1)
  if press and k==5:bend=.035
  for u,ang in [(3,1.01),(2,1.83),(1,1.68)]:
   w=((indices>=k+u)&(indices<k+5))*weights
   pivot=joints[k+u]
   h+=(Rotation.from_rotvec([ang*bend,0,0]).apply(h-pivot)+pivot-h)*w.sum(1)[:,None]
 for k in [3,2,1]:
  w=((indices>=k)&(indices<=4))*weights
  h+=(Rotation.from_rotvec([-.18*frac,.35*frac,.46*frac]).apply(h-joints[k])+joints[k]-h)*w.sum(1)[:,None]
 arr=np.zeros((len(h),10),'f');arr[:,:3]=h*[(-1 if other else 1)*1.22,1.06,1.29];arr[:,6:9]=(.104,.092,.077);arr[:,9]=9
 drawmesh(arr,hf,m)
fabric=np.load('cloth6.npy')
def drape(t,a,b):
 d=b-a
 frame=fabric[min(155,max(0,round((t-8.5)*24)))]
 h=np.linspace(0,1,45)[:,None];th=np.linspace(0,2*pi,49)[None,:]
 r=.095-.047*h+.004*np.sin(28*h+3*th)+.004*np.cos(43*h-2*th)+.003*np.sin(9*th+4*h)+np.c_[frame,frame[:,0]]
 grid=np.stack([r*np.cos(th),np.broadcast_to(h*float(glm.length(d)),r.shape),r*np.sin(th)],2)
 for lo,hi,col in [(0,19,jacket),(19,23,tape),(23,27,jacket),(27,31,tape),(31,42,jacket),(42,44,rubber)]:
  surface(grid[lo:hi+1],col,6)
 put(pack(),T(*a)*glm.mat4_cast(glm.quat(Y,glm.normalize(d))))

for idx,path in enumerate(['face','normal']):
 img=cv2.imread(path+'.jpg')
 mp=ctx.texture((img.shape[1],img.shape[0]),3,img[::-1,:,::-1].tobytes());mp.build_mipmaps();mp.use(7+idx);p[path]=7+idx
 globals()['tex'+path]=mp
for j in range(6):
 r=.158+j*.003
 loft([(1.435+j*.012,r,.161,.052),(1.447+j*.012,r+.003,.174,.051),(1.454+j*.012,r-.006,.151,.052)],jacket,6,fold=.032)
for j in range(3):
 loft([(1.423+j*.027,.164,.169,.051),(1.454+j*.027,.17,.169,.066),(1.473+j*.027,.153,.153,.066)],(.053,.068,.075),6,fold=.066)
hood=pack()
def sleeve(fore):
 row=[]
 for j in range(28):
  h=j/27;r=(.097-.035*h if fore else .109-.027*h)+.0038*sin(j*1.43+.8*sin(j*.81))+.0029*sin(.73*j)
  row.append((h,r,r*1.02,0))
 loft(row,jacket,6,fold=.065,ns=36)
 if fore:
  for h in [.44,.633]:
   r=.104-.034*h
   loft([(h,r,r,0),(h+.06,r-.001,r-.001,0),(h+.105,r-.002,r-.002,0)],tape,6,fold=.024)
  cyl(.066,.14,black,9,T(0,.954,0))
 return pack()
ball(0,0,0,.207,.195,.205,jacket,6);caparm=pack()
ball(0,0,0,.175,.171,.175,jacket,6);pad=pack()
upper=sleeve(False);lower=sleeve(True)
# curled fingers with padded knuckle plates
ball(0,.062,0,.115,.14,.085,rubber,9)
for j in range(4):
 x=(j-1.5)*.026;h=.126-.008*abs(1-j)
 limb((x,.046,-.017),(x,h,-.015),.03,rubber,9)
 limb((x,h,-.014),(x,h,.028),.029,jacket,9)
 limb((x,h,.03),(x,h-.043,.038),.027,rubber,9)
 ball(x,h-.022,.049,.024,.034,.013,suit,9)
 for u in range(3):limb((x-.009,h-.004-u*.004,.045),(x+.009,h-.004-u*.004,.045),.003,black,9)
limb((.048,.034,.021),(.045,.065,.053),.036,rubber,9);limb((.045,.065,.053),(-.011,.073,.06),.03,rubber,9)
cyl(.055,.048,black,9,I)
glove=pack()
def seg(group,a,b):
 d=b-a;put(group,T(*a)*glm.mat4_cast(glm.quat(Y,glm.normalize(d)))*glm.scale(I,V(1,glm.length(d),1)))
def actor(t):
 f=E((t-8.36)/1.08);rise=E((t-9.15)/.91);hit=sum(exp(-((t-b)/.068)**2) for b in (10.25,10.53,11.53))
 root=T(-.69*(1-f),.017*sin(10*t)*(1-f)+.005*sin(5*t),-1.014-.63*(1-f)+.046*hit)*R(.55*(1-f)+.043*sin(t*3.4))
 put(torso,root);put(hood,root*T(0,1.5,0)*R(.22*(1-rise)-.066*rise,X)*R(.066*sin(4*t))*T(0,-1.5,0))
 for s in [-1,1]:
  a=V(.249*s,1.397,0);b=V(.312*s,1.1,.02);d=V(.274*s,.836,.119+.09*s*(1-f))
  if s==-1:
   b=mix(b,(-.302,1.292+.092*hit,.281),rise);d=mix(d,(-.151,1.551+.061*hit,.456+.112*hit),rise)
  a,b,d=[V(root*glm.vec4(q,1)) for q in (a,b,d)]
  seg(upper,a,b);seg(lower,b,d);put(glove,T(*d)*R((pi*(1-rise)+.36*rise-.48*hit) if s==-1 else pi,X)*R(.28*s))
# first-person sleeve
def selfhand(t):
 f=E((t-12.35)/1.17)
 a=V(.44,1.01,1.34);b=V(.34,1.192,.989);d=mix((.34,.81,.833),(-.041,1.324+.016*sin(t*5),.672),f)
 seg(upper,a,b);drape(t,b,d);hand(t,T(*d)*R(.39+.25*f)*R(-.72+.54*f,X)*R(.41+.18*cos(5*t),Z))
finish=ctx.program(vertex_shader="""#version 330
out vec2 uv;void main(){vec2 p=vec2(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1);gl_Position=vec4(p,0,1);uv=p*.5+.5;}""",fragment_shader="""#version 330
in vec2 uv;out vec4 outputColor;uniform sampler2D pic,depth;uniform float foc;uniform int indoor;
float z(vec2 u){return .021/(1.00012-texture(depth,u).r);}
void main(){
float d=z(uv);vec2 asp=vec2(.5625,1.);float occ=0.;
float radius=indoor==0?.012:.022;
float blur=min(.007,abs(1./d-1./foc)*(indoor==0?.012:.0048));
vec3 sum=texture(pic,uv).rgb*2.;
vec2 v=vec2(1.,0.);
for(int j=1;j<=14;j++){
v=mat2(-.737,.676,-.676,-.737)*v;
vec2 off=v*asp*float(j)/14.;
float diff=d-z(uv+off*radius);
occ+=smoothstep(.003,.04,diff/d)*(1.-smoothstep(.046,.47,diff/d));
sum+=texture(pic,uv+off*blur).rgb;}
vec3 c=sum/16.;
c*=max(.36,1.-occ*.074);
c*=1.04-.92*dot(uv-.5,uv-.5);
c=pow(max(vec3(.0),c),vec3(.89,.902,.911));
outputColor=vec4(c,1.);}
""")
finish['pic']=1;finish['depth']=2;final=ctx.simple_framebuffer((W,H));quad=ctx.vertex_array(finish,[])
rng=np.random.default_rng(1)
rainprog=ctx.program(vertex_shader="""#version 330
uniform float t;uniform mat4 VP;in vec4 point;out float a;
void main(){vec3 v=point.xyz;v.y=mod(v.y-t*8.,12.)-1.;v.x+=v.y*.156;
v+=point.w*vec3(.025,.16,.0);gl_Position=VP*vec4(v,1);a=.087*(-point.z/36.+.38)*(.5+.5*point.w);}
""",fragment_shader="""#version 330
in float a;out vec4 c;void main(){c=vec4(.77,.88,.99,a);}""")
rain=np.repeat(rng.uniform([-12,0,-37],[12,12,-4],(21000,3)),2,axis=0)
rv=ctx.buffer(np.c_[rain,np.arange(len(rain))%2].astype('f'))
rainmesh=ctx.vertex_array(rainprog,[(rv,'4f','point')])
