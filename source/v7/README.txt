LAST HUMAN ON EARTH / V7
Digital human storyboard studies

01   Recognition — he hears his own voice.
02   Listening — he turns toward the door.
03   The loop — tension eases on one side of his mouth.

Open the three packed .blend files in Blender 4.3.2. Each is a separate pose, with 3D geometry, lights, a camera and packed texture maps. F12 renders the active camera. No animation or facial capture is included.

To rebuild from code on Linux, run SHOT=0 WIDTH=1280 SAMPLES=24 blender -b -t 8 --python-exit-code 1 -P build.py from this directory. Use 1 or 2 for the other poses. Keep src.npz and both JPG textures alongside the script. The packed .blend files are sufficient for ordinary scene edits. To finish a new render outside Blender, run bash den try0 clean0 with Intel Open Image Denoise 2.3.3 unpacked under oidn-2.3.3.x86_64.linux and ImageMagick installed. The delivered PNGs retain a 9 percent blend of the original Cycles pass.

“Infinite, 3D Head Scan” by Lee Perry-Smith, based on work at www.triplegangers.com, Creative Commons Attribution 3.0 Unported.
https://creativecommons.org/licenses/by/3.0/
https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/LeePerrySmith
The scan was adapted with local deformations, modeled eye surfaces, brow, lashes, hair, stubble, hood, materials and lighting. Retain attribution when publishing.

Blender Cycles — https://github.com/blender/blender
MediaPipe Face Landmarker for reference measurements on the initial closed-eye render — https://github.com/google-ai-edge/mediapipe
Intel Open Image Denoise — https://github.com/RenderKit/oidn

For the final mix of the raw and denoised renders use ImageMagick
composite -blend 9 try0.png clean0.png V7-Face-01.png
Change the input numbers to 1 and 2 for the other two angles.
