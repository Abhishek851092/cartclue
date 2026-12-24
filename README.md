# Last Human on Earth · Studio

**Current state — V9 stills delivered. V10 is on hold.** The creator found the eyes artificial. Keep the V8 twin-filter mask. Wait for the creator to resume the next face study. A request to organize this repo does not authorize rendering.

![V9 frontal look](references/v9/V9-01.png)

## Start here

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

## Two ways to use this archive

The **full workspace** includes Git history and an ignored `private/` folder with original renders, Blender scenes and local inputs. Open `private/scenes/V9-03.blend` to inspect the close-up. Watch `private/masters/Last-Human-on-Earth-60s.mp4` for story continuity.

The **source edition** includes the tracked files, historical code, tests, references and Git history. A fresh clone omits private inputs. The V9 preparation script can fetch its inputs separately. The film needs the full workspace.

From the extracted root, run `python tools/project.py verify`. With FFprobe installed, run `python tools/project.py verify --full` on the full copy. See [runbook](docs/RUNBOOK.md) before working on a new version.

This is a private production archive. Review third-party licenses and asset rights before redistribution. No public license is granted for the project as a whole.
