# Development status

## Current milestone

v0.20 animation planning. Branch `feature/ai-animation-planning-v020`. Audited product revision `808a412`; v0.19 baseline `d90a3ed`. [Draft PR #21](https://github.com/ayushman774/vantora-studio/pull/21) targets `main`.

| Task | Status | Evidence or remaining work |
| --- | --- | --- |
| V020-01 Repository audit | VERIFIED | Clean source checkout at audit start. Reviewed 17 changed files by scope, current tests, roadmap handover, and both green PR checks. Created persistent release and QA records. |
| V020-02 Planner verification | AUTOMATED_TESTS_PASSED | Windows suite covers direction, fades, holds, timing units and bounds, scope, provider validation, timeouts, and fallback. The latest FastAPI runtime also returned offsets 0, 12, and 16 for a 120 px move over 0.5 seconds followed by four frames of hold. A live model remains pending authorization and configuration. |
| V020-03 Preview and execution | VERIFIED | Latest native app passed draft edit, playback, pause, resume, replay, scrubbing, conflict cancellation, confirmed apply, Undo and Redo. API readbacks verified saved state. The backend regression suite covered concurrent apply and atomic rollback. |
| V020-04 Full regression | MANUAL_VERIFICATION_PENDING | Desktop build, existing data, and edited-shot playback passed. The native WAV file picker, soundtrack placement, restart persistence, and synchronized audio plus cross-dissolve MP4 download passed. The Windows export fix for temporary paths containing # passed all 112 backend tests. Native PNG import, preview, reopen, picker cancellation, malformed-file rejection, and valid retry passed. Native export under a temporary path containing # passed. Projects retry after backend recovery and PNG preview after restarting both processes passed in the rebuilt Windows app. Native motion preset Preserve, Update, Replace cancellation, Undo, and Redo passed. Visible-layer playback, looping, scrubbing, keyframe drag, and character positioning passed in the native editor. Native layer creation, transforms, ordering, storyboard compositing, and two-layer MP4 export with matching soundtrack passed. Decoded exports also verified occlusion in both stack orders. Native character creation, continuity editing, reference import, and restart persistence passed. Automatic backend status recovery, disconnect detection, and stalled-response recovery passed in the rebuilt Windows app. Confirmed preset replacement, Undo and Redo passed using an atomic range write with unchanged outside keyframes. Native Preserve and Update retesting on the shared endpoint and remaining legacy checks are open. |
| V020-05 Windows release | MANUAL_VERIFICATION_PENDING | Latest x64 NSIS package built from `808a412`. Prior installer passed; check the exact updated candidate and upgrade path before release. |
| V020-06 Completion | NOT_STARTED | Finish required checks, obtain user approval, merge, and record the resulting revision. Keep v0.21 gated. |

The proposal generator is read-only. Apply and history use scoped, atomic range writes. The offline planner is the default; the optional provider remains backend-configured. There is no planner database migration.

Next native task is V020-04, the remaining full regression matrix. The live model portion of V020-02 remains blocked. Use the latest packaged app with the current backend and the disposable QA project. Follow the [QA matrix](qa/TEST_MATRIX.md) and update [Test results](qa/TEST_RESULTS.md).
