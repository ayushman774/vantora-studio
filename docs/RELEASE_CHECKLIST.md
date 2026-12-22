# Release checklist

- [ ] Rebuild and verify the latest source candidate in Windows. The prior `7f9e2c5` native build and CI were green; the legacy frame edit source fix has passed 112 backend tests, two desktop contract tests, and the Linux TypeScript/Vite build. The updated native package and final CI are required.
- [x] Compare prior API contracts and verify existing project and database compatibility.
- [ ] Complete final installed legacy frame Animate and planner apply/history smoke. Native screenshots, keyboard use, sizing, error recovery, persistence and other recorded workflows have passed.
- [x] Verify generated media technically and through playback using the recorded native exports and real FFmpeg regression evidence.
- [ ] Verify the updated candidate NSIS upgrade and launch with existing data. Prior `7f9e2c5` upgrade passed; the changed source requires its own package.
- [ ] Verify a clean installation of the exact package on an isolated Windows profile, or record explicit acceptance of the tested upgrade path.
- [ ] Resolve the live-provider release decision. Critical regressions found so far are fixed and retested. Remaining limitations are documented.
- [ ] Obtain explicit user approval, merge only after required checks pass, and record the merge commit and next baseline.
