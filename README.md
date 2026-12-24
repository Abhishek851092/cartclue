# Cartclue · Video production studio

**[Cartclue Auto — topic or script to MP4](studio/AUTO.md)** · [Production instructions](skills/auto-video/SKILL.md)

Plan sound, motion and delivery for new projects, or reopen the archived film. Start with [the studio guide](studio/README.md) for 18 editable profiles and independent size and frame-rate settings.

| Task | Open |
|---|---|
| New brief and shot timeline | [Production workflow](skills/video-production/SKILL.md) · [Profiles](studio/profiles.json) |
| Dialogue, foley, ambience and mix | [Sound design](studio/SOUND.md) · [Mix tool](tools/mix.py) |
| Acting, camera, UI and Blender controllers | [Motion direction](studio/MOTION.md) · [Blender importer](tools/motion_blender.py) |
| Examples | [Vertical short](studio/examples/vertical.json) · [Square explainer](studio/examples/explainer.json) · [60-second film](studio/examples/visitor.json) |
| Verify an existing video | [QC results](studio/QC.md) · [Media checker](tools/media_check.py) |

```bash
python tools/studio.py list
python tools/studio.py init short 30 work/my-cut/plan.json
python tools/studio.py export studio/examples/vertical.json work/example-v1
```

## Last Human on Earth · Archived production

**Current state — V11 still review.** Preserve the twin-filter mask. Await creator feedback before video.

![V11 frontal look](references/v11/V11-01.png)

### Film navigation

**[Restore scenes and all eight original videos](docs/RESTORE.md)** · [V11 source](source/v11/) · [Eye detail](references/v11/V11-03.png) · [Angle](references/v11/V11-02.png)

| Goal | Open |
|---|---|
| Continue from the last conversation | [Current handoff](log/STATUS.md) and [working agreement](AGENTS.md) |
| Run a new controlled experiment | [Project skill](skills/last-human/SKILL.md) |
| Review what failed | [Version history and diagnosis](docs/HISTORY.md) |
| Match art direction and story | [Style and continuity](docs/STYLE.md) |
| Compare actual images | [Review gallery](docs/GALLERY.md) |
| Locate source material, credits and repos | [Source register](docs/SOURCES.md) |
| Restore, verify and package | [Runbook](docs/RUNBOOK.md) |
| Decide whether an iteration helped | [Review protocol](docs/REVIEW.md) |

The 60-second film and the later still studies are separate branches of the creative work. The film uses its earlier visitor. The later mask has never been animated in that film. No final face has creator approval.

### Two ways to use this archive

The **full workspace** includes Git history and an ignored `private/` folder with original renders, Blender scenes and local inputs. Open `private/v11/V11-01.blend` to inspect the base before applying the V11 shot scripts. Watch `private/masters/Last-Human-on-Earth-60s.mp4` for story continuity.

The **source edition** includes the tracked files, historical code, tests, references and Git history. A fresh checkout of main leaves binary inputs on production-assets. Follow the restore guide above. The V9 preparation script can fetch its inputs separately. The film needs the full workspace.

From the extracted root, run `python tools/project.py verify`. With FFprobe installed, run `python tools/project.py verify --full` on the full copy. See [runbook](docs/RUNBOOK.md) before working on a new version.

This is a private production archive. Review third-party licenses and asset rights before redistribution. No public license is granted for the project as a whole.
