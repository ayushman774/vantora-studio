# Release checklist

## v0.21 Director Agent

- [x] Prior v0.20 OpenAPI compatibility: all 35 paths and 44 schemas unchanged; two paths and ten schemas added.
- [x] Disposable v0.20 backend upgrade: 18 old API reads, 15 legacy data tables and three asset/media hashes unchanged; migration 0018 receipt table empty and foreign keys valid.
- [ ] Final candidate hosted backend, desktop and browser CI.
- [ ] Final Windows x64 install and upgrade from the merged v0.20 baseline.
- [ ] Installed Director approval and storyboard direction at minimum viewport; remaining native cancellation and recovery verification.
- [ ] Live Director model verification remains deferred and requires an authorized endpoint/model/token if applicable.
- [ ] Obtain explicit release merge approval after required checks.

## v0.20 release record

- [x] Full FFmpeg regression (112 backend passes, zero skips), four desktop API contracts, production build and real Chromium workflow passed on [verification head edf9491](https://github.com/ayushman774/vantora-studio/actions/runs/51131132093).
- [x] Compare prior API contracts and verify existing project and database compatibility.
- [x] Installed legacy frame Animate, layer editor and planner preview/approval/apply/history smoke passed in [native Windows CI](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897).
- [x] Verify generated media technically and through playback using the recorded native exports and real FFmpeg regression evidence.
- [x] Current NSIS replacement from v0.19 passed on `edf9491`; 18 legacy API reads, 16 tables, three media hashes unchanged, integrity/FK valid.
- [x] Installed native launch, editor interaction, restart and responsive resize of migrated disposable data passed; [eight evidence screenshots](https://github.com/ayushman774/vantora-studio/actions/runs/51131131897/artifacts/17578247065) reviewed.
- [x] Fresh x64 installation passed on `edf9491`; final PR head must remain green before merging.
- [ ] Separate physical keyboard/mouse preview scrub confirmation if required; exact frame 10/42 passed via standard native accessibility action, browser scrub passed.
- [ ] Resolve optional live-provider release decision; deterministic default and provider protocol fixtures are verified; no authorized live endpoint was used.
- [ ] Obtain explicit user approval, merge only after required checks pass, and record the merge commit and next baseline.
