# Validation record

Measured on existing local masters with FFmpeg 7.1.6. No re-encode. These files predate the V11 stills.

| Master | Format | Integrated | Range | True peak | Black interval starts |
|---|---|---:|---:|---:|---|
| [V6 hook](../checks/v6-qc.json) | 1080p24, 360 frames | -14.1 LUFS | 6.9 LU | -1.8 dBTP | 14.50 s |
| [Visitor](../checks/visitor-qc.json) | 720p24, 1,440 frames | -13.8 LUFS | 8.6 LU | -1.6 dBTP | 17.08, 17.71 and 59.46 s |

Both first audio streams were stereo 48 kHz. Container timestamps and durations agreed with picture to the reported precision. This checks the streams, not individual lip movements or sound events. No qualifying freeze was detected. Review the dark peephole passage around 17 seconds and the final fades before deciding whether anything needs adjustment.

The checker scales picture to 320 pixels wide. It flags at least 98% black for 0.4 seconds or a freeze at the -50 dB threshold for one second. These are screening choices. Dark scenes, slides and intentional pauses can trigger warnings. Motion under a static overlay and brief repeated frames can be missed. Use the source at full resolution for editorial decisions.

## Reproduction

Run the commands in [the studio guide](README.md). Tests cover all profiles and six layouts plus custom dimensions, fractional timing, negative offsets, malformed plans, cue permissions, curve sampling and no-overwrite behavior. With the full archive the decode test sends existing material through FFmpeg to null. It does not evaluate artistic balance. The Blender 4.3.2 example was reopened and the latch measured 38 degrees at frame 61 in a 180-frame vertical scene.

For every new project record the source version, delivery brief, exceptions, reviewer and decision. Keep a mix revision, frame-level motion notes, caption language, license references and a short list of unresolved issues. Only mark a version approved after explicit review.
