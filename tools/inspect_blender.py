import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
rows=[]
for path in sorted((root/'private/scenes').glob("*.blend")):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene=bpy.context.scene
    imgs=[im for im in bpy.data.images if im.source=='FILE']
    rows.append(dict(file=path.name,camera=scene.camera.name,engine=scene.render.engine,
        size=[scene.render.resolution_x,scene.render.resolution_y],
        objects=len(scene.objects),unpacked=[im.name for im in imgs if not im.packed_file]))
(root/'checks/scenes.json').write_text(json.dumps(rows,indent=2)+'\n')
