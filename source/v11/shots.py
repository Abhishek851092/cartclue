import bpy as b,os
from mathutils import Matrix,Vector
sc=b.context.scene;cam=sc.camera
import numpy as np
# isolate the rectangular window in corneal reflections
for o in list(sc.objects):
 if o.type=='LIGHT':
  if o.data.size>.58 and o.location.z>4.6:o.visible_glossy=False
  if o.data.size==.32 or abs(o.data.size-.32)<.001:
   o.data.shape='RECTANGLE';o.data.size=.73;o.data.size_y=.36;o.data.energy=34
   o.location=(-.7,2.31,5.35)
 if o.type=='MESH' and o.active_material and o.active_material.name=='eye':
  a=o.data.color_attributes['pigment']
  v=np.zeros((len(a.data),4),dtype='f');a.data.foreach_get('color',v.ravel())
  rgb=v[:,:3].reshape(-1,385,3)
  rgb[:92]*=np.array([.53,.61,.67])
  rgb[:92]*=np.clip(1.07-np.sin(np.linspace(0,6.283,385))[None,:,None]*.6,.24,1.8)
  rgb[92:]*=.78
  a.data.foreach_set('color',v.ravel())
 if o.type=='MESH' and o.active_material and o.active_material.name.startswith('corridor'):
  o.location.x*=.935
  o.scale*=.86
  o.location.y+=.27*np.sin(o.location.x*14)
lamp=b.data.lights.new("door crack","AREA");lamp.energy=8;lamp.shape="RECTANGLE";lamp.size=.13;lamp.size_y=.62;lamp.color=(.57,.79,1);o=b.data.objects.new("reflection",lamp);sc.collection.objects.link(o);o.location=(1.44,2.32,5.5);o.rotation_euler=(Vector((0,1.7,1.88))-o.location).to_track_quat("-Z","Y").to_euler()
eye=b.data.materials['eye'].node_tree.nodes['Principled BSDF']
eye.inputs['Specular IOR Level'].default_value=.115
eye.inputs['Coat Weight'].default_value=.12
skin=b.data.materials['skin'].node_tree
skin.nodes['Bump'].inputs['Strength'].default_value=.36
skin.nodes['Bump'].inputs['Distance'].default_value=.013
skin.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.36
skin.nodes['Normal Map'].inputs[0].default_value=.20
sc.view_settings.exposure=.09
sc.world.color=(.009,.019,.027)
sc.render.use_persistent_data=True
# Roll the edge of the projected orbital surface into the narrow temple of the scan.
for surface in sc.objects:
 if surface.name.startswith('orbicularis'):
  for vert in surface.data.vertices:
   x,y,z=vert.co
   if x< -1.115:
    q=-x-1.115
    vert.co.x=-1.115-.082*np.tanh(q/.082)
    vert.co.z-=.72*min(1,(q/.143)**2)
  surface.data.update()
for i,loc,look,lens,stop in [
 (1,(.43,1.92,16),(-.09,.976,1.85),72,-.012),
 (2,(-3.84,2.14,14),(-.21,1.36,1.9),86,.047),
 (3,(1.16,1.88,13),(-.04,1.674,1.9),146,-.025)]:
 if str(i) not in os.getenv('PICKS','123'): continue
 cam.location=loc
 d=(cam.location-Vector(look)).normalized()
 right=Vector((0,1,0)).cross(d).normalized()
 cam.rotation_euler=Matrix([right,d.cross(right),d]).transposed().to_euler()
 cam.rotation_euler.rotate_axis('Z',stop)
 cam.data.lens=lens
 cam.data.dof.focus_distance=(cam.location-Vector((.54 if i!=2 else -.78,1.7,1.91))).length
 cam.data.dof.aperture_fstop=.48 if i==2 else (.39 if i==1 else 1.24)
 sc.cycles.samples=int(os.getenv("SS","36"))
 sc.render.resolution_x=int(os.getenv('RES','1440'));sc.render.resolution_y=sc.render.resolution_x*9//16
 sc.render.filepath=os.path.abspath('raw%d.png'%i)
 b.ops.render.render(write_still=True)
