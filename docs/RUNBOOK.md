# Local operations

Run commands from the extracted repository root. The tested host uses Linux, Python 3.12, Blender 4.3.2 with Cycles CPU, FFmpeg, FFprobe, ImageMagick and Intel OIDN 2.3.3. On Windows use Blender directly for packed scenes or a Linux environment with these tools for Bash scripts.

## Restore and inspect

For GitHub use the [branch restoration instructions](RESTORE.md). The notes below describe standalone handoff ZIPs.

1. Keep the complete ZIP private. Extract it including the hidden .git directory. Run `git status --short` and `git log --oneline`. No push remote is configured.
2. Run `python tools/project.py verify` for tracked content. Use `python tools/project.py verify --full` to verify private inputs, film frame counts, audio duration and glTF links as well. [Scene report](../checks/scenes.json) records the imported Blender files. Recheck after scene edits with `blender -b -t 3 --disable-autoexec --python-exit-code 1 -P tools/inspect_blender.py`.
3. Open private/scenes/V9-01.blend through V9-04.blend. The embedded material inputs travel with these scenes. The offline external denoiser and final blend are separate from the Blender render.
4. The smaller source archive contains Git history and documents. It omits private/. Asset hashes remain visible. Keep the complete ZIP to resume the film.

## Stage a copy without rendering

Run `python tools/project.py stage v11` or use v7, v8, v9, v10 or film. The tool copies the necessary private inputs into work/ and refuses to overwrite an existing workspace. Use work/v11 for current stills and work/feature/film for the film. The historical snapshots under archive/ are references, with some original path and dependency assumptions. The V4 adapter omits UI and preferences handling. No automatic download of plugins occurs.

## Still build after authorization

In a fresh virtual environment install `python -m pip install -r requirements-faces.txt`. Stage V9, then enter work/v9. The working copy already contains prepared arrays. Running `python prepare.py` verifies the raw sources and rebuilds them. With only the small archive, copy source/v9 to work/v9 and first run prepare.py with network access. A changed upstream hash should be investigated. Do not blindly turn off checksum verification.

Run `bash render.sh` for four existing poses. It writes editable scenes and raw stills. Use the [V9 finishing instructions](../source/v9/README.txt) and `bash finish.sh` for OIDN and ImageMagick. If Blender reports an error, stop before using an older image. Save files into a new version directory. Never overwrite a published reference.

## Film rebuild only after a separate request

Use a separate environment with requirements-film.txt. An EGL OpenGL context is required. The full archive provides the original stereo mix, captions, meshes, lighting maps, motion arrays and film.cube. Stage the film. In work/feature/film the historical commands are:

```bash
bash run7 0 456
bash lowrun 312 377
bash run7 456 1440
bash finish7
```

The insert covers 65 frames. finish7 uses 312 + 65 + 79 + 984 frames and writes work/feature/The-Visitor.mp4. Inspect the delivered master for editorial intent. The active scripts reflect the last available edits, including lighting tweaks after the first block began rendering. Exact pixel equality with the original is unverified. The film has no path to automatically import V9 into the visitor rig.

## Record a session

Use a short unique slug. The command appends an independent Markdown entry using UTC. Replace all example fields before running.

```bash
python tools/project.py record shot-id --status tested \
  --request "Creator brief" --change "Exact change and version" \
  --evidence "Paths and observation" --problem "Remaining issue" \
  --next "Next action or stop condition"
```

Review git diff and untracked files. Update log/STATUS.md, docs/HISTORY.md, source register and gallery. When files in the inventory change, review them before running `python tools/project.py index` on the full copy. Run verify --full and commit named files. Do not add private or work to Git. Do not commit local secrets, caches or raw credentials.

Use `python tools/package.py` on a clean, verified full repository to create fresh archives under dist/. The tool identifies the commit in the filenames. Save new handoff archives deliberately. Nothing runs in the background. If the workspace is lost, use the latest complete ZIP.
