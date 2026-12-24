# Motion direction and animation

## Block the idea

Describe the visible change in one sentence. Mark the first readable pose, anticipation, contact, reaction and final hold. Start with only those poses. View the silhouette at phone size before adding overlap, particles or blur. Use one point of attention per beat.

| Shot | Primary move | Secondary motion | Reject the pass if |
|---|---|---|---|
| Face or reaction | Gaze to a named target, head follows when motivated | Lids track the globe, brows respond asymmetrically, chest breathes | Eyes diverge, lid clips or a blink hides the reaction |
| Walk or run | Shift weight over the supporting foot | Pelvis turns, shoulders counter, sleeves follow | Planted toe drifts or the body floats on contact |
| Hand and prop | Reach, open fingers, make contact, transfer load, release | Thumb opposes fingertips, cuff trails | Fingers intersect or the prop jumps at a constraint switch |
| Product | Reveal silhouette, then one functional feature | A material highlight travels as angle changes | Camera hides the feature or label motion smears text |
| Chart or title | Move one marker to the explained value | Label settles and remains readable | A number overshoots a factual value or the viewer must read during rapid movement |
| Gameplay or sport | Follow the decisive action | Reframe only when the subject approaches the edge | HUD, ball or other participant disappears |
| Documentary or interview | Orient with a wide shot, preserve the eye line | Motivated cutaway or small reframe | Movement suggests an event the source cannot support |

## Curves and timing

Each track is one scalar channel. Keys are [zero-based frame, value, outgoing easing]. Frames strictly increase. The final easing is unused. Only the first through last keyed frames are exported. Place explicit first and last keys to cover the entire shot.

| Curve | Behaviour | Good fit |
|---|---|---|
| hold | Keep current value until next key | Locked camera, discrete state |
| linear | Constant rate | Steady pan, unchanging conveyor |
| smooth | Zero slope at each end | Composed arrival, panel movement |
| accelerate | Cubic departure from rest | Initiating a reach or falling graphic |
| settle | Cubic approach to rest | Finishing a slide or recoil |

Use explicit keys for recoil and follow-through. A smooth curve at every key produces repeated stops. For an uninterrupted move maintain velocity across intermediate keys. Inspect a graph of displacement per frame. Verify real-time playback after any retime. Recompute cue positions from event time using the new cadence, including fractional rates.

### Worked example

The [vertical latch](examples/vertical.json) holds to frame 48, rotates to 38 degrees on frame 60, settles at 34 by frame 69 and returns to zero at frame 179. The foley onset shares frame 60. Camera movement finishes before the latch hits. At 30 fps, 12 frames are 400 ms. Rebuild the timing by duration for another frame rate. Keep a contact pose fixed if the surface is fixed.

## Blender controller import

```bash
python tools/studio.py export studio/examples/vertical.json work/latch-v1
blender -b --factory-startup --python-exit-code 1 -P tools/motion_blender.py -- studio/examples/vertical.json work/latch-v1/motion.csv work/latch-v1/controllers.blend
```

The importer creates new empty objects named Studio.Camera and Studio.Latch. It sets render size, rate and range on the copy. A zero-based CSV frame becomes Blender frame 1. The example contact appears at Blender frame 61. Use a fresh export from the same plan. The importer accepts location_x/y/z in m, rotation_x/y/z in deg, and scale_x/y/z in factor, written as Object.channel_axis. It assumes one Blender unit per metre and converts degrees to radians. The general CSV planner also accepts other scalar units for other editors.

Position the hinge pivot on the pin. Parent or constrain the moving piece to the controller while preserving its initial world transform. Connect the camera controller to a camera parent. Check the local axes and scale before applying. The generated controls are unbound. They do not retarget an actor, solve collisions or create a finished camera rig. Curves are sampled at integer frames. Inspect subframe interpolation separately when using motion blur.

## Camera and physical interaction

1. Choose a fixed view when the viewer should search the frame. Use a push for a discovery, a lateral move for depth, and a pullback to reveal context. Decide where the move stops before adding shake.
2. Keep spatial relationships consistent. Establish a new angle before crossing a line of action. Use measured parallax between foreground, subject and background. A crop cannot expose an unseen surface.
3. For a held object, mark the exact local contact point. Evaluate the distance from the hand in world space before, during and after the grip. Match world transforms on the switch frame, then release with the outgoing velocity. Compare motion with and without blur.
4. For capture, preserve the original take. Check rest pose, handedness, scale, joint axes and time base. Retarget root motion once. Stabilize planted contacts before smoothing noisy joints. Compare against the original performance.
5. Simulate cloth after body timing is locked. Start with collision proxies, inspect fast contacts and increase substeps only where penetration occurs. Cache per take. Check whether secondary motion settles after the main mass stops.
6. For text and diagrams, establish the final readable layout first. Watch a silent pass with captions. Leave the final result visible long enough to read aloud. Use a stable alternative for rapid zooms or repeated flashes.

## Delivery review

Inspect frames immediately before, on and after every contact. Listen for the transient at playback speed. Review a wide and a phone crop independently. Check eyes, wrists, labels, subtitle clearance, hard cuts and loop endpoints. Keep notes with frame, issue, expected result and retest result. Never remove a long hold automatically because a detector flagged it.
