# Sources, evidence and usage

These entries describe the production history. A library, a dataset, a model and a tool wrapper can serve different roles. Do not count them as independent visual breakthroughs. Version details refer to the stored project, not the latest release.

| Source | Used for | Where to inspect |
|---|---|---|
| [Blender](https://github.com/blender/blender) 4.3.2 | Cycles stills, mesh generation, lights, curves and earlier armature bake | [V9 builder](../source/v9/build.py), [scene inspection](../checks/scenes.json) |
| [Three.js example](https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/LeePerrySmith) | Infinite head scan, albedo, tangent normal | [input checksums](../source/v9/hashes.txt) |
| [MediaPipe](https://github.com/google-ai-edge/mediapipe) | V7 closed-eye reference landmark measurements | Historical diagnostic only. No live facial tracking. |
| [MB-Lab](https://github.com/animate1978/MB-Lab) | Iris color and relief textures in V8/V9 | Revision 063bff04e60f3e7c651fda628c30f5d83f3f3078 in [prepare](../source/v9/prepare.py). See [license](../source/v9/license.txt). |
| [OpenSimplex](https://github.com/lmas/opensimplex) | Seeded field in V8, loaded as a starting input in V9 | [noise8.py](../source/v9/noise8.py). V9 replaces the active skin field. |
| [NURBS-Python](https://github.com/orbingol/NURBS-Python) | Cubic B-splines fitted to manually chosen lid controls | [contours.py](../source/v9/contours.py), 139 samples along each lid |
| [PyFastNoiseLite](https://github.com/tizilogic/pyfastnoiselite) and [FastNoiseLite](https://github.com/Auburn/FastNoiseLite) | Wrapper and underlying implementation for the same noise field | Seed 392, 512 × 512. Used for brow placement and skin roughness. |
| [OIDN](https://github.com/RenderKit/oidn) 2.3.3 | External CPU still denoising | [conversion and denoise](../source/v9/den) |
| [ModernGL](https://github.com/moderngl/moderngl), [trimesh](https://github.com/mikedh/trimesh) | Film rasterization, mesh loading and materials | [world7.py](../production/film/world7.py) |
| [Poly Haven](https://polyhaven.com/a/potsdamer_platz) | Greg Zaal's Potsdamer Platz, textures, cabinet, lamp, radio, plant and bookshelf | CC0. Full pack contains selected glTF models, textures and city HDR. |
| [Drei assets](https://github.com/pmndrs/drei-assets), [three-stdlib](https://github.com/pmndrs/three-stdlib/blob/main/src/objects/GroundProjectedEnv.ts) | City lighting source and adapted projection functions | See ground projection block in world7.py. Environment is a projected panorama with foreground geometry. |
| [Filament](https://github.com/google/filament) | cmgen precomputed light maps, not the runtime renderer | Private amb and ibl folders. Compatible release used was 1.56.0. |
| [Rokoko](https://github.com/Rokoko/rokoko-studio-live-blender) | Headless adaptation of retargeting operator, 90 frames of authored poses | [script](../archive/v4/rigging.py), [adapted operator](../archive/v4/rig/operators/retargeting.py), [license](../archive/v4/ROKOKO-LICENSE.md) |
| [CMU motion](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/007/07_01.bvh), [bvh-python](https://github.com/20tab/bvh-python) | Walk excerpt and parsing | [mapping](../archive/v5/mocap.py), [parser license](../archive/v5/BVH-LICENSE). See film credits. |
| [libigl](https://github.com/libigl/libigl) | Smoothed displacement for previous facial poses, normal recomputation | Film expression function in world7.py. No actor capture. |
| [WebXR profiles](https://github.com/immersive-web/webxr-input-profiles/tree/main/packages/assets/profiles/generic-hand) | Right-hand mesh and weights, mirrored for opposite side | Original notice in private/film/webxr-license.txt. Finger rotations are authored. |
| [NVIDIA Warp](https://github.com/NVIDIA/warp) | CPU radial spring solver | [simulation](../archive/v6/sim.py). No full cloth self-collision. |
| [OpenColorIO](https://github.com/AcademySoftwareFoundation/OpenColorIO), [OpenCV](https://github.com/opencv/opencv), [FFmpeg](https://github.com/FFmpeg/FFmpeg) | AgX conversion, flow for earlier hooks, film LUT and encoding | [V6 grading](../archive/v6/grade.py), [film assembly](../production/film/finish7) |

## Attribution to keep

“Infinite, 3D Head Scan” by Lee Perry-Smith, based on work at www.triplegangers.com, licensed under [Creative Commons Attribution 3.0 Unported](https://creativecommons.org/licenses/by/3.0/). Scaled, deformed, shaded and fitted with procedural facial features, hood and respirator.

[Full film credits](../references/film/Last-Human-60s-Credits.txt) · [Hook credits](../references/film/Last-Human-V6-Credits.txt). Preserve the distinction between rendered images and distribution of editable models. The full workspace is private. It includes external data and code with different licenses. Read the individual notices before sharing anything beyond the selected outputs.

## Earlier deliverables in the creator's saved files

Search by exact name if an older export is needed. Six earlier videos were recovered in the repository update. See the [restore guide](RESTORE.md) and [V5 credits](../references/film/Last-Human-V5-Credits.txt). Workspaces may contain earlier variants with similar names.

| Stage | Saved filename |
|---|---|
| Early minute | Last-Human-on-Earth.mp4 |
| First hook | Last-Human-3D-Hook.mp4 |
| V2–V5 | Last-Human-3D-V2.mp4, Last-Human-3D-V3.mp4, Last-Human-3D-V4.mp4, Last-Human-3D-V5.mp4 |
| Local masters | Last-Human-3D-V6.mp4 and Last-Human-on-Earth-60s.mp4 |
| Earlier source deliveries | V7-Face-Blender.zip, Mask-Source.zip and V9-Source.zip |

The early AI-generated portrait is excluded from this code-only pipeline. No synthetic stand-in is recorded as captured human performance.

## V10 • Additional repositories executed

- [SciPy](https://github.com/scipy/scipy/blob/v1.17.0/scipy/interpolate/_cubic.py) 1.17.0 (BSD-3-Clause), installed Python distribution. PchipInterpolator fits each lid to twelve anchors. ndimage.map_coordinates warps iris fibres and gaussian_filter correlates fine roughness. See [preparation](../source/v10/prep.py).
- [perlin-numpy](https://github.com/pvigier/perlin-numpy) from GitHub file blob 2dde62797260205fdb0c1c05588e9470fd39d6ae. The [module](../source/v10/perlin2d.py) runs locally to generate distinct pigment fields and the skin roughness field. [MIT notice](../source/v10/LICENSE-perlin).
- Existing assets retain the V9 credits. [Scene notes and attribution](../source/v10/README.md). The legacy iris textures are loaded for compatibility but V10 uses generated pigment.

## V11 • New dependencies run during preparation

- [Bezier.py](https://github.com/torresjrjr/Bezier.py) evaluates the upper and lower lid contours and nine points for each eyebrow strand. [Code](../source/v11/Bezier.py) and [license](../source/v11/LICENSE1).
- [poisson_disc_sampling](https://github.com/diregoblin/poisson_disc_sampling) places pores and follicle candidates with minimum spacing. [Code](../source/v11/poisson_disc.py) and [license](../source/v11/LICENSE0).
- Exact source blobs, counts, legacy scan credit and render commands are in [V11 notes](../source/v11/README.md). See [prep.py](../source/v11/prep.py) and [geometry](../source/v11/build.py) for data flow.
