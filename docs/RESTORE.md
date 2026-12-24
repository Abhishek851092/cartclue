# Rebuild the private workspace

The default branch holds source, face studies, credits and checks. The [production-assets branch](https://github.com/Abhishek851092/cartclue/tree/production-assets) contains the original binary payload, including third-party inputs. Keep the repository private. Copy only authorized, credited releases out of this project.

## From a Git clone

Use Python 3.12, Git and FFprobe. Keep about 2 GB free. Run these commands from the repository root. The fetch is useful for a single-branch clone. No branch checkout is needed.

```bash
git fetch origin production-assets:refs/remotes/origin/production-assets
python tools/project.py verify
python tools/restore.py
python tools/restore_early.py
python tools/project.py verify --full
```

Restore into a fresh working tree. The first restore refuses to touch an existing private directory. The second skips identical files and refuses to replace different ones. Neither script runs scene code. If a check fails, compare the branch versions before retrying. The file checks are recorded in [files.json](../checks/files.json), [volumes.json](../checks/volumes.json) and [exports.json](../checks/exports.json).

## From ZIP downloads

Extract [source](https://github.com/Abhishek851092/cartclue/archive/refs/heads/main.zip) and [assets](https://github.com/Abhishek851092/cartclue/archive/refs/heads/production-assets.zip) side by side. In cartclue-main run the following.

```bash
python tools/restore.py --parts ../cartclue-production-assets/restore
python tools/restore_early.py --parts ../cartclue-production-assets/earlier
python tools/project.py verify --full
```

## Where things land

| Path | Contents |
|---|---|
| private/v11/V11-01.blend | Packed base before camera, temple and lighting overrides. See [V11](../source/v11/README.md). |
| private/v10/ | V10 base and tests |
| private/scenes/ | Ten V7–V9 scenes |
| private/masters/ | V6 hook and later 60-second master |
| private/film/ and private/voices/ | Environment, props, textures and dialogue stems |
| work/earlier/ | First minute, first 3D hook and V2–V5 original video exports |

The 76 ordered restore volumes form one ZIP. The earlier folder contains original MP4 bytes split per title. Leave names and ordering intact. Do not extract individual volumes. The original videos are retained without conversion. The early portrait excluded by the creator's code-only direction is outside this archive.

## Original video inventory

| Filename | Runtime | Pixels | Frames |
|---|---:|---:|---:|
| Last-Human-on-Earth.mp4 | 60 s | 1280 × 720 | 1,440 |
| Last-Human-3D-Hook.mp4 | 15 s | 1920 × 1080 | 360 |
| Last-Human-3D-V2.mp4 | 15 s | 1920 × 1080 | 360 |
| Last-Human-3D-V3.mp4 | 15 s | 1920 × 1080 | 360 |
| Last-Human-3D-V4.mp4 | 15 s | 1920 × 1080 | 360 |
| Last-Human-3D-V5.mp4 | 15 s | 1920 × 1080 | 360 |
| Last-Human-3D-V6.mp4 | 15 s | 1920 × 1080 | 360 |
| Last-Human-on-Earth-60s.mp4 | 60 s | 1280 × 720 | 1,440 |

The V2 video survives. Its isolated source does not appear in this collection. Later character tests are stills only. No V11 video was produced.
