import bpy as b,numpy as np,os,sys,math,random
from mathutils import Vector
from math import sin,cos,pi
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene; sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=False; sc.cycles.max_bounces=4
sc.render.resolution_x=800;sc.render.resolution_y=500;sc.render.resolution_percentage=100
sc.world=b.data.worlds.new("hall");sc.world.color=(.027,.042,.065)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def mat(name,c,r=.48):
 m=b.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
 return m
def tex(m,name,slot,normal=False):
 n=m.node_tree;im=n.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(os.path.abspath(''+name+'.jpg'));s=im.outputs[0]
 if normal:
  im.image.colorspace_settings.name='Non-Color';mp=n.nodes.new('ShaderNodeNormalMap');mp.inputs[0].default_value=.66;n.links.new(s,mp.inputs[1]);s=mp.outputs[0]
 n.links.new(s,n.nodes['Principled BSDF'].inputs[slot])
def mesh(name,v,f,m,uv=None):
 me=b.data.meshes.new(name);me.from_pydata(v,[],f);me.update();ob=b.data.objects.new(name,me);sc.collection.objects.link(ob);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 if uv is not None:
  u=me.uv_layers.new()
  for l in me.loops:u.data[l.index].uv=uv[l.vertex_index]
 return ob
def ball(c,r,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=c);o=b.context.object;o.scale=r;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
s=mat('skin',(.4,.2,.12),.53);tex(s,'face','Base Color');tex(s,'normal','Normal',True)
p=s.node_tree.nodes['Principled BSDF'];p.inputs['Subsurface Weight'].default_value=.17;p.inputs['Subsurface Scale'].default_value=.073
src=np.load('src.npz');v=src['p'];f=src['f']
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def light(c,pt,col,e,size):
 d=b.data.lights.new('practical','AREA');d.energy=e;d.color=col;d.shape='DISK';d.size=size;o=b.data.objects.new('soft',d);sc.collection.objects.link(o);o.location=c;aim(o,pt)
b.ops.object.camera_add(location=(0,1.36,14));cam=b.context.object;sc.camera=cam;cam.data.lens=74;aim(cam,(0,1.38,2))
light((-5,5,6),(0,1,2),(.62,.83,1),680,5);light((4,.6,4),(0,1,1),(1,.51,.29),260,3)
light((2,5,-2),(0,1,0),(.38,.7,1),1300,3)
def render(n):
 sc.render.filepath=os.path.abspath(n+'.png');b.ops.render.render(write_still=True)
from mathutils.bvhtree import BVHTree
k=int(os.getenv('SHOT','0'));random.seed(41);U=random.uniform
x,y,z=v.T;xx=abs(x+.09)
wt=lambda a,h,r,t:np.exp(-((xx-a)/r)**2-((y-h)/t)**2)*(z>1.2)
v[:,1]+=wt(.49,2.12,.43,.24)*[.07,-.071,-.028][k]+wt(.535,.16,.32,.24)*[-.023,-.046,.148][k]*np.where(x>0,1,.47)
v[:,2]-=wt(.72,1.65,.34,.19)*.038
v[:,1]-=.81*np.maximum(0,y-2.46)
v[:,0]*=1-.36*np.clip((np.abs(x)-1.21)/.55,0,1)
ob=mesh("head",v,f,s,src["uv"]);sub=ob.modifiers.new('smooth','SUBSURF');sub.render_levels=2
tree=BVHTree.FromPolygons(v,f)
def Z(x,y):
 a=tree.ray_cast((x,y,5),(0,0,-1))[0]
 return a.z if a else 1.
def lines(data,r,m):
 cr=b.data.curves.new('fibres','CURVE');cr.dimensions='3D';cr.bevel_depth=r;cr.bevel_resolution=1;cr.materials.append(m)
 for row in data:
  sp=cr.splines.new('POLY');sp.points.add(len(row)-1)
  for j,pt in enumerate(row):sp.points[j].co=(*pt,1);sp.points[j].radius=1-.78*j/(len(row)-1)
 sc.collection.objects.link(b.data.objects.new('strand',cr))
def grid(rows,m):
 a=len(rows);d=len(rows[0]);return mesh('patch',np.array(rows).reshape(-1,3),[(i,i+1,i+1+d,i+d) for i in range(d*(a-1)) if i%d<d-1],m)
hair=mat('hair',(.029,.018,.014),.65);lid=mat('lid',(.284,.129,.089));rim=mat('waterline',(.34,.095,.068),.26)
eye=mat('eye',(.4,.32,.26),.17)
n=eye.node_tree;col=n.nodes.new('ShaderNodeVertexColor');col.layer_name='pigment';n.links.new(col.outputs[0],n.nodes['Principled BSDF'].inputs[0])
field=np.load('rough.npy')
n=s.node_tree;bs=n.nodes['Principled BSDF'];tx=n.nodes.new('ShaderNodeTexImage')
img=b.data.images.new('Sebum',256,256,float_buffer=True);img.colorspace_settings.name='Non-Color';img.pixels.foreach_set(np.stack([field]*3+[np.ones_like(field)],-1).ravel());img.pack();tx.image=img
uv=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeVectorMath');mp.operation='SCALE';mp.inputs['Scale'].default_value=11;n.links.new(uv.outputs['UV'],mp.inputs[0]);n.links.new(mp.outputs[0],tx.inputs[0])
mix=n.nodes.new('ShaderNodeMapRange');mix.inputs[3].default_value=.33;mix.inputs[4].default_value=.62;n.links.new(tx.outputs[0],mix.inputs[0]);n.links.new(mix.outputs[0],bs.inputs['Roughness'])
bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.24;bp.inputs['Distance'].default_value=.013;n.links.new(tx.outputs[0],bp.inputs['Height']);n.links.new(n.nodes['Normal Map'].outputs[0],bp.inputs['Normal']);n.links.new(bp.outputs[0],bs.inputs['Normal'])
def irisfile(path):
 im=b.data.images.load(os.path.abspath(path));return np.array(im.pixels[:]).reshape(im.size[1],im.size[0],4)
colors=irisfile('iris_color.png');ridges=irisfile('iris_bump.png')
def sample(a,x,y):
 return a[min(len(a)-1,max(0,int((y/.321+.5)*len(a)))),min(len(a[0])-1,max(0,int((x/.321+.5)*len(a[0])))),:3]

beard=[];brows=[];lash=[]
for sign,cx,cy in [(-1,-.823,1.678),(1,.565,1.693)]:
 def point(u,t):
  x=cx+.326*u;y=cy+.019*sign*u+(.095 if t>0 else .065)*t*(1-u*u)**.69*(1-.27*u*sign)*[.99,.87,.79][k]
  return x,y,Z(x,y)*u**2+(1-u*u)*(1.911-.069*u*sign-.022*t*t)+.031
 rows=[[point(u,t) for u in np.linspace(-1,1,111)] for t in np.linspace(-1,1,43)]
 e=grid(rows,eye);a=e.data.color_attributes.new(name="pigment",type="FLOAT_COLOR",domain="POINT")
 for i,(x0,y0,z0) in enumerate(np.array(rows).reshape(-1,3)):
  dx=x0-cx-([.008,.102,-.054][k]- .016*sign);dy=y0-cy-[.017,.012,.023][k];r=math.hypot(dx,dy);theta=math.atan2(dy,dx)
  value=.32*(1-.55*abs(dx/.39))*(1-.56*(i//111/42)**3)
  rgb=(value,value*.86,value*.78)
  if r<.151:
   hue=sample(colors,dx,dy);groove=sample(ridges,dx,dy)[0]
   rgb=(hue*np.array([.34,.42,.48])+groove*np.array([.029,.055,.059]))*(1.05-.6*dy/.14) if r<.139 else (.012,.014,.011)
  if r<.055:rgb=(.003,.002,.001)
  a.data[i].color=(*rgb,1)
 for side in [-1,1]:
  edge=rows[-1 if side==1 else 0];patch=[]
  for j in range(8):
   t=j/7;row=[]
   for i,(px,py,pz) in enumerate(edge):
    h=py+side*t*(.127 if side==1 else .076)*sin(pi*i/110)**.45
    row.append((px,h,(1-t)*pz+t*(Z(px,h)-.013)+.011*sin(pi*t)))
   patch.append(row)
  grid(patch,lid);lines([edge],.004,rim if side<0 else hair)
  for x1,y1,z1 in edge[7:-7:2]:
   a=U(.025,.066)*(1 if side>0 else .55)
   lash.append([(x1,y1,z1),(x1+sign*.018,y1+side*a*.22,z1+.018),(x1+sign*.036,y1+side*a,z1+.033)])
 for j in range(315):
  t=U(-.055,1.03);x1=cx+sign*(t-.48)*.76;y1=cy+.314+.123*sin(3.25*t)-.034*t+(random.gauss(0,.043)+.03*field[j%256,22])*(1-.48*t)+[-.048,.021,-.086][k]*(1-t)
  if sign==1 and .57<t<.612:continue
  length=U(.06,.162);lift=U(.025,.091)-.082*t+.04*field[j%256,72]
  brows.append([(x1+sign*length*u,y1+lift*u-.038*u*u,Z(x1+sign*length*u,y1+lift*u-.038*u*u)+.012) for u in (0,.5,1)])
 for dx0,dy0,r0 in [(-.043,.048,.012),(-.016,.045,.005)]:
  px=cx+[.008,.102,-.054][k]+dx0;py=cy+dy0
  glint=mat('spark',(.73,.86,.97));pr=glint.node_tree.nodes['Principled BSDF'];pr.inputs['Emission Color'].default_value=(.67,.86,1,1);pr.inputs['Emission Strength'].default_value=2
  ball((px,py,Z(px,py)+.11),(r0,r0*.83,.012),glint)
for j in range(0):
 x1=U(-1.46,1.33);y1=U(-.93,1.38);r=abs(x1+.105)
 if y1>-.084+.49*r**2 and not (.23+.16*(1-r)<y1<.716-.35*r and r<.64):continue
 z1=Z(x1,y1)
 if z1<1.2:continue
 length=U(.019,.069)
 beard.append([(x1,y1,z1-.006),(x1+U(-.024,.024),y1-length,z1+.031)])
lines(beard,.0031,hair);lines(brows,.0031,hair);lines(lash,.004,hair)
cloth=mat('wet canvas',(.013,.021,.027),.63)
n=cloth.node_tree;noise=n.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=270;bump=n.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.57;bump.inputs['Distance'].default_value=.023;n.links.new(noise.outputs[0],bump.inputs['Height']);n.links.new(bump.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
hood=[]
for j in range(46):
 t=j/45;row=[]
 for u in np.linspace(0,2*pi,200):
  r=1+.046*sin(9*u+t*4)+.021*cos(18*u-3*t)+.011*cos(41*u+5*t)+.18*sin(t*2.9)
  row.append(((1.42+.48*sin(pi*t))*r*cos(u)-.08,1.04+(1.55+.94*sin(t*pi) if sin(u)>0 else 2.16)*r*sin(u),2.87+.43*sin(u)-5*t-.65*max(0,-sin(u))+.109*sin(6*u+3*t)))
 hood.append(row)
grid(hood,cloth);lines([hood[0]],.061,cloth)
for side in []:
 ball((side*1.57-.08,1.12,-.29),(.285,1.51,1.72),cloth)
for i in range(4):
 row=[]
 for j in range(15):
  ring=[]
  for u in np.linspace(0,2*pi,170):
   r=2.21+.15*sin(j*pi/14)+.079*cos(11*u+i*.54)+.056*sin(17*u+j*.161)
   ring.append((r*cos(u),-1.048-.35*i+.15*sin(3*u+i)+.023*j+.092*cos(7*u+i),r*sin(u)+.13))
  row.append(ring)
 grid(row,cloth)
ball((0,-3,0),(5,1.63,2),cloth)
cam.location=([0,6.6,-2.1][k],[1.86,2.24,2.62][k],[16,16.6,14.4][k]);aim(cam,(-.09,[.97,.91,1.52][k],1.85));cam.data.lens=[69,68,72][k]
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((.49,1.69,1.88))).length;cam.data.dof.aperture_fstop=1.5
light((-.5,3.5,8),(0,1.6,1.8),(.84,.94,1),113,1.1)
from mathutils import Matrix
d=(cam.location-Vector((-.09,[.97,.91,1.52][k],1.85))).normalized();right=Vector((0,1,0)).cross(d).normalized();cam.rotation_euler=Matrix([right,d.cross(right),d]).transposed().to_euler()
cam.data.lens=[64,67,108][k]
for o in list(sc.objects):
 if o.type=='LIGHT':
  o.data.energy*=.12
light((-5.3,3.5,6.7),(0,1.46,1.95),(.55,.81,1),430,2.4)
light((4.3,-.8,5.9),(0,1.2,2),(1,.36,.13),74,2.)
wisps=[]
for j in range(0):
 x1=U(-1.4,1.3);length=.23+.15*cos(x1*9)+U(-.12,.17)+.28*abs(x1)
 wisps.append([(x1+.11*sin(x1*6+u*1.7),2.87-length*u,2.23-.11*u-.39*x1*x1) for u in np.linspace(0,1,9)])
lines(wisps,.005,hair)
sc.cycles.samples=int(os.getenv("SAMPLES","12"));sc.cycles.max_bounces=3
sc.render.resolution_x=int(os.getenv("WIDTH","800"));sc.render.resolution_y=sc.render.resolution_x*9//16
sc.world.color=(.005,.017,.026)
for side in [-1,1]:
 for j in range(3):
  pm=mat('corridor',(.06,.11,.13))
  pr=pm.node_tree.nodes['Principled BSDF'];pr.inputs['Emission Color'].default_value=(.32,.62,.77,1) if side==-1 else (1,.41,.18,1);pr.inputs['Emission Strength'].default_value=.71 if j==0 else .09
  ball((side*(5.3+.32*j)+[0,-9,2][k],1.23+side*1.43-j*.78,-10),(.18+j*.02,.23,.17),pm)
cam.data.dof.aperture_fstop=.34
light((-4,4,-4),(0,1,1),(.31,.68,1),720,4.)
light((5,-.9,-1.8),(0,1,1),(1,.32,.09),162,2.)

liner=mat("inner",(.002,.003,.004),.86)
ball((0,1,-.68),(2.27,2.71,1.36),liner)
ball((0,-.95,.42),(2.08,.69,1.54),cloth)
light((.7,2.98,8.8),(0,1.5,1.9),(.78,.86,1),76,3.5)
# twin filter respirator, redesigned seal and valve
from mathutils import Matrix
rubber=mat('charcoal elastomer',(.018,.023,.027),.46)
body=mat('respirator',(.046,.059,.066),.36)
steel=mat('edge',(.10,.125,.13),.34);steel.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.82
black=mat('void',(.002,.003,.004),.84)
brass=mat('aged ochre',(.305,.129,.018),.46)
for m in (rubber,body,steel):
 n=m.node_tree;q=n.nodes.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=83
 bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.3;bp.inputs['Distance'].default_value=.009;n.links.new(q.outputs[0],bp.inputs['Height']);n.links.new(bp.outputs[0],n.nodes['Principled BSDF'].inputs['Normal'])
def cylinder(base,axis,r,h,m,bevel=.012):
 b.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=h,location=base)
 obj=b.context.object;obj.rotation_euler=axis.to_track_quat('Z','Y').to_euler();obj.data.materials.append(m)
 for poly in obj.data.polygons:poly.use_smooth=len(poly.vertices)==4
 md=obj.modifiers.new('rolled','BEVEL');md.width=bevel;md.segments=3
def bar(c,dim,m,ang=0):
 b.ops.mesh.primitive_cube_add(size=1,location=c)
 ob=b.context.object;ob.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True);ob.rotation_euler.y=ang;ob.data.materials.append(m)
 be=ob.modifiers.new('moulded','BEVEL');be.width=min(dim)*.31;be.segments=3
shell=[]
for j in range(48):
 t=j/47
 row=[]
 for u in np.linspace(0,2*pi,181):
  xi=cos(u);yi=sin(u)
  x1=-.107+xi*(1.44-.27*yi-.89*t)
  y1=.227+yi*(.94-.5*t)+.285*max(0,yi)**16*(1-t)+.066*t
  z1=1.49+.86*yi**2+.104*yi+(.91-.52*yi**2)*t+.35*sin(t*pi*.86)
  row.append((x1,y1,z1))
 shell.append(row)
grid(shell,rubber)
for j in [0,3,6,20,41,47]:lines([shell[j]],.063 if j==0 else .025,body)
ball((-.11,.24,2.58),(.699,.679,.36),rubber)
for side in [-1,1]:
 base=Vector((-.109+side*1.24,-.057,2.19));ang=.58*side
 axis=Vector((sin(ang),0,cos(ang)));cross=Vector((cos(ang),0,-sin(ang)))
 for l,r,h,m in [(-.22,.53,.5,rubber),(0,.641,.19,body),(.22,.598,.39,rubber),(.138,.606,.033,brass),(.417,.636,.09,body),(.47,.569,.041,steel),(.49,.521,.034,black)]:
  cylinder(base+l*axis,axis,r,h,m)
 for j in range(5):cylinder(base+(.205+j*.041)*axis,axis,.609,.019,body,.004)
 for j in range(-5,6):
  y1=j*.085
  bar(base+.513*axis+Vector((0,y1,0)),(2*math.sqrt(.512**2-y1*y1),.038,.054),body,ang)
 for j in range(8):
  a=pi*j/4
  cylinder(base+.478*axis+.601*(cos(a)*cross+Vector((0,sin(a),0))),axis,.022,.022,steel,.005)
 for y1 in [.56,.81]:
  bar((-.1+side*1.18,y1,1.937),(.937,.187,.11),rubber,side*.52)
 bar((-.104+side*.85,.68,2.179),(.171,.49,.104),steel,side*.52)
axis=Vector((0,0,1))
for zz,r,h,m in [(2.839,.497,.23,rubber),(2.952,.447,.08,body),(2.996,.396,.042,steel),(3.022,.353,.04,black)]:
 cylinder((-.106,.195,zz),axis,r,h,m)
for j in range(-3,4):
 bar((-.106,.195+j*.084,3.056),(2*math.sqrt(.345**2-(j*.084)**2),.04,.055),body)

import random
random.seed(322)
water=mat('condensation',(.091,.115,.128),.12)
wp=water.node_tree.nodes['Principled BSDF'];wp.inputs['Coat Weight'].default_value=.8
def specks(points):
 verts=[];fac=[]
 for pos,rad in points:
  a=len(verts)
  for j in range(7):
   u=(j/6-.5)*pi
   for m in range(10):
    t=m*2*pi/10
    verts.append((pos[0]+cos(u)*cos(t)*rad,pos[1]+sin(u)*rad*1.36,pos[2]+cos(u)*sin(t)*rad))
    if j:fac.append((a+(j-1)*10+m,a+(j-1)*10+(m+1)%10,a+j*10+(m+1)%10,a+j*10+m))
 mesh('dew',verts,fac,water)
drops=[]
for _ in range(390):
 j=random.randrange(1,18);i=random.randrange(180)
 drops.append((hood[j][i],.004+.023*random.random()**4))
for _ in range(340):
 j=random.randrange(6,44);i=random.randrange(180)
 drops.append((shell[j][i],.003+.015*random.random()**4))
specks(drops)
for side in [-1,1]:
 for j in range(2):
  c=Vector((-.106+side*(1.02+j*.154),.768,2.134-j*.097))
  cylinder(c,Vector((side*.53,0,.85)),.045,.036,steel,.006)
light((2.44,3.86,3.5),(0,1.6,1.8),(.57,.79,1),52,.74)

sc.cycles.sample_clamp_indirect=2.
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=os.path.abspath("Mask-0"+str(k+1)+".blend"),compress=True)
render('try' +str(k))
