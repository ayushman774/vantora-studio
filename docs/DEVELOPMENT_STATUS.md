# Development status

## Current milestone

v0.21 Director Agent. Branch `feature/director-agent-v021` starts from the v0.20 merge commit `0119fbb3c8efbc00c1c225cc8b22979c496d4968`.

| Task | Status | Evidence or remaining work |
| --- | --- | --- |
| V021-01 Director architecture and responsibility boundaries | COMPLETE | [Architecture](ARCHITECTURE.md#director-agent-boundaries) defines episode scope, review, provider boundaries, and atomic application. |
| V021-02 Structured scene and shot planning schemas | COMPLETE | Strict request, proposal, and approved-apply contracts. Windows backend regression passed all 132 tests. |
| V021-03 Agent provider integration | COMPLETE | Deterministic default and optional Chat Completions adapter verified with a local HTTP fixture. Live-model verification remains deferred. |
| V021-04 Camera framing and movement recommendations | COMPLETE | Local drafts use supported camera cues and destination-specific defaults. The model adapter validates camera direction on every proposed shot. |
| V021-05 Shot duration and pacing recommendations | COMPLETE | Local drafts use explicit shot timing or recognized pacing cues. Model prompts request per-shot pacing and existing frame bounds apply. |
| V021-06 Character placement and action instructions | COMPLETE | Local drafts separate explicit blocking and action. Model drafts require a visible action or a static beat per shot and allow empty placement for character-free shots. |
| V021-07 Dialogue and emotional direction | COMPLETE | Local drafts preserve labeled dialogue and emotional direction in separate fields. Model guidance preserves supplied lines and supports silent shots. |
| V021-08 Director workspace UI | COMPLETE | Read-only scoped proposal endpoint, desktop review workspace, and native Windows development-app previews verified. |
| V021-09 Editable shot proposals and human approval | COMPLETE | Editable drafts, explicit approval, atomic SQLite application with persistent retry receipts, and native append verified. |
| V021-10 Integration with existing scene, shot, and storyboard APIs | COMPLETE | Existing production and storyboard API lifecycle verified through backend restart. Desktop shot direction panel implemented. Native reopened shot verified; native panel verification remains in V021-11. |
| V021-11 Regression tests and release verification | IN PROGRESS | Local regression and v0.20 data/API compatibility established. Expanded browser and installed-native acceptance plus v0.20 installer upgrade workflows pending final hosted results. |

## v0.20 release record

[PR #21](https://github.com/ayushman774/vantora-studio/pull/21) merged into `main` at `0119fbb3c8efbc00c1c225cc8b22979c496d4968`. The owner approved release with the verified deterministic planner as default and deferred optional live-model verification. Live-provider output remains unverified.

v0.20 animation planning. Branch `feature/ai-animation-planning-v020`. Release candidate product revision `41b72fe` (subsequent verification-only changes do not alter desktop/backend product code); v0.19 baseline `d90a3ed`. [PR #21](https://github.com/ayushman774/vantora-studio/pull/21) merged into `main`.

| Task | Status | Evidence or remaining work |
| --- | --- | --- |
| V020-01 Repository audit | VERIFIED | Clean source checkout at audit start. Reviewed 17 changed files by scope, current tests, roadmap handover, and both green PR checks. Created persistent release and QA records. |
| V020-02 Planner verification | LIVE_PROVIDER_DEFERRED | Offline deterministic planner, protocol fixtures, validation, timing, scope, timeout and fallback passed. An authorized live endpoint and model have not been configured. The owner approved deferring optional live verification. |
| V020-03 Preview and execution | VERIFIED | Latest native app passed draft edit, playback, pause, resume, replay, scrubbing, conflict cancellation, confirmed apply, Undo and Redo. API readbacks verified saved state. The backend regression suite covered concurrent apply and atomic rollback. |
| V020-04 Full regression | VERIFIED | All 112 backend tests (no skips), four desktop contracts, production TypeScript/Vite, real Chromium editor and history workflow, and final native installed frame/layer edit, planner preview, confirmation, history and restart passed at verification head `edf9491`. Prior media and unchanged workflows retain their recorded evidence. |
| V020-05 Windows release | VERIFIED | Current x64 NSIS candidate at `edf9491` installed cleanly and replaced pinned v0.19 on hosted Windows. All 18 API readbacks, 16 tables and three media files preserved; actual installed app launched, edited, restarted and resized from 1044×788 to 918×682. The backend starts separately. |
| V020-06 Completion | MERGED | Final PR head `3fdc5a3` passed all five CI jobs. The owner approved merging and deferring optional live verification. |

### December 22 — Legacy frame editor regression follow-up

The isolated Linux checkout reproduced a legacy frame keyframe edit contract bug (QA-04): the UI sent response-only metadata in PATCH requests. The desktop client now projects editable fields only. The new two-test desktop contract suite passes and is wired into CI. A live FastAPI test against a clean, disposable database confirmed the original PATCH returned 422, the corrected full and partial updates succeeded, the original ID and creation timestamp remained intact, and the unrelated keyframe was unchanged. All 112 backend tests and the TypeScript/Vite production build passed.

This source fix requires a new Windows release candidate. The tested previous installer remains recorded above; it does not verify the changed source. Linux Chromium UI smoke was attempted but the browser executable was unavailable. Final native legacy frame edit, planner apply/history, clean-install verification, live-provider decision, final CI and explicit merge approval remain required.

### December 22 — Wider regression and Windows CI

The previous source fix `fa7b466` passed regular CI. The isolated Windows CI workflow on `4d494318` built the x64 NSIS installer, performed a silent clean installation in a fresh runner target, and validated the installed executable ([run 51096876150](https://github.com/ayushman774/vantora-studio/actions/runs/51096876150)). No installer was distributed. This is packaging evidence, not interactive native UI proof.

The wider edit-contract audit also reproduced the analogous layer inspector defect. The client now excludes read-only ownership and timestamps from layer PATCH requests. Four desktop unit contract tests passed, as did the full TypeScript/Vite build and real FastAPI layer edit plus atomic apply/conflict/undo/redo checks. The live test used disposable data, migrated all 17 revisions, and passed SQLite integrity and foreign-key checks. A fresh generated OpenAPI comparison matched all 33 legacy paths and 38 schemas, with exactly two new paths and six new schemas. The changed source requires the new CI installer run and installed native smoke before merge.

### December 22 — Exact candidate packaging, browser interaction and stronger CI

The `41b72fe` candidate passed [regular CI](https://github.com/ayushman774/vantora-studio/actions/runs/51098379272) (109 backend passes, three FFmpeg-dependent skips, four desktop contract tests, production build) and the [Windows x64 installer run](https://github.com/ayushman774/vantora-studio/actions/runs/51098379425) (successful clean install). The independent complete backend suite passed all 112 tests with FFmpeg present. CI now explicitly installs FFmpeg and FFprobe to prevent the render regressions being skipped when those binaries are absent.

The exact production Vite bundle was exercised in Chromium with the real candidate FastAPI backend and a migrated v0.19 disposable project. Saved frame and layer edits, zero/opacity values, original IDs and creation times, unrelated frame 47, read-only draft preview and approval, playback/pause/scrub, replaced-range confirmation/cancellation, atomic apply, Undo/Redo and reload persistence passed. Screenshots were reviewed at 1320×820 and 918×682; no uncaught JavaScript errors. A reusable browser smoke is now in CI. This is actual rendered browser interaction, **not** Windows Tauri/WebView2 acceptance.

A separate Windows runner upgrade workflow will install the pinned v0.19 setup then the candidate setup, verify replacement of the installed executable and validate a real disposable project. The fixture was tested locally: 18 legacy API responses and rows in all 16 SQLite tables were identical, SHA-256 of artwork/reference/audio unchanged, and integrity and foreign-key checks passed. A deliberately modified artwork was rejected. Windows upgrade CI is pending until the workflow runs; launch and interaction on installed Windows remain separate.

### December 22 — Hosted upgrade and full media CI verified

Verification-only head `4e87d2a` passed [regular CI](https://github.com/ayushman774/vantora-studio/actions/runs/51111465868): 112 backend tests, zero skips, two known warnings; four desktop API contracts; production browser editor and history smoke. [Windows CI](https://github.com/ayushman774/vantora-studio/actions/runs/51111465846) passed both fresh install and v0.19 baseline-to-candidate installer replacement. The real migrated fixture retained 18 API reads, all 16 SQLite table digests and all three media files; integrity and foreign keys remained valid. The installed candidate executable SHA-256 on the upgrade runner was `5724EB8A5D11C6F12F37922AAF1DC4A9D9C44E2B08A4E3697777F9707814865C`.

A test-only installed WebView2 workflow is added to the same disposable upgrade runner after compatibility checks, with an isolated copy of the fixture and fresh WebView2 data folder. Official Playwright CDP support permits exercising the **unmodified installed executable** using a process-only loopback testing port. The workflow asserts the bundled Tauri origin, a visible window owned by the launched process, actual edits and history, saved API data, native window resizing, and captures rendered evidence. It does not modify application source, distribute an installer, or expose an existing user's data. Windows native results remain pending until the workflow is observed and its screenshots checked.

### December 22 — Native QA harness limitation and supported Windows UI Automation

Head `651636b` passed [regular CI](https://github.com/ayushman774/vantora-studio/actions/runs/51115498996), clean Windows installer and every upgrade/fixture-validation step of [Windows run](https://github.com/ayushman774/vantora-studio/actions/runs/51115499114). The new installed-WebView2 test stopped before interacting with the UI because its process-only CDP endpoint did not become available. The application process had not exited, but that does not establish a rendered, interactive window. No application defect is established. Microsoft/WebView2 documents native UI Automation as an alternative; recent runtime hardening restricts CDP options in elevated hosts (see [Microsoft issue](https://github.com/MicrosoftEdge/WebView2Feedback/issues/5645)). The verification harness now uses ordinary Windows UI Automation rather than debug flags, without modifying the shipped application or relaxing data/readback assertions. It fails explicitly when a visible native window, controls or rendered evidence cannot be obtained. Native acceptance remains pending.

### December 22 — Installed Windows window and legacy keyframe edit verified

Verification-only head `cc7c72b` passed [regular CI](https://github.com/ayushman774/vantora-studio/actions/runs/51122341037) and the clean install, replacement and original fixture validation steps of [Windows CI](https://github.com/ayushman774/vantora-studio/actions/runs/51122340988). Native UI Automation launched the installed executable, reached the storyboard, edited and saved the legacy frame at X=0, Y=75 and opacity=0, and cancelled a subsequent draft. API readbacks retained the original keyframe ID, its creation time and unrelated frame. The [native artifact](https://github.com/ayushman774/vantora-studio/actions/runs/51122340988/artifacts/17572914868) includes rendered launch, edit and layer-inspector screenshots, visually reviewed, plus the failure control tree. The layer timeline marker was outside the window bounds on the hosted runner; the screenshot shows two visible layer keyframe Edit buttons and the control tree identifies them under Layer inspector. The harness now invokes the explicit, visible list Edit action scoped to that inspector and asserts frame 0 before editing. No application source changed, and the saved-state, preview, conflict, history, restart and resize assertions remain. Layer edit and later native steps remain unverified on this candidate until the new run finishes.

### December 22 — Native layer edits and proposal editing verified

`a184d94` passed [regular CI](https://github.com/ayushman774/vantora-studio/actions/runs/51128692305), the fresh installation and the prior-data preservation steps of [Windows CI](https://github.com/ayushman774/vantora-studio/actions/runs/51128692706). The installed editor now passed both original frame and independent layer editing, including identity, zero/opacity values and unrelated frame preservation. [Actual Windows screenshots and UIA tree](https://github.com/ayushman774/vantora-studio/actions/runs/51128692706/artifacts/17577437291) also show the generated three-point proposal, edited X=175 at frame 12, and paused preview. The scripted repeated RIGHT keystrokes did not advance the slider after Home (actual UI displayed 0/42). The next verification-only run uses the documented range control's standard UI Automation action with both exact numeric and rendered frame-label assertions. Native mouse/keyboard scrubbing remains separately unverified; the browser workflow passed actual scrub/preview and all apply/history operations. Native confirmed apply/history and restart/resize are still pending. No product files changed.

### December 22 — Full installed Windows and regression acceptance passed

Verification head `edf94915ba453ae399f7b747cf172d917ab0a5c9` (unchanged product source `41b72fe`) passed all three [regular CI jobs](https://github.com/ayushman774/vantora-studio/actions/runs/51131132093) and both [Windows jobs](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897). The latter installed an exact fresh x64 package, replaced the v0.19 installation and confirmed all 18 legacy reads, 16 SQLite tables and three media hashes unchanged with valid integrity and foreign keys. Native UI Automation used the unmodified installed executable against a separate disposable copy and the real backend. It passed startup, legacy frame edit/cancel, layer keyframe edit (including original identity, unrelated frame and zero/opacity values), plan generation, draft X=175 at frame 12, preview play/pause and exact frame 10/42 scrub, read-only approval, conflict cancel/replace, apply, Undo and Redo. Restart readbacks retained frames 0, 12, 42 and 47; the original frame 47 values were unchanged. Actual window bounds shrank from 1044×788 to 918×682. All eight [native screenshots](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897/artifacts/17578247065) were reviewed, including visible frame/layer values, the preview focus ring and frame counter, and the saved list after restart at the smaller size. Backend started normally; readbacks and expected writes succeeded. No actual user files or project data were touched.

The native preview scrub used Microsoft's supported UIA RangeValue action and verified the rendered label, not a direct database or DOM write. Physical mouse/arrow-key scrub was not independently verified for this exact installed build (earlier synthetic repeat stalled; browser interaction and earlier legacy native timeline checks passed). Conflict buttons and the preview artwork were below/above the viewport in some captured screenshots, but the native controls drove the confirmed API/readback behavior; browser visual coverage and earlier native media playback remain recorded separately. No live model was invoked.

The proposal generator is read-only. Apply and history use scoped, atomic range writes. The offline planner is the default; the optional provider remains backend-configured. There is no planner database migration.

## v0.20 follow-up

- Optional live-provider verification remains deferred. Configuration is documented in [AI provider architecture](AI_PROVIDER_ARCHITECTURE.md).
- Physical mouse and arrow-key scrubbing was unverified on the exact installed build. Native accessibility scrubbing and browser interaction passed.

See the [QA matrix](qa/TEST_MATRIX.md), [test results](qa/TEST_RESULTS.md), and [release checklist](RELEASE_CHECKLIST.md).
