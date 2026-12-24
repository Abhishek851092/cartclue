"""Run in Blender on a copy. Create unbound controllers in a NEW .blend."""
import bpy, csv, sys, json
from pathlib import Path
from fractions import Fraction
from math import radians

def bake(plan, csvfile, target):
    if target.exists() or target.suffix!='.blend':
        raise ValueError('Use a new .blend output')
    fps=Fraction(plan['fps'])
    scene=bpy.context.scene
    scene.render.fps=round(fps)
    scene.render.fps_base=float(round(fps)/fps)
    scene.render.resolution_x,scene.render.resolution_y=plan['size']
    scene.render.resolution_percentage=100
    scene.frame_start,scene.frame_end=1,plan['frames']
    controls={}
    with csvfile.open(newline='') as stream:
        for row in csv.DictReader(stream):
            name,prop=row['track'].rsplit('.',1)
            channel,axis=prop.rsplit('_',1)
            unit={'location':'m','rotation':'deg','scale':'factor'}[channel]
            if row['unit']!=unit or axis not in ['x','y','z']:
                raise ValueError('Invalid axis or unit for '+row['track'])
            if name not in controls:
                obj=bpy.data.objects.new('Studio.'+name,None)
                scene.collection.objects.link(obj)
                controls[name]=obj
            obj=controls[name]
            frame=int(row['frame'])+1
            if not 1<=frame<=plan['frames']:
                raise ValueError('Frame outside scene')
            path='rotation_euler' if channel=='rotation' else channel
            value=float(row['value'])
            i='xyz'.index(axis)
            getattr(obj,path)[i]=radians(value) if unit=='deg' else value
            obj.keyframe_insert(data_path=path,index=i,frame=frame)
    if not controls:
        raise ValueError('No motion tracks')
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()),copy=True)
    print('Controllers',len(controls),'frames',scene.frame_end)

if __name__=='__main__':
    plan,csvfile,target=map(Path,sys.argv[sys.argv.index('--')+1:])
    bake(json.loads(plan.read_text()),csvfile,target)
