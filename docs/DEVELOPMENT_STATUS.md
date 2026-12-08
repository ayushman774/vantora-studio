# Development status

## Current milestone

v0.20 animation planning. Branch `feature/ai-animation-planning-v020`. Audited product revision `808a412`; v0.19 baseline `d90a3ed`. [Draft PR #21](https://github.com/ayushman774/vantora-studio/pull/21) targets `main`.

| Task | Status | Evidence or remaining work |
| --- | --- | --- |
| V020-01 Repository audit | VERIFIED | Clean source checkout at audit start. Reviewed 17 changed files by scope, current tests, roadmap handover, and both green PR checks. Created persistent release and QA records. |
| V020-02 Planner verification | AUTOMATED_TESTS_PASSED | Windows suite covers direction, fades, holds, timing units and bounds, scope, provider validation, timeouts, and fallback. The latest FastAPI runtime also returned offsets 0, 12, and 16 for a 120 px move over 0.5 seconds followed by four frames of hold. A live model remains pending authorization and configuration. |
| V020-03 Preview and execution | MANUAL_VERIFICATION_PENDING | Latest native app generated and played a movement to frame 36, scrubbed to frame 13, and preserved saved frames after conflict cancellation. Native draft edit, confirmed apply, Undo and Redo passed with API readback. Browser smoke covered pause and replay; those two interactions still need native evidence on this revision. |
| V020-04 Full regression | MANUAL_VERIFICATION_PENDING | 110 Windows backend tests passed, including concurrent apply and real export. Desktop build passed. The edited QA shot was exported, decoded, and inspected during playback. Complete the remaining native matrix. |
| V020-05 Windows release | MANUAL_VERIFICATION_PENDING | Latest x64 NSIS package built from `808a412`. Prior installer passed; check the exact updated candidate and upgrade path before release. |
| V020-06 Completion | NOT_STARTED | Finish required checks, obtain user approval, merge, and record the resulting revision. Keep v0.21 gated. |

The proposal generator is read-only. Apply and history use scoped, atomic range writes. The offline planner is the default; the optional provider remains backend-configured. There is no planner database migration.

Next native task is the remaining V020-03 workflow. The live model portion of V020-02 remains blocked. Use the latest packaged app with the current backend and the disposable QA project. Follow the [QA matrix](qa/TEST_MATRIX.md) and update [Test results](qa/TEST_RESULTS.md).
