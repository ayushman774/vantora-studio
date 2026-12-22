# Development status

## Current milestone

v0.20 animation planning. Branch `feature/ai-animation-planning-v020`. Release candidate product revision `7f9e2c5`; v0.19 baseline `d90a3ed`. [Draft PR #21](https://github.com/ayushman774/vantora-studio/pull/21) targets `main`.

| Task | Status | Evidence or remaining work |
| --- | --- | --- |
| V020-01 Repository audit | VERIFIED | Clean source checkout at audit start. Reviewed 17 changed files by scope, current tests, roadmap handover, and both green PR checks. Created persistent release and QA records. |
| V020-02 Planner verification | LIVE_PROVIDER_BLOCKED | Offline deterministic planner, protocol fixtures, validation, timing, scope, timeout and fallback passed. An authorized live endpoint and model have not been configured. Release requires the owner's decision on deferring this optional verification. |
| V020-03 Preview and execution | VERIFIED | Latest native app passed draft edit, playback, pause, resume, replay, scrubbing, conflict cancellation, confirmed apply, Undo and Redo. API readbacks verified saved state. The backend regression suite covered concurrent apply and atomic rollback. |
| V020-04 Full regression | FINAL_NATIVE_SMOKE_PENDING | All 112 backend tests, TypeScript/Vite, both CI jobs, v0.19 API and database comparison, native presets (all three policies), layer/timeline/position, project recovery, imports, character persistence, and prior real MP4 playback/export passed. The remaining installed-candidate smoke is the legacy frame Animate editor and planner approval/history through the shared range save helper. |
| V020-05 Windows release | UPGRADE_VERIFIED | Exact x64 NSIS candidate built from `7f9e2c5`, successfully upgraded from `808a412`, and opened the pre-existing project at default, near-minimum, and maximized sizes. The clean-machine install path for this exact package remains unverified. The backend starts separately. |
| V020-06 Completion | APPROVAL_PENDING | Complete the final installed-candidate smoke, resolve the clean-install limitation and live-model release decision, verify the final PR checks, then obtain explicit merge approval and record the merge commit. |

### December 22 — Legacy frame editor regression follow-up

The isolated Linux checkout reproduced a legacy frame keyframe edit contract bug (QA-04): the UI sent response-only metadata in PATCH requests. The desktop client now projects editable fields only. The new two-test desktop contract suite passes and is wired into CI. A live FastAPI test against a clean, disposable database confirmed the original PATCH returned 422, the corrected full and partial updates succeeded, the original ID and creation timestamp remained intact, and the unrelated keyframe was unchanged. All 112 backend tests and the TypeScript/Vite production build passed.

This source fix requires a new Windows release candidate. The tested previous installer remains recorded above; it does not verify the changed source. Linux Chromium UI smoke was attempted but the browser executable was unavailable. Final native legacy frame edit, planner apply/history, clean-install verification, live-provider decision, final CI and explicit merge approval remain required.

### December 22 — Wider regression and Windows CI

The previous source fix `fa7b466` passed regular CI. The isolated Windows CI workflow on `4d494318` built the x64 NSIS installer, performed a silent clean installation in a fresh runner target, and validated the installed executable ([run 51096876150](https://github.com/ayushman774/vantora-studio/actions/runs/51096876150)). No installer was distributed. This is packaging evidence, not interactive native UI proof.

The wider edit-contract audit also reproduced the analogous layer inspector defect. The client now excludes read-only ownership and timestamps from layer PATCH requests. Four desktop unit contract tests passed, as did the full TypeScript/Vite build and real FastAPI layer edit plus atomic apply/conflict/undo/redo checks. The live test used disposable data, migrated all 17 revisions, and passed SQLite integrity and foreign-key checks. A fresh generated OpenAPI comparison matched all 33 legacy paths and 38 schemas, with exactly two new paths and six new schemas. The changed source requires the new CI installer run and installed native smoke before merge.

The proposal generator is read-only. Apply and history use scoped, atomic range writes. The offline planner is the default; the optional provider remains backend-configured. There is no planner database migration.

## Remaining release gates

1. Installed-candidate native smoke for the legacy frame Animate editor and planner apply/history. Reuse recorded native coverage for unchanged workflows and the complete regression suite for CRUD and isolation.
2. Final candidate clean-install path on an isolated Windows profile or explicit acceptance of the already verified upgrade path.
3. Live-provider verification or the owner's explicit approval to release the deterministic default with optional model validation deferred. Configuration is documented in [AI provider architecture](AI_PROVIDER_ARCHITECTURE.md).
4. Final documentation, CI on the final PR head, and explicit merge approval. Begin v0.21 only after the merge succeeds.

See the [QA matrix](qa/TEST_MATRIX.md), [test results](qa/TEST_RESULTS.md), and [release checklist](RELEASE_CHECKLIST.md).
