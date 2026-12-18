# QA bug tracker

Track reproducible defects with a test ID, environment, revision, steps, severity, fix, and retest evidence. See [Known issues](../KNOWN_ISSUES.md) for verification gaps.

## QA-10 — MP4 cross-dissolve started one frame early

Status: fixed and Windows regression passed. The real export fixture reproduced a mismatch between native preview timing and decoded MP4 frames. FFmpeg's one-based blend counter already includes the initial step, so adding one again skipped the first mix. Export now starts with the expected incoming weight and uses the full configured blend window without changing the frame count.
