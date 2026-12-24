# V10 • Masked visitor

Run from this folder after staging with python tools/project.py stage v10 from the full project, or use the packed base scene in the delivery archive. Work in the staged copy. No video output.

1. Run python prep.py using NumPy 2.3.5 and SciPy 1.17.0. The bundled perlin2d.py generates angular noise and the sebum field. The seed is 271. The earlier MB-Lab image readers in build.py load legacy inputs but their values are unused. V10 iris colour comes from study.npz.
2. Run SHOT=0 WIDTH=896 SAMPLES=4 blender -b -t 8 --python-exit-code 1 -P build.py to generate V10-01.blend and a diagnostic preview. The head scan, face and normal maps, iris PNGs and rough.npy are the unchanged V9 staging inputs. The base scene embeds generated geometry, textures and material settings before final reflection changes.
3. With the packed scene you can start here. Run SS=34 RES=1280 blender -b V10-01.blend -t 8 --python-exit-code 1 -P shots.py in Blender 4.3.2. Set PICKS=3 to isolate the close-up. Always load a fresh base scene. The adjustments in shots.py are relative.
4. Place Intel Open Image Denoise 2.3.3 Linux in oidn-2.3.3.x86_64.linux under the working folder. Install ImageMagick 6 and run bash finish.sh 1 2 3. Keep the raw images separately. File numbers represent different cameras, not an animation.

“Infinite, 3D Head Scan” by Lee Perry-Smith, based on work at www.triplegangers.com. Adapted geometry, materials and orbital sockets. Credit under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Retain the credit on publication. The procedural noise code by Pierre Vigier is distributed under the included MIT license. Blender scene for private project review.
