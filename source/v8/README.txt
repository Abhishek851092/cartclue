LAST HUMAN ON EARTH / MASKED VISITOR
Three code-built still studies. No animation.

On Linux with Blender 4.3.2, Python 3.12, NumPy, trimesh and opensimplex 0.4.5.1, work inside this folder. Run python prepare.py to fetch the original external asset files, verify hashes and generate the numerical surface field. Assets are not bundled.
Run bash render.sh for three Blender scenes and stills. The renders use Cycles CPU. For the final denoise pass, install ImageMagick and unpack Intel Open Image Denoise 2.3.3 for Linux here in its oidn-2.3.3.x86_64.linux directory. Example for the first shot
bash den try0 clean0
composite -blend 10 try0.png clean0.png -depth 8 Mask-01.png

“Infinite, 3D Head Scan” by Lee Perry-Smith, based on work at www.triplegangers.com. Adapted for facial poses, eye geometry, skin and mask fitting. Creative Commons Attribution 3.0 Unported. Keep the attribution with published images.
https://creativecommons.org/licenses/by/3.0/
https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/LeePerrySmith

MB-Lab iris_color.png and iris_bump.png from the MB-Lab data repository, Manuel Bastioni, AGPL 3. See license.txt for the data and rendered image terms.
https://github.com/animate1978/MB-Lab
OpenSimplex — https://github.com/lmas/opensimplex
Blender — https://github.com/blender/blender
Intel Open Image Denoise — https://github.com/RenderKit/oidn
