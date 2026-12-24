# Cartclue video studio

Use one plan per cut and delivery format. A profile supplies starting choices. The brief, source cadence, platform contract and editorial intent take precedence. All examples are planning data. No model, cloud key, GPU, music download or source archive is needed for planning.

## Start a project

From the repository root use Python 3.12. FFmpeg and FFprobe are needed for audio and media inspection. Only the optional controller import needs Blender.

```bash
python tools/studio.py list
python tools/studio.py init tutorial 120 work/demo/plan.json --format wide --fps 30
python tools/studio.py check work/demo/plan.json
python tools/studio.py export work/demo/plan.json work/demo/v01
python -m unittest discover -s tests -v
```

Edit the plan before export. A new plan contains one placeholder shot and no cues or keys. Use a new output directory for each revision. A two-hour interview can have a handful of tracks confined to the opening and closing titles. Avoid baking unused channels across the whole show.

| Goal | Starting profiles | Editorial decision |
|---|---|---|
| Story and performance | cinematic, horror, mythology, animation | Choose a viewpoint, identify each physical contact and decide which reactions need silence |
| Vertical and conversion | short, product | Show the product or consequence early. Leave a readable hold after the last change |
| Teaching | explainer, tutorial | Align each label to the first mention. Keep the final state on screen for a reader |
| Spoken and factual | podcast, interview, documentary, vlog | Build a dialogue edit, protect breath and geography, then add supporting pictures |
| Fast action | gaming, sports | Match native acquisition cadence, check HUD and score legibility, label replays |
| Minimal or special | ambient, music-visual, silent, custom | Decide whether any audio belongs. Use supplied cleared material only |

Formats are wide 1920×1080, vertical 1080×1920, portrait 1080×1350, square 1080×1080, cinema 3840×1608 and uhd 3840×2160. Custom example: `--format 1440x1080 --fps 30000/1001`. Enter seconds or a fraction. The planner rounds total runtime to a whole frame. Use the intended display dimensions for square-pixel work. Anamorphic, HDR, multichannel and broadcast deliveries need separate conformance review.

## Three working examples

- [Vertical 6 s](examples/vertical.json) connects a latch rotation with contact foley. The camera returns to the opening position.
- [Square explainer](examples/explainer.json) uses 30000/1001 fps. The marker arrives on frame 123. The UI click begins on that frame.
- [Visitor 60 s](examples/visitor.json) reflects the original story beats and selected sound events. The cues are timing references, not isolated audio files. The 15 s hook has a different timeline.

## Plan contract

- Set `profile`, `size`, `fps`, `frames`, `audio`, `target_lufs` and `max_dbtp`. A null loudness target skips that comparison. Use a silent profile for no stream.
- Use unique IDs across shots, cues and tracks. Shots cover the entire timeline without gaps. Use a deliberate hold or black shot for a pause. Start is inclusive, end exclusive. Shot 0–30 at 30 fps displays frames 0 through 29. Layered sound cues can overlap.
- [Sound workflow](SOUND.md) describes spotting, source trims, stem treatment and metering. [Motion workflow](MOTION.md) describes blocking, camera, graphics and Blender. CSV exports contain planning values. Import them as text when using spreadsheets with untrusted notes.
- First approve a representative sequence with dialogue, movement and the busiest transition. Check a phone crop, mono audio and subtitle timing before repeating the treatment. Preserve the source cut and make each reframe independently.
- Keep footage, audio, drafts and paid assets under ignored work/ or approved private storage. Record the source, contributor, usage scope and expiry. Save approved recipes, test findings and version history separately. The legacy asset branch is a snapshot of Last Human only.

## Inspect an existing master

```bash
python tools/media_check.py private/masters/Last-Human-on-Earth-60s.mp4 --plan studio/examples/visitor.json
python tools/media_check.py private/masters/Last-Human-3D-V6.mp4
```

Use your own local path without restoring the archive. Add `--strict` for exit 2 on warnings. FFmpeg decodes to null. The report uses the first ordinary video stream and first audio stream. It checks coded size, average cadence, available frame counts and timing metadata, loudness, true peak, and signs of black or frozen pictures. It cannot check pronunciation, perceived sync, rights, material realism or edit quality. See [measured results](QC.md).
