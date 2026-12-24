# QA bug tracker

Track reproducible defects with a test ID, environment, revision, steps, severity, fix, and retest evidence. See [Known issues](../KNOWN_ISSUES.md) for verification gaps.

## QA-10 — MP4 cross-dissolve started one frame early

Status: fixed and Windows regression passed. The real export fixture reproduced a mismatch between native preview timing and decoded MP4 frames. FFmpeg's one-based blend counter already includes the initial step, so adding one again skipped the first mix. Export now starts with the expected incoming weight and uses the full configured blend window without changing the frame count.

## QA-04 — Legacy frame keyframe edit included server-owned fields

Status: fixed in the desktop request serialization and verified with two dependency-free contract tests; native Windows smoke still required.

The legacy frame Animate editor keeps the saved keyframe response in its form state. It removed the ID but sent the remaining response fields on PATCH, including `storyboard_frame_id`, `created_at` and `updated_at`. The existing strict backend update contract forbids these fields. The regression test failed on the previous candidate because the request included those exact fields. The client now explicitly serializes only the seven editable transform/timing properties. Partial updates and explicit zero values are preserved. Both contract tests passed after the change; they run in desktop CI. No API schema, data, migrations, or rendering code changed.

Retest on the next exact installed candidate: create a frame-level keyframe, reopen it, edit position and opacity (including zero), save, reopen and verify saved values; then test the existing planner apply/undo/redo workflow. Use disposable data. The previous native installer remains valid evidence only for its own revision.

## QA-06 — Saved visual-layer keyframe edit included response metadata

Status: fixed in the desktop API client; real API and four desktop unit contract tests passed; installed Windows editing retest required.

The layer inspector copies saved keyframes into its edit draft. Like the legacy frame editor, the previous PATCH sent read-only visual_layer_id and timestamps. A new contract test failed on the previous implementation. The client now sends only editable fields, preserving explicit zero values and partial changes. A disposable FastAPI project independently returned 422 for the old payload, then persisted corrected full and partial edits. The original keyframe ID and creation time, and the unrelated frame 47, remained unchanged. A mixed-unit deterministic plan remained read-only until apply; unconfirmed replacement and stale snapshot both returned 409; atomic apply, undo and redo preserved outside keyframes. The original backend paths and schema are unchanged.

Retest: open Layers, select a saved layer keyframe both from timeline and list, change position/opacity, save and reopen; verify IDs and other keyframes through API, then generate and apply a proposal and exercise undo/redo. Use only disposable project data.

Observation: recently inserted atomic apply responses serialize UTC timestamps with a Z suffix, while SQLite reload responses omit it. The timestamp values match after normalizing UTC formatting; no functional history mismatch was observed. Leave the existing wire contract unchanged pending a separate compatibility-reviewed timestamp normalization.
