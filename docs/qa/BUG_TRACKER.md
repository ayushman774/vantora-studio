# QA bug tracker

Track reproducible defects with a test ID, environment, revision, steps, severity, fix, and retest evidence. See [Known issues](../KNOWN_ISSUES.md) for verification gaps.

## QA-10 — MP4 cross-dissolve started one frame early

Status: fixed and Windows regression passed. The real export fixture reproduced a mismatch between native preview timing and decoded MP4 frames. FFmpeg's one-based blend counter already includes the initial step, so adding one again skipped the first mix. Export now starts with the expected incoming weight and uses the full configured blend window without changing the frame count.

## QA-04 — Legacy frame keyframe edit included server-owned fields

Status: fixed in the desktop request serialization and verified with two dependency-free contract tests; native Windows smoke still required.

The legacy frame Animate editor keeps the saved keyframe response in its form state. It removed the ID but sent the remaining response fields on PATCH, including `storyboard_frame_id`, `created_at` and `updated_at`. The existing strict backend update contract forbids these fields. The regression test failed on the previous candidate because the request included those exact fields. The client now explicitly serializes only the seven editable transform/timing properties. Partial updates and explicit zero values are preserved. Both contract tests passed after the change; they run in desktop CI. No API schema, data, migrations, or rendering code changed.

Retest on the next exact installed candidate: create a frame-level keyframe, reopen it, edit position and opacity (including zero), save, reopen and verify saved values; then test the existing planner apply/undo/redo workflow. Use disposable data. The previous native installer remains valid evidence only for its own revision.
