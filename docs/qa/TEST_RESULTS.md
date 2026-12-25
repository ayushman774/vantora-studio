# Test results

Hosted CI run 51736857393 passed backend and desktop jobs. The expanded browser job passed the legacy workflows and Director append, cancellation and storyboard path before timing out on the new-scene title locator. Added explicit accessible labels for scene review fields and updated the locator. Final hosted rerun remains required.

### 2026-12-25 - v0.21 release candidate verification

Final local Windows backend regression passed 179 tests in 74.68 seconds with one existing SQLAlchemy rollback-test warning. New coverage proved simultaneous identical approval requests return a single committed result and that reusing a receipt with altered content conflicts. Compared OpenAPI against merged v0.20: all 35 prior paths and 44 schemas identical; two paths and ten schemas additive. Seeded actual v0.20 source with three media files and 18 legacy API reads, then migrated the disposable fixture to 0018: all 15 legacy data tables, API payloads, and media hashes unchanged; the new receipt table empty; integrity and foreign keys passed. Expanded CI browser and native harnesses exercise Director approval and storyboard direction, and installer workflow now upgrades from merged v0.20. Host Python lacks Playwright, so the expanded browser harness awaits hosted CI. Prior source commit ab4e4d1 CI passed run 51736335633; its Windows run 51736335631 was still in progress when checked.

### 2026-12-25 - Director production integration (V021-10)

Focused Windows integration test passed against a file-backed SQLite database through app restart (one test, 4.87 seconds). Approved a new scene and shot, edited the shot through existing CRUD, created and edited a storyboard frame, added a frame keyframe, uploaded and read back a generated PNG, created a visual layer and layer keyframe, generated an animation proposal, and reopened the application. Original scene, shot and frame records were preserved; retry returned the original approval IDs. Desktop production build and four unit contracts passed. Native Windows development app was reopened and displayed the previously approved 48-frame shot with camera and dialogue. The window was minimized and user input interrupted automation before the new storyboard direction panel could be inspected. Native panel verification and complete final regression are tracked in V021-11.

### 2026-12-25 - Director approval (V021-09)

Windows backend suite 177 passed with one existing SQLAlchemy rollback-test warning. TypeScript and Vite production build passed. New API tests verify explicit approval, atomic rollback, stale revision conflict, duplicate retry response, ordered append, and preservation. Migrated a copy of the native QA database from 0017 to 0018 successfully. Native Tauri development app generated append draft, showed Apply disabled, edited title, selected approval checkbox and applied. Scenes & Shots showed the original 72-frame and edited 48-frame shots. SQLite confirmed the original scene and shot rows were identical, the new shot preserved camera and dialogue, one receipt existed, integrity and foreign-key checks passed. Simultaneous requests, native new-scene apply, interruption and packaged build remain release verification items.

### Director workspace (V021-08)

Windows backend: 175 tests passed with one existing rollback-test warning. TypeScript and Vite production build passed. Native Windows Tauri development shell serving current Vite source and real FastAPI with a migrated disposable SQLite database: opened an existing project, season and episode, opened Director, observed blank-brief validation, generated an append proposal with 36 frames, camera, dialogue and emotion, discarded it, selected new-scene destination using keyboard and generated a new-scene preview. Reviewed rendered screenshot at default native size. SQLite scene and shot IDs and all non-timestamp fields matched the original fixture, integrity and foreign-key checks passed. Native cancellation during an in-flight request, minimum window size, backend interruption recovery and packaged build still await release verification. Live model remains deferred.

### 2026-12-24 - Director dialogue and emotional direction (V021-07)

The full Windows backend suite passed 171 tests in 62.12 seconds with one existing SQLAlchemy rollback-test warning. Three new cases cover ordered performance notes, silent shots, and emotion field bounds. The local HTTP fixture confirms editable dialogue and emotion survive model response validation and silent fields stay empty. Live-model verification remains deferred. Native verification awaits the Director workspace.

### 2026-12-24 - Director character placement and action (V021-06)

The full Windows backend regression passed 168 tests in 66.14 seconds with one existing SQLAlchemy rollback-test warning. Five new cases cover labeled local staging and action, note order, placement bounds, and rejection or fallback when model action is blank. The local HTTP fixture verifies both staged character action and a static, character-free shot. Live-model verification remains deferred. Native verification awaits the Director workspace.

### 2026-12-24 - Director shot duration and pacing (V021-05)

The Windows backend regression passed 163 tests in 69.75 seconds with one existing SQLAlchemy rollback-test warning. The final provider module passed all 31 tests, including 11 new timing cases. Coverage includes explicit frames and seconds, rounding, minimum and maximum bounds, timing precedence, quick and lingering cues, and ordered model durations via the local HTTP fixture. Live-model verification remains deferred, and native UI verification awaits the Director workspace.

### 2026-12-24 - Director camera recommendations (V021-04)

Windows backend regression passed 152 tests in 64.93 seconds with one existing SQLAlchemy rollback-test warning. The final provider test module passed all 20 cases, including six new cases for phrase handling and incomplete model directions. The local HTTP fixture confirmed model directions survive validation and that incomplete output uses deterministic directions only when fallback is enabled. Live-model and native UI verification remain pending.

### 2026-12-24 - Director provider integration (V021-03)

Full Windows backend regression passed 146 tests in 60.53 seconds with one warning from the existing SQLite rollback regression. The 14 new cases cover deterministic generation, a real local HTTP exchange with synthetic output, scope and revision privacy, strict output validation, response bounds, redirect rejection, endpoint configuration, and opt-in fallback. Live-model verification remains deferred. The adapter is a backend service for the upcoming Director workflow.

### 2026-12-24 - Director planning contracts (V021-02)

Full backend suite on Windows with Python 3.13 passed 132 tests, including 20 new contract cases, with one SQLAlchemy warning from the existing rollback test. Contract coverage verifies destination and draft matching, ordered shot content, validation bounds, provider-field restrictions, and approved-apply payload validation. Runtime provider calls, destination revision enforcement, retry behavior, and native UI verification belong to later tasks.

### 2026-12-22 — Native runner investigation

On verification-only head `651636b`, [CI](https://github.com/ayushman774/vantora-studio/actions/runs/51115498996) passed; [Windows run](https://github.com/ayushman774/vantora-studio/actions/runs/51115499114) again passed clean install, upgrade, the 18 legacy API readbacks, 16 database tables, three media hashes, integrity and foreign keys. The native UI test failed prior to UI interaction at `Installed WebView2 did not expose its isolated test CDP endpoint` (45-second deadline; process did not exit). The test did not establish a product bug or a native UI pass. The subsequent harness uses supported Windows UI Automation and real application controls on an isolated runner, with identical readback checks and no remote debugging or policy changes. Result pending.

### 2026-12-22 — Full hosted CI and Windows upgrade

Verification-only revision `4e87d2a`: [CI run 51111465868](https://github.com/ayushman774/vantora-studio/actions/runs/51111465868) passed all 112 backend tests without skips (two known warnings), four desktop contracts, Vite production build and the actual browser workflow. The browser logs confirm legacy frame and saved layer edits, read-only planning and conflict cancellation, atomic apply/undo/redo, reload, two viewport screenshots and no uncaught JS errors. [Windows run 51111465846](https://github.com/ayushman774/vantora-studio/actions/runs/51111465846) passed clean installation and upgrade from the v0.19 baseline. The installed executable changed SHA-256 to `5724EB8A5D11C6F12F37922AAF1DC4A9D9C44E2B08A4E3697777F9707814865C`; 18 API reads, 16 table digests and three real media files were unchanged; SQLite integrity and foreign keys passed. No user installation or data was used. Installed native WebView2 interaction is pending.

### 2026-12-22 — Exact candidate CI and browser workflow

Product source `41b72fe`: [regular CI 51098379272](https://github.com/ayushman774/vantora-studio/actions/runs/51098379272) passed (109 backend tests, 3 FFmpeg-dependent skips, 4 desktop API contract tests, production Vite build). [Windows installer smoke 51098379425](https://github.com/ayushman774/vantora-studio/actions/runs/51098379425) passed on a clean hosted Windows runner. Setup SHA-256 `0FF43EE88217961F9425192C1C8360E3D63A1909100CBDC9F4AD998718DCDAE2`; installed executable `E3513EA26C44318785F045FF57565280C09CC4763417D28055F215183E9450D2`.

A subsequent Linux Chromium run rendered the built UI at 1320×820 and 918×682 with a real FastAPI backend and synthetic migrated v0.19 project. Verified legacy Animate PATCH 200 preserving the saved ID, creation timestamp and unrelated frame 47, explicit zeros, cancelled edit, layer PATCH 200 with same preservation, built-in proposal with edited frame 12, playback/pause/scrub, approval without writes, cancel replacement, confirm replacement, atomic range Apply/Undo/Redo, reopened persistence and zero uncaught JavaScript errors. Reviewed rendered screenshots; controls were legible and usable. This does not constitute native Windows interaction.

The upgrade fixture creates a project hierarchy, character/reference, PNG asset, WAV audio/clip, layer and frame keyframes through the actual v0.19 API. Candidate startup, repeat migration, 18 reads, 16 table digests and three media digests matched; SQLite integrity and foreign-key checks passed. Deliberate modification of one disposable artwork caused the verification to fail as intended. The new Windows upgrade workflow builds the pinned baseline and candidate, installs both in an isolated target and requires the installed exe to change. Final CI pending; no user project data or production installer was modified or distributed.

### 2026-12-22 — Expanded regression and isolated Windows clean installation

Commit `4d494318`: [Windows installer smoke 51096876150](https://github.com/ayushman774/vantora-studio/actions/runs/51096876150) passed toolchain, locked dependencies, unit checks, x64 NSIS build, and silent clean install. Installer SHA-256: `75C245F7836F8FEDF68D1EA77D8F882ADF22DB19FD632C7A475D0D5BE3CD6467`; installed desktop binary SHA-256: `D3CBB9E80F2B6FAC6DF2FFDDBACBC0B6FE86C4409F86DC03CAEEA44D5C85CD7A`. No user-machine files or app data used, no package uploaded/distributed; interactive editor and upgrade still separate.

Wider isolated Linux source verification found the visual-layer saved edit was leaking response metadata; the new test reproduced it and all four desktop contract tests passed after fixing only the client request. TypeScript/Vite build passed. Real FastAPI layer test: old payload 422, corrected full/partial edits persisted and preserved the original ID, creation timestamp and unrelated outside frame; deterministic plan read-only, no-consent and stale 409, atomic apply/undo/redo state verified. A fresh migrated disposable SQLite DB passed integrity and foreign-key checks. OpenAPI comparison against v0.19 `d90a3ed`: 33 legacy paths and 38 legacy schemas identical; two additive paths and six schemas, zero missing or modified. Full backend regression re-executed: 112 passed, zero failures or skips, two known warnings in 36.05 seconds. The 18 test modules cover project hierarchy, character and asset libraries, audio, timeline, keyframes, motion and render, provider protocol, migrations, health, and export. Native Windows interaction and repeat installer build for this changed source remain unverified.

### 2026-12-22 — Legacy frame keyframe edit contract regression

Isolated Linux checkout, branch base `4cd8ef7`. The contract test failed before the client change because the PATCH body included the server-owned storyboard frame ID and timestamps. Both desktop contract tests passed after the change. A real FastAPI instance on a freshly migrated disposable SQLite database returned 422 for the previous body; corrected requests successfully persisted a full edit and a partial edit including zero values. The original keyframe identity and creation time were preserved, and an unrelated keyframe at frame 47 was byte-for-byte equal as returned by the API. Full backend suite: 112 passed, two known warnings; TypeScript/Vite build passed. Chromium UI smoke could not launch because the browser executable was absent. Native Windows and installer verification remain open for the changed source. No user database or project assets were used.

### 2026-12-18 — Preserve and Update retest on the atomic endpoint

QA-07 PASS on Windows product revision `7f9e2c5`. In the native editor, Preserve created endpoints at frames 1 and 8 around occupied interior frames 5, 6, and 7. All four original rows, including IDs, transforms and timestamps, matched the before snapshot. Repeating Preserve rejected the occupied endpoints. Switching to Update changed only both endpoint positions, from −1948 and −1448 to −2448 and −1948. The endpoint IDs and every original row remained identical. The prior confirmed replacement and Undo/Redo run covers the remaining preset policy.

The final OpenAPI comparison against v0.19 found all 33 legacy paths and 38 legacy schemas identical (two additive paths and six additive schemas).

### 2026-12-18 — Release candidate package, upgrade and compatibility

Built the exact x64 NSIS package from product revision `7f9e2c5`. The installer SHA-256 is `3AF23FBEF211C9589B0274CF3610466BB7CB672A0120BADAB0F6A7E347D9AA24`. Installed the previous `808a412` package and opened its Projects page. Upgraded to the candidate using its actual installer. Both installers exited 0. The installed binary SHA-256 was `F217E60BCB4C311B5304BE40133029E412BE6B47E340396EC03650DB43016132` and only three bytes differed from the loose build, the NSIS bundle marker inserted during packaging. The disposable SQLite logical digest and hashes for five files in the checked media folders were identical before and after the upgrade. SQLite integrity and foreign-key checks passed.

Opened the installed candidate, verified the existing project, resized the native window to 918×682, observed the responsive Overview and Projects layouts, and activated Open projects with Tab and Enter while a visible focus ring was present. Maximized the window and opened the saved season, episode, scene and shot workspace. Upgrade, startup, navigation, keyboard focus and sizing passed. Clean installation on an isolated Windows profile and the final installed legacy/editor smoke remain open.

Re-executed the compatibility fixture and compared 13 legacy API reads under v0.19, v0.20 after migration, and a fresh v0.20 startup. All reads, logical contents across 16 SQLite tables and the two original artwork hashes matched. CI run 50261197662 passed both Backend tests and Desktop TypeScript and Vite build for `7f9e2c5`.

On December 22 the complete candidate backend suite passed again, 112 tests in 63.99 seconds with the expected duplicate-identity warning from the deliberate atomic-rollback test. The final installed-editor smoke could not resume because automatic approval review reached its usage limit when reopening the app and QA backend.

### 2026-12-17/18 — Confirmed preset replacement and scoped history

The native Replace confirmation was exercised on the disposable Hero layer for frames 0–5. The original build saved two generated endpoints, and a subsequent restart retained offsets 0, 5, 6, and 7. Both outside keyframe IDs survived. Reviewing the preset history implementation showed that Undo and Redo wrote every keyframe on the layer and used multiple independent requests. Preset apply and history now share the existing atomic range endpoint, retaining occupied endpoint IDs, preserving interior keyframes under Preserve and Update, and restricting replacement and history to the reviewed range. The complete backend suite passed (112 tests) and TypeScript, Vite, and native release builds passed.

In the rebuilt Windows app, replaced the endpoints at frames 0 and 5. Saved X values changed from −1500 and −1000 to −2000 and −1500. Undo restored the original values and Redo restored the new values. All four keyframe IDs remained identical, and every persisted field, including update timestamps, matched for the outside frames 6 and 7 through Apply, Undo, and Redo. The test concluded by undoing the edit again. Native Preserve and Update were verified on the earlier implementation and await retest against this shared endpoint.

### 2026-12-17 — Native recovery from a stalled health response

QA-01 passed for a stalled response in Windows build `7bed4a2`. A loopback test server accepted each health request and withheld the response for 25 seconds. The sidebar and Overview displayed Backend health check timed out, and the header showed offline. The fixture recorded five consecutive attempts about five seconds apart, confirming a stalled request did not prevent later attempts. After restoring the disposable FastAPI service, the same Windows window returned to ready automatically. CI passed for the tested build.

### 2026-12-17 — Automatic backend connection indicator recovery

QA-01 passed for automatic status updates in the rebuilt Windows app. Opened Overview with the disposable FastAPI process stopped and observed the offline state. Starting FastAPI turned the sidebar, header, and overview status online without pressing Check connection or changing pages. Stopping FastAPI returned all three indicators to offline. The app polls the existing health endpoint every five seconds, times out stalled requests after three seconds, and shares an in-flight request with manual recheck. The measured native run exercised startup and disconnect. The stalled-response branch was outside this run. TypeScript, Vite, the native release build, and all three backend health and project tests passed.

### 2026-12-17 — Character profile and reference restart persistence

QA-02 passed for restart persistence. Restarted the scratch Windows app and disposable FastAPI process, reopened Test and Mira QA, and verified the Cartographer role, saved biography, and brass-compass continuity note. The character card and profile showed the saved reference. References listed one image, and the full-size preview rendered it. CI passed for `4e8be53`.

QA-01 follow-up remains open for the connection indicator. The app started before FastAPI was ready and showed Backend not running. Once the project loaded successfully, the indicator still displayed the earlier status.

### 2026-12-17 — Native character profile and image reference

QA-02 passed for creating and reopening a character profile, editing continuity notes, and importing a reference. In the Windows app, created Mira QA as a cartographer, saved a biography, and reopened the profile. Edited and saved a continuity note, then verified it under Continuity. Imported the disposable Hero PNG through the native picker on the References tab. The reference appeared in the tab and as the thumbnail when returning to the character list. The scoped API returned the saved profile fields and a reference image with the same SHA-256 as the source. Both character and reference backend regression tests passed. Character deletion, other profile fields, and restart persistence were outside this run.

### 2026-12-17 — Native image picker cancellation and upload recovery

QA-03 passed for cancellation, malformed input, and recovery in the native Windows Asset Library. Opening the picker and pressing Escape returned to the same four saved assets. Reopening it and choosing synthetic text with a PNG extension returned HTTP 422 and displayed the file-content error without adding an asset. Selecting the valid sky PNG next returned HTTP 201, cleared the error, and displayed the new thumbnail as the fifth asset. The scoped API showed no malformed entry and returned the original SHA-256 for the valid PNG. All three asset and audio library regression tests passed.

### 2026-12-17 — Export stacking where layers overlap

QA-05 and QA-10 passed for decoded overlap in the disposable Windows fixture. Temporarily used the imported opaque blue artwork as the overlay at stack order 1, below the Hero layer, and exported through the real FastAPI endpoint. At the first-frame intersection, the decoded pixel showed Hero RGB (245, 198, 164), while an uncovered pixel showed blue RGB (0, 0, 254). Exporting with the same overlay at order 3 put blue at both pixels. The original artwork, transform, visibility, and order were restored and checked by API readback. This run used the API and FFmpeg for the pixel comparison. The prior native run covered the desktop export control. CI passed for `9e9efe7`.

### 2026-12-17 — Native MP4 export with two composited layers

QA-10 passed for the two-layer fixture. From the Windows app built at `1ef0493`, used Export Cinematic MP4 on the Test storyboard. FastAPI returned HTTP 200 and the app downloaded a 61,724-byte file. FFprobe reported 24 H.264 frames at 1920×1080 and 24 fps plus 0.75 seconds of AAC. FFmpeg decoded both streams without errors. First-frame samples at the opaque Hero and translucent overlay locations were (245, 198, 164) and (249, 108, 90), while both locations were red in the earlier render of the same shot. The final frame sampled blue. Decoded audio matched the prior export sample for sample. This run checked decoded output and the editor's rendered composition. Pixel-level occlusion between intersecting layers remains open. All 38 focused animation-render and visual-layer backend tests passed, with the expected warning from the rollback test.

### 2026-12-17 — Native visual layer transforms and stack order

QA-05 passed for layer creation, transform editing, ordering, and storyboard compositing in Windows build `1ef0493` with the disposable FastAPI project. Created QA Overlay from the previously imported PNG with X 240, Y −120, scale 0.75, rotation 30°, and opacity 0.55. The inspector showed the transformed artwork before saving. Moved Hero from stack order 0 to 2 and observed it move above QA Overlay (order 1) in the stack and timeline. The API returned the saved transforms and visibility and confirmed Hero still had offsets 0, 6, and 7. Reopening the storyboard showed both characters over the base image, including the smaller, rotated, translucent overlay. Layer deletion and pixel-level occlusion between these two layers were outside this run.

### 2026-12-16 — Native timeline and character positioning

QA-06 passed for the exercised Windows x64 timeline controls with FastAPI and the disposable Test project. Changed the Hero layer to the imported PNG and saved it as visible. The character rendered at different horizontal positions at the first, intermediate, and last frames. Non-looping playback stopped at frame 11 and looped playback continued until paused. Dragging the last keyframe from frame 11 to 7 preserved its ID and easing. Dropping it onto occupied frame 0 preserved both saved offsets. Dragging the rendered character at paused frame 6 created a linear keyframe at X −156 and Y −237. A scoped API readback confirmed the visible asset and offsets 0, 6, and 7.

The caption exposed full floating-point interpolation values. The display fix limits coordinates to two decimal places while preserving the underlying transforms. On December 17, the rebuilt Windows app reopened the saved layer and all three offsets after both processes restarted. Scrubbing to frame 4 reported X −374.81 and Y −175.56 while the character rendered at the interpolated position. TypeScript, Vite, the native release build, and all 11 backend animation-render tests passed.

### 2026-12-16 — Native motion preset policies and history

With the Windows app from `cd7cd63` and the disposable FastAPI project, applied Slide in to the Hero layer over frames 0–11. Preserve created endpoints at X −500 and 0 with ease-in-out, then rejected a second apply at the occupied frames. Update changed X to −1000 and −500 and kept both keyframe IDs. Undo restored the first positions, and Redo restored the update. Replace listed the two affected keyframes and the correct range. Cancelling left both updated positions saved. These checks used a hidden fixture layer and verified saved data and timeline values. Confirmed replacement and visual playback of the layer remain open.

The conflict and success messages appeared above the timeline, outside the visible area near Apply. The desktop change places preset feedback beside Apply. In the rebuilt Windows app, the Preserve conflict was visible directly above Apply without scrolling. TypeScript, Vite, and the native release build passed, as did 11 backend animation render tests. CI passed for `cd7cd63`.

### 2026-12-16 — Projects recovery and image restart follow-up

- QA-01 PASS for in-place project recovery on the rebuilt Windows x64 app with the disposable FastAPI fixture. With the backend stopped, Projects showed the connection error and Retry loading projects. Retrying while offline returned the same action. After starting FastAPI and rechecking its sidebar status, retry cleared the error and loaded the original project without navigation. Open project took the tester into the saved workspace. The TypeScript, Vite, and native release builds passed.
- QA-03 PASS for image restart persistence. After restarting both processes, the imported Concept PNG remained in the Test project and rendered in the Asset Library preview.

### 2026-12-16 — Native image import and Windows MP4 path verification

- QA-03 PASS for native PNG import and reopen. In the Windows x64 Tauri build from `808a412`, imported the disposable `hero.png` using the Windows picker. The Concept asset appeared in the Test project, its transparent illustration rendered in the preview, and it reappeared after leaving and reopening Assets. The scoped API returned the 3,749-byte PNG with the same SHA-256 as the original. Full app restart and picker cancellation were outside this run.
- QA-10 PASS for the Windows temporary-path fix. Ran FastAPI from `0ec6b2f` with TEMP and TMP pointing at `render # native`. Export Cinematic MP4 returned HTTP 200 and produced a new 38,228-byte download. FFprobe measured 24 H.264 frames at 1920×1080 and 24 fps with a 0.75-second AAC track. FFmpeg decoded both streams without errors. The file matched the previously verified soundtrack export byte for byte.
- QA-01 FAIL for project list recovery. Opened Projects while the backend was unavailable. After FastAPI started, the sidebar recheck reported Ready, while Projects continued to display the connection error and empty state. Navigating away and returning loaded the Test project. Track in the remaining native regression work.

### 2026-12-16 — QA-10 export from Windows temporary paths

Three real MP4 regressions initially returned HTTP 500 on Windows x64. FFmpeg resolved relative segments against the wrong parent when the absolute concat manifest path contained `#`. Running concat from the render workspace with a relative manifest fixed all three exports. The complete backend suite passed (112 tests), and the animated MP4 round trip passed separately with an explicit `render # segments` temporary parent. These checks used real FFmpeg and FFprobe. Native image import and native verification of this export fix remain pending.

## 2026-12-15 — QA-03 and QA-10 native audio import and export

Windows x64, native desktop `808a412`, corrected backend `94ea4ae`, and the disposable transition fixture. Imported the generated WAV through the Windows file picker, selected it in the storyboard soundtrack menu by keyboard, and saved a start of frame 6 and length of 12. API readback confirmed the clip settings and matched the source WAV SHA-256. After restarting the desktop and backend, the storyboard still displayed the soundtrack. Export Cinematic MP4 created a Downloads file whose SHA-256 matched the backend render. Decoding confirmed 24 video frames, the four cross-dissolve frames, AAC onset at 0.2501 seconds, and audio-track duration of 0.750 seconds. Result is PASS for native WAV import, saved placement, restart persistence, and synchronized export. Subjective audio quality and other import workflows remain separate.

## 2026-12-10 — QA-10 camera and dissolve regression

On Windows x64, exported two 12-frame storyboard images through the real API. The test initially reproduced a one-frame mismatch between export and desktop cross-dissolve timing. After the fix, all 24 frames decoded, the zoom displaced the outgoing marker, four progressively blended frames preceded the clean incoming image, and FFprobe reported 1080p H.264 at 24 fps for one second. Representative frames were visually inspected. Result is PASS for camera motion and cross-dissolve export. This backend fix was tested through the API and FFmpeg; the native export button was not exercised in this run.

### QA-10 native Export follow-up

Windows x64, native desktop `808a412`, corrected backend `94ea4ae`, and a separate copy of the two-frame transition fixture. Opened the storyboard and clicked Export Cinematic MP4. The control showed Rendering MP4 during the request and re-enabled when it completed. The native download appeared in Downloads and had the same SHA-256 as the backend export. The downloaded MP4 decoded all 24 frames at 1080p/24 fps. Frames 12–15 showed the four expected blends and frame 16 showed the clean incoming image. Result is PASS for the native export action and downloaded file.

## 2026-12-07 — v0.20 audit and baseline

Product revision `808a412`, Windows x64. [GitHub CI](https://github.com/ayushman774/vantora-studio/pull/21/checks) and local commands are the evidence sources. The release verification uses a disposable SQLite project and local artwork.

| ID | Steps and expected result | Observation | Result |
| --- | --- | --- | --- |
| QA-08 | Run the full backend suite and send a mixed-unit movement request to the real scoped planner. Expect 110 passing tests and frames 0, 12, 16. | 110 passed. A 120 px move advanced from −500 to −380, then held. | PASS |
| QA-09 | Open the packaged release, connect to the disposable backend, and generate a 600 px move over 1 second followed by a 0.5-second hold. Play, scrub, approve, and cancel replacement. | Native UI rendered the artwork, reached frame 36, then showed intermediate frame 13. Approval exposed Apply, overlap exposed both choices, and Keep saved keyframes left frames 0, 8, 47 intact. Relevant backend requests returned 200; cancellation issued no apply request. CI and earlier Chrome fixture checks passed. Native draft editing, pause/replay, and confirmed apply/history on this revision remain separate. | MANUAL_VERIFICATION_REQUIRED |
| QA-10 | Run the FFmpeg round-trip test. Expect 1080p H.264 at 24 fps and the expected fade/hold samples. | Real decode test passed within the backend suite. Native visual playback on this revision remains pending. | MANUAL_VERIFICATION_REQUIRED |
| QA-11 | Build the latest x64 installer and open its release executable. Expect a native window. | NSIS build completed and the release window opened. Install and upgrade of this exact package have separate acceptance checks. | MANUAL_VERIFICATION_REQUIRED |
| QA-08 live model | Run a configured, authorized model against disposable input and assess its output. | Protocol fixture passed. No authorized live model was used. | BLOCKED |

Startup, window size variations, all legacy module interactions, and measured performance remain separate matrix checks. The Windows suite took 49.99 seconds. Two diagnostic warnings were emitted by the test stack and deliberate rollback scenario.

### V020-03 native apply and history follow-up

On Windows x64, release `808a412` connected to the real FastAPI backend and the disposable QA project after reopening the app. In the layer planner, generated the built-in eight-frame fade, edited the end opacity to 0.5 via keyboard, approved, and confirmed the overlap. Readbacks of saved frame 8 showed 0.5 after Apply, 0 after Undo, and 0.5 after Redo. Frame offsets 0, 8, and 47 remained present, and the outside frame 47 stayed at opacity 1. Result is PASS for draft edit, confirmation, apply, and history under QA-09.

### 2026-12-08 — QA-10 edited shot playback

Exported the redone fixture through the real animatic export endpoint. FFprobe reported 1920×1080 H.264 at 24 fps, 48 frames, and a two-second duration. FFmpeg decoded the full clip without errors. Frames 0, 8, 24, and 47 showed the expected opacity and movement with a stationary background. The MP4 was also opened and visually inspected during playback in FFplay. Result is PASS for the single-shot video check. The fixture has no audio, so audio synchronization was outside this check.

### QA-09 native pause, resume, and replay follow-up

Windows x64, release `808a412`, real FastAPI and disposable SQLite project. Temporarily extended the storyboard hold and generated an 18-second horizontal move. The native preview paused at frame 102 of 432 and stayed there across repeated observations. Resume started at 102 and advanced to 432. Replay returned the preview to 0 and switched the control to Pause. Saved frames 0, 8, and 47 remained intact and the original 48-frame hold was restored. Result is PASS for the remaining V020-03 preview controls.

### QA-01, QA-02, QA-04, QA-05, QA-06 — existing data persistence

On Windows x64, created a SQLite backup of the populated disposable project and copied its two artwork files. Compared 13 scoped API reads under v0.19 `d90a3ed`, v0.20 `808a412` after `alembic upgrade head`, and a fresh v0.20 process. All reads matched, including frame 8 at 50% opacity. Logical SQLite contents across 16 tables and both artwork hashes matched the original scratch snapshot. SQLite integrity and foreign-key checks passed. Result is PASS for backend startup, persistence, and existing-data compatibility. This check used the existing migration head and API reads; it did not exercise native editing or an older pre-head schema.

### QA-10 — frame-aligned audio export

On Windows x64, the automated regression uploaded a generated 440 Hz WAV through the project audio API, placed it on a disposable 24-frame shot at frame 6 for 12 frames, and exported a real MP4. FFprobe reported 24 H.264 frames at 24 fps and a 48 kHz AAC track ending at 0.75 seconds. Decoded audio onset was within 30 ms of 0.25 seconds, and FFplay completed audio playback without errors. Result is PASS for the import, placement, and technical synchronization check. This used a test tone and the API, so native import controls and subjective audio quality were outside the check.

## 2026-12-22 — Hosted Windows UI Automation: partial native pass

`cc7c72b`: [Windows run](https://github.com/ayushman774/vantora-studio/actions/runs/51122340988) recreated the migrated fixture, validated unchanged 18 reads, 16 tables and three media files, launched the installed window and passed legacy frame edit/cancel (identity, zero values and unrelated frame preserved). The next physical marker click could not be performed because its center lay outside the window bounds. [Screenshots and UIA control tree](https://github.com/ayushman774/vantora-studio/actions/runs/51122340988/artifacts/17572914868) were inspected: the actual layer inspector offered two visible Edit buttons, so the verification-only harness switches to that user action and explicitly checks frame 0. Layer edit, planner preview/conflict/apply/history, restart and resize are still pending the new candidate test. The native launch and original frame edit are PASS; the full native acceptance gate is not yet PASS.

## 2026-12-22 — Full installed current candidate acceptance

On Windows hosted x64 and unmodified installed Tauri executable, verification head `edf9491`, all five [regular](https://github.com/ayushman774/vantora-studio/actions/runs/51131132093) and [Windows CI](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897) jobs passed. Fresh clean install and replacement from v0.19 retained 18 legacy readbacks, 16 SQLite tables, three stored media hashes and valid FK/integrity. On the copied fixture, legacy frame X=0/Y=75/opacity=0 and layer X=0/Y=35/opacity=.5 edits retained original IDs and timestamps; cancellation left saved data intact. Generated proposal at frames 0, 12 and 42, edited X=175 at 12, played/paused, scrubbed to 10/42 through native RangeValue UIA action and verified the visible counter. Approval remained read-only; cancelling conflict left original saved frames unchanged; replace/apply created frames 0, 12, 42, 47; Undo/Redo restored and reapplied the reviewed state with original outside frame 47 unchanged. Installed process closed/restarted and yielded persisted values; Win32 outer bounds 1044×788 → 918×682. All eight [rendered Windows screenshots](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897/artifacts/17578247065) inspected: visible focus, scrub counter, edited values and persisted list at smaller size. PASS for native tested workflow. Separate physical mouse/arrow-key scrub of the preview control on this current installed revision was not independently verified; browser scrub passed. Real live-provider verification remains BLOCKED pending authorization/configuration. No actual user data touched.
