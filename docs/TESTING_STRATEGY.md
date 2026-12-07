# Testing strategy

Run backend tests from `apps/backend` with `python -m pytest -q`. Run `npm.cmd ci` and `npm.cmd run build` from `apps/desktop`. Verify the native release with `npm.cmd run tauri -- build --bundles nsis` when Windows tooling is available.

Use an isolated `STUDIO_DATA_ROOT` and disposable QA project for API, persistence, native UI, and media testing. Exercise actual controls and inspect the UI at smaller supported and maximized sizes. Check errors, repeated submissions, keyboard focus, cancellation, recovery, persistence, permissions, and same-range concurrency as applicable. Examine available application and backend logs.

Decode real exports with FFmpeg and FFprobe, then inspect actual playback and representative frames where available. Check timing, corruption, layering, transitions, and audio synchronization as applicable. Use fixture-backed provider tests for protocol behavior and a separately configured and authorized provider for live-model output quality.

Record evidence by commit in [Test results](qa/TEST_RESULTS.md), [Visual review](qa/VISUAL_REVIEW.md), and the [regression checklist](qa/REGRESSION_CHECKLIST.md).
