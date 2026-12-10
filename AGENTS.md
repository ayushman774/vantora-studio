# Vantora Studio development guidance

Read [Master roadmap](docs/MASTER_ROADMAP.md) and [Development status](docs/DEVELOPMENT_STATUS.md) before editing. Inspect Git state and resume the first unfinished task. Preserve uncommitted changes. Work one task at a time and record evidence before moving on.

- Preserve existing APIs, status codes, data mappings, project isolation, SQLite data, assets, and animation and export workflows. Prefer additive changes and verify migrations using disposable data. Keep provider calls optional and never expose secrets or transmit private assets without authorization.
- Establish the baseline, review the full diff, run focused and regression checks, and update the roadmap status, QA matrix, and test results. Commit verified work on the milestone branch and keep a draft PR. Obtain explicit user approval before merging a milestone.
- For user-facing changes, use the actual Windows Tauri app with a real FastAPI backend and an isolated database. Exercise controls and realistic success, validation, cancellation, conflict, and recovery paths. Inspect rendered screenshots at supported sizes, visible keyboard focus, app and backend logs, saved state, and restart behavior where applicable.
- Use real media and decode it where applicable. Record visual playback independently of technical decoding. Distinguish built-in, fixture-backed, and real model results. Obtain authorization for paid services and large downloads.
- Track performance observations with measurements, and record gaps as blocked or untested. Code and CI alone do not qualify as native verification.

See [Testing strategy](docs/TESTING_STRATEGY.md), [QA matrix](docs/qa/TEST_MATRIX.md), and [Release checklist](docs/RELEASE_CHECKLIST.md).
