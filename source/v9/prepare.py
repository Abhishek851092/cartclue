from urllib.request import urlretrieve
import numpy as np,trimesh
from pathlib import Path
from hashlib import sha256
from os import chdir
chdir(Path(__file__).resolve().parent)
a='https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/LeePerrySmith/'
b='https://raw.githubusercontent.com/animate1978/MB-Lab/063bff04e60f3e7c651fda628c30f5d83f3f3078/data/textures/'
for key,url in {'head.glb':a+'LeePerrySmith.glb','face.jpg':a+'Map-COL.jpg','normal.jpg':a+'Infinite-Level_02_Tangent_SmoothUV.jpg','iris_color.png':b+'iris_color.png','iris_bump.png':b+'iris_bump.png'}.items():
 if not Path(key).exists():urlretrieve(url,key)
for row in Path('hashes.txt').read_text().splitlines():
 digest,name=row.split()
 if sha256(Path(name).read_bytes()).hexdigest()!=digest:raise ValueError('Source has changed: '+name)
m=trimesh.load('head.glb',process=False).to_geometry()
np.savez('src',p=m.vertices,f=m.faces,uv=m.visual.uv)
import noise8
import contours
