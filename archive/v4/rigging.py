import bpy,sys,os,json
sys.path.insert(0,os.getcwd())
from mathutils import Vector as V, Matrix as M,Quaternion
from math import sin,cos,exp,pi
from rig.operators.retargeting import RetargetAnimation
class Mapping(bpy.types.PropertyGroup):
 bone_name_source:bpy.props.StringProperty()
 bone_name_target:bpy.props.StringProperty()
for c in [Mapping,RetargetAnimation]:bpy.utils.register_class(c)
S=bpy.types.Scene
S.rsl_retargeting_bone_list=bpy.props.CollectionProperty(type=Mapping)
S.rsl_retargeting_armature_source=bpy.props.PointerProperty(type=bpy.types.Object)
S.rsl_retargeting_armature_target=bpy.props.PointerProperty(type=bpy.types.Object)
S.rsl_retargeting_use_pose=bpy.props.StringProperty(default='REST')
S.rsl_retargeting_auto_scaling=bpy.props.BoolProperty(default=False)
sc=bpy.context.scene;sc.render.fps=24;sc.frame_start=1;sc.frame_end=90
bones=[('Chest',(0,.89,0),(0,1.45,0),None),('Head',(0,1.5,0),(0,1.77,0),'Chest')]
for i,s in enumerate([-1,1]):
 k=str(i)
 bones.extend([('Arm'+k,(s*.237,1.411,0),(s*.237,1.087,0),'Chest'),('Elbow'+k,(s*.237,1.087,0),(s*.237,.77,0),'Arm'+k),('Wrist'+k,(s*.237,.77,0),(s*.237,.648,0),'Elbow'+k)])
def model(prefix,scale):
 a=bpy.data.armatures.new(prefix);obj=bpy.data.objects.new(prefix,a);sc.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 for k,x,y,parent in bones:
  b=a.edit_bones.new(prefix+k);b.head=V(x)*scale;b.tail=V(y)*scale
  if parent:b.parent=a.edit_bones[prefix+parent]
 bpy.ops.object.mode_set(mode='OBJECT');obj.select_set(False)
 return obj
src=model('Performer',1.075);dst=model('Visitor',1)
sc.rsl_retargeting_armature_source=src;sc.rsl_retargeting_armature_target=dst
for k,*_ in bones:
 item=sc.rsl_retargeting_bone_list.add();item.bone_name_source='Performer'+k;item.bone_name_target='Visitor'+k
def E(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rot(a,axis):return M.Rotation(a,4,axis)
def setpose(k,t,f):
 b=src.pose.bones['Performer'+k];b.matrix_basis=t;b.keyframe_insert('rotation_quaternion',frame=f);b.keyframe_insert('location',frame=f)
def rotatebone(k,mat,f):
 b=src.pose.bones['Performer'+k];rest=b.bone.matrix_local.to_3x3().to_4x4();setpose(k,rest.inverted()@mat@rest,f)
for f in range(1,91):
 t=8.5+(f-1)/24;step=E((t-8.5)/.89);lift=E((t-9.035)/1.07);end=E((t-11.74)/.76)
 def beat(t):
  return sum(exp(-((t-q)/(.098 if t<q else .079))**2) for q in [10.25,10.53,11.53])
 h=beat(t);recoil=beat(t-.128)
 root=M.Translation(V((-.124*(1-step)+.017*sin(3.4*t),.011*sin(4*t)-.035*sin(pi*step),-.208*(1-step)+.034*beat(t+.053))))@rot(.22*(1-step)-.076+.17*lift+.049*beat(t+.06),'Y')@rot(.105*(1-step)+.03*lift+.029*beat(t-.06),'X')@rot(.046*lift+.013*sin(6*t),'Z')
 setpose('Chest',root,f)
 rotatebone('Head',rot(.247-.367*E((t-8.69)/.81)+.023*sin(t*3)+.03*beat(t-.07),'X')@rot(-.126+.062*sin(2*t)+.19*end,'Y')@rot(-.049+.157*E((t-10.85)/1.28),'Z'),f)
 for i,s in enumerate([-1,1]):
  k=str(i);a=V((s*.237,1.411,0))
  d=V((s*.321,.835,.115+.042*sin(t*3.8)))
  if not i:d=V((-.316+.183*lift-.079*sin(pi*lift)-.05*end,.83+.689*lift+.041*h-.043*end,.06+.397*lift+.122*h-.034*recoil+.133*sin(pi*lift)-.06*end))
  e=(d-a).normalized();pole=V((s*.36,-1,.32));b=(a+d)*.5+(pole-e*e.dot(pole)).normalized()*max(.0001,.32**2-(d-a).length_squared*.25)**.5
  down=V((0,-1,0));u=down.rotation_difference(b-a).to_matrix().to_4x4();v=down.rotation_difference(d-b).to_matrix().to_4x4()
  rotatebone('Arm'+k,u,f);rotatebone('Elbow'+k,u.inverted()@v,f)
  w=rot((-.43-.29*h+.17*recoil)*lift if not i else .02,'X')@rot(.33*s,'Z')
  if not i:w=rot(-2.71*lift+.38*h-.065*recoil,'X')@rot(.22*lift,'Z')
  rotatebone('Wrist'+k,v.inverted()@w,f)
print('RSL:',bpy.ops.rsl.retarget_animation())
out=[]
for f in range(1,91):
 sc.frame_set(f);frame={}
 for k,*_ in bones:
  b=dst.pose.bones['Visitor'+k]
  frame[k]=[list(b.head),list(b.tail),[list(row) for row in b.matrix@b.bone.matrix_local.inverted()]]
 out.append(frame)
json.dump(out,open('pose.json','w'))
print(out[42]['Wrist0'])
