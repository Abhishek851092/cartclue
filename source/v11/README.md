# Last Human on Earth • V11

Three stills from one 3D head, using Blender 4.3.2 Cycles CPU, 32 samples per pixel for the first two views and 44 for the macro at 1280 × 720. No animation, generated photographs or painted replacements. The scan textures supply the base skin. Open V11-01.blend in Blender to inspect the base rig. Camera overrides and final light changes happen in shots.py after the base is saved.

## Render a view from the packed base

From this directory on Linux, run the following. Set PICKS to 1 for front, 2 for oblique, 3 for close or 123 for all. Load a fresh base for each invocation because shots.py modifies pigment values in memory.

    PICKS=123 SS=32 RES=1280 blender -b V11-01.blend -t 8 --python-exit-code 1 -P shots.py

For denoising, put the extracted Linux Intel Open Image Denoise 2.3.3 directory alongside the script under a name starting with oidn. Install ImageMagick 6. Run bash finish.sh 1 2 3 or pass only the view numbers rendered. The finish blends 6 percent raw signal into each denoised view. Small differences can arise from CPU scheduling and denoising.

## Rebuild geometry

Use a working copy. The private delivery archive contains the necessary input NPZ, scan maps and legacy roughness array. In the source repository use python tools/project.py stage v11 from the full archive first. Use NumPy 2.3.5 and SciPy 1.17.0. The other preparation modules are included here.

    python prep.py
    PICKS=123 SS=32 RES=1280 blender -b -t 8 --python-exit-code 1 -P build.py
    bash finish.sh 1 2 3

The seeded Bridson sampler placed 4,526 points in one repeating 512 px pore field. Two filtered layers produce depression and rim relief. A separate distribution plus density falloff produced 410 and 447 brow hairs. Each follows nine Bézier samples with depth resampled on the visible skin. The lid margins use three joined segments each. The inner pink tissue spans the curved lid edges. Curves approximate lid moisture. Scleral vessels are pigment variations. The gaze target is (0.51, 2.23, 13) in scene units. The skin and lids still overlap at their periphery. This is a static look study, without a blink rig or physical tear-film simulation.

## Sources and licensing

- “Infinite, 3D Head Scan” by Lee Perry-Smith, based on work at www.triplegangers.com via https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/LeePerrySmith . Adapted sockets, materials, UV projection and facial contours. Credit under https://creativecommons.org/licenses/by/3.0/ . Retain attribution with published renders.
- https://github.com/torresjrjr/Bezier.py — Bezier.py, GitHub blob 35a1b0af585a96a764b65f519019d8a9cb504d5e, GPL v3 in LICENSE1.
- https://github.com/diregoblin/poisson_disc_sampling — poisson_disc.py, blob 75bf6e63994cc93e3b34bfd7319fffccec481544, Pavel Zun, BSD 2-Clause in LICENSE0.
- https://github.com/pvigier/perlin-numpy — perlin2d.py, Pierre Vigier, MIT in LICENSE-perlin. Retained from V10.
- Private production handoff. Keep third-party license files with their source.

## Review evidence

Views 1 and 3 were rerendered after adding the left temple return to shots.py. For the exact earlier view 2, use views23.py with PICKS=2. The close-up also uses a longer lens. Reproduce it with PICKS=3 SS=44 RES=1280 and shots.py. For further studies use shots.py across all angles. The packed file is the pre-override base. The included verify.py compares the mask to a V10 base supplied separately at ../face10/V10-01.blend. The test checks mesh counts, local vertex coordinates, material labels and object transforms. It does not test mask collision or surface shaders.
