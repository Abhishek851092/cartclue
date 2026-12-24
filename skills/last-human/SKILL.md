---
name: last-human
description: Continue the Last Human on Earth code-driven CGI project. Use for look development, version comparisons, render checks, shot planning, credits and production handoffs.
---

# Last Human production procedure

Use the project root as working directory. This is a repository-local procedure. Consult [handoff](../../log/STATUS.md), [style](../../docs/STYLE.md) and [review criteria](../../docs/REVIEW.md). Use the [runbook](../../docs/RUNBOOK.md) for commands.

## 1 · Establish scope

- Restate the creator's immediate deliverable and what is paused in one line. Preserve the last explicit stop instruction until superseded.
- Choose a version ID, shot ID and baseline filename. Check git status and available private assets. If the archive is partial, note missing sources before claiming a reproduction.
- If a tool or repo is suggested, identify the relevant function, license, test input, cost and fallback. An installed package alone is weak evidence. Require an actual import or executable, input, output and visible or measurable change.

## 2 · Isolate one visual variable

- For an eye study, compare the same pose and exposure. Use a light-neutral diagnostic view before a dramatic grade. Move the camera laterally to test the apparent depth of the cornea. Evaluate changes with and without the denoiser.
- For a face pose, use small asymmetric changes in lid aperture, brows and gaze. Check both sides of the mesh. Keep the hood and mask unchanged unless requested. Confirm the filter silhouette survives framing.
- For contact work, record object positions before, during and after impact. Check gaps, penetration and altered hand length. Time contacts against the appropriate audio master.
- For motion, retain actual 3D parallax and deformation. Preserve the saved voice and pauses where applicable. Do not add sound or a motion test to a still-only task.

## 3 · Capture reproducible evidence

1. Copy the baseline into a new working folder. Preserve the exact code and dependency revisions used. Check input hashes.
2. Name the intervention and predicted improvement. Choose a measurable check and a visual rejection criterion in advance.
3. Produce a small test, inspect it, then change one parameter family at a time. Record failures, relevant log excerpts, errors, paths and fixes. Use stable camera transforms, color management and random seeds for A/B comparisons.
4. When authorized, render the intended resolution. Verify output dimensions, broken links, missing textures, frozen or black frames, audio sync and names as relevant. Review the final files themselves.
5. Keep a raw reference and the selected finish separate. Distinguish measured outcomes from aesthetic judgment and user approval. Show images first if the user requests them.

## 4 · Close the loop

- Enter a dated observation with the journal command. Update the project handoff, gallery, attribution file and history. Tag status as tested, failed, proposed, paused, delivered or approved.
- Recheck package integrity. Commit only intended project changes. Do not silently declare the work approved or overwrite a previous deliverable.
- Give the creator a short Hinglish handoff with files, actual changes, unresolved limitations and the next relevant decision. Do not promise unattended repository updates.
