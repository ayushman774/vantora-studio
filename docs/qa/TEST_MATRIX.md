# Regression test matrix

Use [Test results](TEST_RESULTS.md) for dated runs. Each run should record the ID, preconditions, steps, expectation, observation, result, environment, commit, evidence, and limitations. Results are PASS, FAIL, BLOCKED, NOT_TESTED, NOT_IMPLEMENTED, or MANUAL_VERIFICATION_REQUIRED.

| ID | Workflow coverage | Expected behavior |
| --- | --- | --- |
| QA-01 | Startup, shutdown, navigation, restart, backend recovery | The connection indicator follows backend availability automatically. Persisted projects reopen, and a failed project load can be retried in place. |
| QA-02 | Projects, seasons, episodes, characters, references | Scoped CRUD and consistent persisted data |
| QA-03 | Asset and audio libraries, native imports | Supported files import and reopen within their project. Cancelling import and rejecting malformed input preserve existing assets and allow retry. |
| QA-04 | Scenes, shots, storyboards, camera motion, transitions | Editing and timeline settings persist |
| QA-05 | Visual layer CRUD, ordering, visibility, position, scale, rotation, opacity | Composite and saved transforms match the editor |
| QA-06 | Keyframe CRUD, drag, easing, scrubbing, playback, loop, first and last frame | Saved and previewed timing agree, keyframes cannot be dragged onto occupied offsets, and preview coordinates stay readable |
| QA-07 | Presets, preserve/update/replace policies, undo and redo | Preset feedback appears by Apply, replacement requires confirmation, and history restores saved state |
| QA-08 | Planner syntax, provider response, timing, transforms, scope, fallback | Invalid input fails clearly and proposals identify their source |
| V021-02 | Director planning contracts | Provider content rejects persistence fields, shot bounds and destinations are validated, and apply requires approval, a destination revision, and a retry key. |
| V021-03 | Director provider integration | Default planning is local. Optional model transport sends only the brief and destination mode, validates replies, rejects redirects, and honors explicit fallback configuration. |
| V021-04 | Director camera recommendations | Local drafts follow recognized framing and movement phrases or use destination defaults. Model proposals include both camera fields for each shot, with configured failure or fallback for incomplete output. |
| V021-05 | Director shot timing | Explicit shot durations use 24 fps for seconds, take precedence over pacing cues, and stay within the shot frame bounds. Recognized quick and lingering cues change the default duration. |
| V021-06 | Director character placement and action | Local proposals separate labeled placement and action, preserve note order, and stay within field bounds. Model output requires action or a static beat on every shot and supports character-free shots. |
| V021-07 | Director dialogue and emotional direction | Local proposals retain labeled performance notes in order, preserve silent shots, and keep performance text separate from action, framing, and timing. Model drafts carry editable performance fields. |
| V021-08 | Director workspace | Scoped new-scene and append previews, validation, cancellation, source and direction review, and unchanged production records. |
| V021-09 | Director approved application | Edits require approval, stale revisions conflict, retries return the same IDs, additions are atomic, original records are intact. |
| V021-10 | Director-to-storyboard integration | Existing scene, shot, storyboard, frame animation, layer and asset APIs accept approved shots and preserve their records across restart. Shot direction is available in the storyboard. |
| V021-11 | Director release verification | Legacy API/data/media compatibility, concurrent approval, browser and installed-native review, minimum viewport, restart, clean install and v0.20 upgrade. |
| QA-09 | Draft editing, preview playback, approval, apply, cancel, conflicts, concurrency, history | Draft preview leaves saved data intact and confirmed apply is atomic |
| QA-10 | MP4 render, export, playback, transitions, audio synchronization | Output decodes and matches expected timing and layers, including when the render workspace path contains # |
| QA-11 | Installation, upgrade, window sizing, keyboard focus | Latest build starts and existing data remains usable |
| QA-12 | Director, story memory, generation, voice, synchronization, episode assembly | NOT_IMPLEMENTED until introduced by the roadmap |

## Release candidate coverage

| ID | Status at product revision `7f9e2c5` |
| --- | --- |
| QA-01 | PASS — native startup, recovery, retry, timeout, restart and navigation. |
| QA-02 | PASS — native hierarchy reopening, character creation and reference persistence. Backend regression covers scoped CRUD. |
| QA-03 | PASS — native PNG and WAV import, cancellation and invalid image recovery, persisted media. |
| QA-04 | MANUAL_VERIFICATION_REQUIRED — native storyboard and scene navigation, camera and transition exports passed. Final legacy frame Animate smoke remains. |
| QA-05 | PASS — native layer creation and transforms, ordering, visibility and composition. Backend covers CRUD and scoped deletion. |
| QA-06 | PASS — native visible-layer playback, positions, scrubbing, looping, drag, occupied frame protection and persistence. |
| QA-07 | PASS — Preserve, Update, Replace, cancellation and history. Atomic implementation retested with saved identities and unrelated fields preserved. |
| QA-08 | BLOCKED for the live provider. Deterministic and protocol fixture coverage passed. |
| QA-09 | MANUAL_VERIFICATION_REQUIRED — prior native planner and full backend suite passed. Final installed smoke of shared range save and history remains. |
| QA-10 | PASS — prior native MP4 export, playback, camera, dissolve, soundtrack, stacking, and real decoding. Final backend suite includes export regression. |
| QA-11 | PASS for upgraded candidate, sizing and keyboard navigation. Exact clean-profile installation remains unverified. |
| QA-12 | NOT_IMPLEMENTED in this milestone. |

### Wider release-candidate follow-up (December 22)

- QA-04 legacy frame edit and QA-06 visual-layer property edits: both metadata serialization bugs reproduced and fixed. Four desktop API contract tests and real FastAPI request/readback checks passed, but native installed editor interaction remains pending.
- QA-09 deterministic plan read-only preview, no-consent and stale conflict rejection, atomic apply and undo/redo revalidated on disposable data. The native installed application still requires final interaction coverage.
- QA-11 prior head `4d494318`: Windows x64 setup build and silent clean install passed on a fresh GitHub runner. Repeat for the current source, and verify installed native startup/editor/upgrade separately.

### December 22 — Browser workflow and repeatable upgrade fixture

- QA-04 / QA-06 / QA-09: PASS in a real Chromium instance using the production Vite UI and FastAPI. Both saved editors, preview/edit/approval, conflict cancellation, apply, history, reload and visual review at default and near-minimum desktop dimensions passed. Windows installed interaction remains MANUAL_VERIFICATION_REQUIRED.
- QA-11: exact product source `41b72fe` clean installer passed on Windows; reproducible cross-version fixture verified the 18 API reads, 16 tables and three stored media files locally. Hosted baseline-to-candidate installer replacement pending.
- QA-10: all 112 backend tests passed independently with FFmpeg; regular CI previously skipped three render tests because FFmpeg was absent. CI now requires FFmpeg/FFprobe.

### December 22 — Hosted upgrade verified

- QA-10: PASS, all 112 backend tests with FFmpeg/FFprobe present (no skips).
- QA-11: PASS, fresh installer and v0.19 upgrade on hosted Windows for `4e87d2a`, preserving 18 readbacks/16 table digests/three media hashes and SQLite integrity. Native installed launch and editor interaction remain pending.

### December 22 — Final installed native and regression verification

- QA-04 / QA-06: PASS, exact current installed frame and layer edit/cancel, saved zero values and identity, unrelated keyframe preserved.
- QA-09: PASS, real Windows proposal generation, draft changes, preview play/pause, frame 10/42 accessibility scrub, read-only approval, overlap cancellation/replace, confirmed write, Undo/Redo and persistence. Physical mouse/arrow-key scrub is not independently verified on this installed build; browser interaction passed.
- QA-11: PASS, exact clean install, baseline replacement, 18/16/3 untouched readbacks/digests/hashes, installed launch, actual restart and 1044×788 → 918×682 native resize with screenshots visually reviewed.
- QA-08: Optional live endpoint still BLOCKED; deterministic planner and protocol/fallback fixtures passed.
- QA-10: PASS, 112 tests with full FFmpeg regression, zero skips.

Evidence: [regular CI 51131132093](https://github.com/ayushman774/vantora-studio/actions/runs/51131132093), [Windows CI 51131131897](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897), [native rendered evidence](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897/artifacts/17578247065), verification head `edf9491`, unchanged product revision `41b72fe`.
