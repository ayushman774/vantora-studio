# Test results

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
