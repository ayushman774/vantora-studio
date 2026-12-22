# Release checklist

- [ ] Verify final PR CI including the full FFmpeg regression, Chromium workflow smoke and Windows packaging. Product revision `41b72fe` passed the existing CI and Windows x64 clean installer, all 112 backend tests independently, four desktop contracts and production Vite smoke.
- [x] Compare prior API contracts and verify existing project and database compatibility.
- [ ] Complete final installed legacy frame Animate, layer editor and planner apply/history smoke. These passed real Chromium/production Vite interaction and API readbacks; the earlier native revision also passed other recorded workflows.
- [x] Verify generated media technically and through playback using the recorded native exports and real FFmpeg regression evidence.
- [x] Candidate NSIS replacement from v0.19 passed in hosted Windows CI on `4e87d2a`. Fixture data and media remained unchanged.
- [ ] Verify actual installed native launch and editor interaction with the disposable migrated data.
- [x] Clean installation of product source `41b72fe` on a fresh hosted Windows runner passed; final CI must remain green.
- [ ] Resolve the live-provider release decision. Critical regressions found so far are fixed and retested. Remaining limitations are documented.
- [ ] Obtain explicit user approval, merge only after required checks pass, and record the merge commit and next baseline.
