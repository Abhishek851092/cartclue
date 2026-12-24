# Sound design and mixing

## Spot the scene before collecting sounds

Watch once muted. Write down what changes, who hears it, where they stand and what they should notice next. Listen once without picture. The central event should still be easy to follow. Mark intentional silence and any audio that must carry across a cut.

| Bus | What belongs here | How to check it |
|---|---|---|
| DX | Recorded conversation and sync dialogue | Check mouth closures and plosives at full speed. Choose one clear mic before combining tracks |
| VO | Narration or guide voice | Test names, contractions, language changes and emotional pauses. Keep words distinct on a phone |
| AMB | Interior tone, wind, street, crowd | Carry a consistent bed beneath edits. Move perspective when the listener moves |
| FOLEY | Feet, cloth, keys, latch and hand contact | Match weight, surface, hand side and distance. Compare the contact in adjacent frames |
| FX | Designed impacts, mechanical layers and transitions | Assign one leading transient. Mute extra layers and retain only audible improvements |
| UI | Meaningful interaction feedback | Reserve a consistent cue for a state change. Avoid repeated clicks for passive motion |
| MX | Supplied, cleared music files | Log source, scope and expiry. Preserve deliberate gaps. Keep narration intelligible |

## Build cues

Use a plan cue such as the following with your own cleared local clip. Source paths resolve from the plan directory.

```json
{"id":"latch-hit","bus":"FOLEY","start":60,"end":79,"offset_ms":0,"trim_samples":960,"gain_db":-9,"source":"clips/latch.wav","rights":"owned","note":"Align the first hard contact to the catch"}
```

At 30 fps, frame 60 begins at sample 96,000 on the 48 kHz clock. A 960-sample trim removes 20 ms of lead-in after resampling. A positive offset delays onset while the end stays fixed. Negative offsets permit a pre-lap if they remain in the timeline. The Visitor bell at frame 192 plus 30 ms lands at 8.030 seconds, sample 385,440. Use an offset for the audible event, not a blanket delay on the mix.

1. For a heavy door, align a small, sharp contact with the latch. Put body resonance behind it and allow the tail to play into the reaction. Use the recorded material to set decay. Preserve the quiet before the reveal.
2. For an instructional click, check the frame where the state actually changes. Omit the extra cue if the recorded application already supplies clear feedback.
3. For interviews, fill editorial holes with matching room tone. Use short equal-power fades on unrelated beds, check phase on correlated mics, and keep breaths that carry a change of thought.
4. For action, separate the main hit from crowd and movement. Check dialogue, then effects, then all buses together. Avoid constant maximum density.

## Audition, premix and finish

```bash
python tools/mix.py work/demo/plan.json
python tools/mix.py work/demo/plan.json --output work/demo/premix.wav
python tools/media_check.py work/demo/premix.wav
```

The first command mixes to a null sink. Each cue must name a file and declare owned, licensed or public-domain rights. This declaration is a record of your assessment. It cannot verify a license. The examples intentionally omit source paths. Supply real recorded clips before using the mixer. No sounds are generated or fetched.

The mixer takes the first audio stream, converts to 48 kHz stereo, trims, sets cue gain, offsets in samples and sums without automatic normalization. A short clip ends naturally. A long cue cuts at its exclusive end. Edit sustained sounds with fades before use. The output is a 32-bit float stereo premix. Peaks can exceed full scale. Bus names organize editing and do not create separate processed stems. Make separate plans per bus if independent WAVs are needed. For surround or immersive work preserve the original layout in a dedicated session.

- Start with the voice at a comfortable monitor setting. Bypass processing frequently. Reduce rumble only as needed, de-ess harsh syllables selectively and compare loudness-matched before/after versions. Avoid gating breath tails.
- Automate the competing bed down around dense words. Try a 3 dB reduction first, restoring it during a real pause. If the result pumps, lengthen the recovery or use manual rides. Check the effect at low volume.
- A nearby source usually has a stronger direct signal. For a sound behind a door, audition less high-frequency detail and more indirect room response. Keep a clear transient when the action needs it. Check left/right consistency after a reverse angle.
- Compare stereo, summed mono, earbuds and a phone speaker. Listen for disappearing ambience, brittle consonants, masking, clipped edits, harsh sibilance and loudness jumps between sections. Review the encoded file again.
- The supplied -14 to -16 LUFS choices and -1.5 dBTP ceiling are editable internal starting points. Apply the actual delivery brief. LUFS measures integrated loudness, LU describes relative difference, and dBTP estimates peaks between samples. The checker flags loudness more than 1 LU from a specified target. It applies no automatic gain, limiter, EQ, ducking or mastering.
