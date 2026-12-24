# What changed and what failed

This is a retrospective from existing project files and creator feedback. Older stages have incomplete source coverage. The initial repository commits import this history together. They are not the original production dates.

| Stage | Evidence and method | Problem or finding | Change to carry forward |
|---|---|---|---|
| Early film and 15s hook (V1) | [Early code](../archive/early) and [hook captions](../archive/early/sub.srt) | Creator found the result game-like and rejected static image animation. | Use actual 3D camera, occlusion and depth. Separate a style reference from production assets. |
| V2 | Original MP4 recovered, no isolated V2 source recovered | Realism request persisted. Precise changes are unverified. | Recover the exact file before making a frame-level claim. |
| V3 | [ModernGL](../archive/v3/movie.py), Poly Haven props and PBR maps, spline camera and post | Procedural limbs and architecture read as game assets. | Avoid uniform repetition. Improve light response and anatomy before grading. |
| V4 | [Bake script](../archive/v4/rigging.py), Filament cmgen, Rokoko retarget, OCIO AgX | Latest cmgen failed on the host. Compatible 1.56.0 worked. Initial painted trees and square shoulders broke the silhouette. Dark grade lost glove detail. | Precompute lighting, inspect silhouettes and check dark midtones. Retargeted hand keys are not measured mocap. |
| V5 | [CMU walk mapping](../archive/v5/mocap.py), human scan, Berlin HDR projection | Mask removed for the face experiment. The scan appeared frozen. A brick material leaked onto the signal housing. | Check per-material assignments. Use captured motion only for the approach. Keep separate control of the hand. |
| V6 | [Local spring simulation](../archive/v6/sim.py), [hand and face](../archive/v6/base.py) | V5 opening retained through 8.5 s. 156 frames rebuilt. Fingers did not curl fully. Sleeve dynamics left the chest rigid. Facial motion was small. | Inspect contact at peak extension. Check glove and cuff alignment and compare the two yellow bands. |
| 60s story | [Film source](../production/film/film7.py), [timing](../production/en.srt) | Chain insert looked disconnected. The door interaction needed a readable consequence. | Replaced frames 312–376 with a low shot of foot shadows. Added the empty hall, key insert, bell press and repeated knock. Separate master from V7 stills. |
| V7 face | [Board](../references/v7/V7-Face-Board.png) | Source scan had closed eyes. Hard brow lines, scalp clipping and gaps in hood liner. An AI portrait was excluded after code-only direction. | Added procedural eye surfaces and lining. Fixed camera up vector. Switched to external OIDN because this Blender build lacked integrated denoising. |
| V8 mask | [Front](../references/v8/Mask-01.png) | Creator wanted the earlier mask back. Bright irises, solid brow shape, visible lid border. | Restored twin canisters and centre vent, exposed eyes for review, used iris maps and noise. Freeze respirator geometry. |
| V9 face | [Macro](../references/v9/V9-03.png) and [implementation](../source/v9/build.py) | Added spline contours, projected skin UVs and light reflections. Creator still found eyes artificial. | Stop adding detail without an isolated test. Verify geometric continuity, gaze and shading separately. |
| V10 | [Eyes](../references/v10/V10-03.png) | Globe and cornea added. Eyes still felt artificial. | Refine canthi and brow distribution. |
| V11 | [Close-up](../references/v11/V11-03.png) | Brow density reduced. A temple projection artifact required a fresh render. | Review eyelids and iris response before animation. |

## Specific defects to retain in the regression list

- **Socket discontinuity.** V9 samples a skin projection. The fallback on a missed ray returns a fixed depth and UV. Count misses and visualize their locations before trusting the result. A fallback can hide a broken surface.
- **Patch topology.** The eye is a bounded surface with a procedural bulge and painted iris. A rotated view can expose a hard edge. V10 introduced a globe and separate cornea. The V11 lid remains an overlapping mesh.
- **Uniform highlights.** V7/V8 attached bright geometry near the pupils. V9 uses area lights. Compare highlights as the camera moves and check both eyes independently.
- **Denoising.** A clean image can lose pores and fine hair. Preserve the raw frame and compare crops before selecting a blend. OIDN on this host needed little-endian PFM. The V9 accent uses a 9% raw blend, the other views use 10%.
- **Unverified success.** Earlier scripts could continue to denoise stale frames after Blender errored. Use a fresh working directory and fail on a nonzero exit. Require newly created outputs.
- **Under-sampled QC.** A contact sheet shows composition, not exact collision. Inspect adjacent frames for contact, motion and popping. Never assign a 10/10 score as a substitute for approval.

## V10 • Stills only

The eyes now have spherical backs, inset radial pigment, a transparent corneal cap and a shared fixation point. The skin around each eye is an annular mesh with projected UVs. The transition overlaps the scan and is not welded. The lower wet line is a curve. No fluid solver or optical calibration was used.

The initial macro camera rolled due to a mismatched up axis. The first orbit test exposed a hard circle near the temple because the minimum globe height continued beyond its radius. A tangent extension and smaller cavity resolved the obvious disc. Broad specular reflections made the pupil cloudy. Disabling large glossy lights globally then suppressed the hood rim in the frontal test. Retain rear reflections for the wider shots. Inspect the inner corners and synthetic brow pattern before approving this look.

## V11 • Corner anatomy and brow density

The creator still found V10 eyes artificial. Retain gas mask geometry and compare on the same cameras. The first trial added a pink medial canthus, tear line, curved veins, tapered folds, 1,071 individually placed brow curves and a seeded 4,526 point relief field. The brows had a blocky medial edge and the iris was too amber in the macro. The second trial uses 857 slimmer brow curves with a gradual density falloff, more muted pigment, reduced caruncle height and two small reflecting sources. The lid is still a separate surface and direct lighting cannot reproduce a measured human eye.

## Studio infrastructure

Separated project type from aspect ratio and rate. Replaced film-only assumptions for new projects with selectable briefs, cue sheets, motion controllers and [measured QC](../studio/QC.md). Keep historical scripts unchanged for reproduction.
