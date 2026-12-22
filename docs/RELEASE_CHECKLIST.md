# Release checklist

- [x] Verify full backend, frontend, native build, and CI on product candidate `7f9e2c5`. Final documentation-head CI remains required.
- [x] Compare prior API contracts and verify existing project and database compatibility.
- [ ] Complete final installed legacy frame Animate and planner apply/history smoke. Native screenshots, keyboard use, sizing, error recovery, persistence and other recorded workflows have passed.
- [x] Verify generated media technically and through playback using the recorded native exports and real FFmpeg regression evidence.
- [x] Verify the exact candidate NSIS upgrade and launch with existing data.
- [ ] Verify a clean installation of the exact package on an isolated Windows profile, or record explicit acceptance of the tested upgrade path.
- [ ] Resolve the live-provider release decision. Critical regressions found so far are fixed and retested. Remaining limitations are documented.
- [ ] Obtain explicit user approval, merge only after required checks pass, and record the merge commit and next baseline.
