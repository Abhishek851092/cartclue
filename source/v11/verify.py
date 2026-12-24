import bpy as b, json
from pathlib import Path
def respirator(path):
 b.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),load_ui=False,use_scripts=False)
 r=[]
 for o in b.context.scene.objects:
  if o.type=='MESH' and o.active_material and o.active_material.name in ('charcoal elastomer','respirator','edge','void','aged ochre'):
   r.append([o.active_material.name,list(o.location),list(o.scale),list(o.rotation_euler),[tuple(v.co) for v in o.data.vertices]])
 return sorted(r)
a=respirator('../face10/V10-01.blend')
d=respirator('V11-01.blend')
result=dict(meshes=len(d),vertices=sum(len(m[-1]) for m in d),equal=a==d,unpacked=[im.name for im in b.data.images if im.source=='FILE' and not im.packed_file])
print(result)
assert d and a==d and not result['unpacked']
Path('verification.json').write_text(json.dumps(result,indent=2))
