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
hair=mat('hair',(.042,.021,.013),.65);lid=mat('lid',(.208,.092,.068));rim=mat('waterline',(.34,.095,.068),.26)
eye=mat('eye',(.4,.32,.26),.17)
n=eye.node_tree;col=n.nodes.new('ShaderNodeVertexColor');col.layer_name='pigment';n.links.new(col.outputs[0],n.nodes['Principled BSDF'].inputs[0])
beard=[];brows=[];lash=[]
for sign,cx,cy in [(-1,-.823,1.678),(1,.565,1.693)]:
 def point(u,t):
  x=cx+.356*u;y=cy- .026*sign*u+(.112 if t>0 else .063)*t*(1-u*u)**.84*[1.11,.94,.85][k]
  return x,y,Z(x,y)+.028+.083*(1-u*u)*(1-.54*t*t)
 rows=[[point(u,t) for u in np.linspace(-1,1,111)] for t in np.linspace(-1,1,43)]
 e=grid(rows,eye);a=e.data.color_attributes.new(name="pigment",type="FLOAT_COLOR",domain="POINT")
 for i,(x0,y0,z0) in enumerate(np.array(rows).reshape(-1,3)):
  dx=x0-cx-([.038,.016,-.016][k]- .026*sign);dy=y0-cy-[.024,.009,.031][k];r=math.hypot(dx,dy);theta=math.atan2(dy,dx)
  value=.26*(1-.55*abs(dx/.39))*(1-.56*(i//111/42)**3)
  rgb=(value,value*.86,value*.78)
  if r<.151:
   q=(.088+.026*sin(59*theta)+.013*sin(98*theta+r*80)+U(-.014,.014))*(1-.55*dy/.14)
   rgb=(q*.79,q,q*.9) if r<.137 else (.019,.02,.017)
  if r<.068:rgb=(.003,.002,.001)
  a.data[i].color=(*rgb,1)
 for side in [-1,1]:
  edge=rows[-1 if side==1 else 0];patch=[]
  for j in range(8):
   t=j/7;row=[]
   for i,(px,py,pz) in enumerate(edge):
    h=py+side*t*(.096 if side==1 else .065)*sin(pi*i/110)**.45
    row.append((px,h,(1-t)*pz+t*(Z(px,h)-.013)+.024*sin(pi*t)))
   patch.append(row)
  grid(patch,lid);lines([edge],.009,rim if side<0 else hair)
  for x1,y1,z1 in edge[7:-7:2]:
   a=U(.025,.066)*(1 if side>0 else .55)
   lash.append([(x1,y1,z1),(x1+sign*.018,y1+side*a*.22,z1+.018),(x1+sign*.036,y1+side*a,z1+.033)])
 for j in range(242):
  t=U(-.055,1.03);x1=cx+sign*(t-.48)*.76;y1=cy+.357+.091*sin(3.6*t)-.031*t+random.gauss(0,.041)*(1-.51*t)+[.05,-.085,-.04][k]*(1-t)
  if sign==1 and .57<t<.612:continue
  brows.append([(x1+sign*.068*u,y1+.034*u-.023*u*u,Z(x1+sign*.068*u,y1+.034*u-.023*u*u)+.012) for u in (0,.5,1)])
 for dx0,dy0,r0 in [(-.043,.048,.012),(-.016,.045,.005)]:
  px=cx+[.038,.016,-.016][k]+dx0;py=cy+dy0
  glint=mat('spark',(.73,.86,.97));pr=glint.node_tree.nodes['Principled BSDF'];pr.inputs['Emission Color'].default_value=(.67,.86,1,1);pr.inputs['Emission Strength'].default_value=2
  ball((px,py,Z(px,py)+.11),(r0,r0*.83,.012),glint)
for j in range(5200):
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
  r=1+.025*sin(9*u+t*4)+.019*cos(16*u-3*t)+.18*sin(t*2.9)
  row.append(((1.42+.48*sin(pi*t))*r*cos(u)-.08,1.04+(1.71+.72*sin(t*pi) if sin(u)>0 else 2.16)*r*sin(u),2.87+.43*sin(u)-5*t+.109*sin(6*u+3*t)))
 hood.append(row)
grid(hood,cloth);lines([hood[0]],.061,cloth)
for side in []:
 ball((side*1.57-.08,1.12,-.29),(.285,1.51,1.72),cloth)
for i in range(4):ball((-.1,-1.13-.28*i,1.05),(2.51,.81,1.74),cloth)
ball((0,-3,0),(5,1.63,2),cloth)
cam.location=([0,5.9,-1.7][k],[1.86,2.24,2.62][k],[16,16.6,14.4][k]);aim(cam,(-.09,1.13,1.85));cam.data.lens=[69,68,72][k]
cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((.49,1.69,1.88))).length;cam.data.dof.aperture_fstop=1.5
light((-.5,3.5,8),(0,1.6,1.8),(.84,.94,1),113,1.1)
from mathutils import Matrix
d=(cam.location-Vector((-.09,1.13,1.85))).normalized();right=Vector((0,1,0)).cross(d).normalized();cam.rotation_euler=Matrix([right,d.cross(right),d]).transposed().to_euler()
cam.data.lens=[87,78,95][k]
for o in list(sc.objects):
 if o.type=='LIGHT':
  o.data.energy*=.12
light((-5.3,3.5,6.7),(0,1.46,1.95),(.55,.81,1),300,3.6)
light((4.3,-.8,5.9),(0,1.2,2),(1,.36,.13),38,2.)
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
  pr=pm.node_tree.nodes['Principled BSDF'];pr.inputs['Emission Color'].default_value=(.32,.62,.77,1) if side==-1 else (1,.41,.18,1);pr.inputs['Emission Strength'].default_value=1.35 if j==0 else .28
  ball((side*(5.3+.32*j)+[0,-9,2][k],1.28+side*1.15-j*.46,-10),(.26,.38,.23),pm)
cam.data.dof.aperture_fstop=.41
light((-4,4,-4),(0,1,1),(.31,.68,1),720,4.)
light((5,-.9,-1.8),(0,1,1),(1,.32,.09),162,2.)

liner=mat("inner",(.002,.003,.004),.86)
ball((0,1,-.68),(2.27,2.71,1.36),liner)
ball((0,-.95,.42),(2.08,.69,1.54),cloth)
light((.7,2.98,8.8),(0,1.5,1.9),(.78,.86,1),165,5.0)
sc.cycles.sample_clamp_indirect=2.
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=os.path.abspath("Face-0"+str(k+1)+".blend"),compress=True)
render('try' +str(k))
