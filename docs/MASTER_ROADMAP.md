# Vantora Studio master roadmap

Use [Development status](DEVELOPMENT_STATUS.md) to find the first unfinished task and its verification evidence.

## Phase Zero — Complete v0.20

Do not start v0.21 until the current milestone is properly completed.

### Task V020-01 — Repository Audit

- Inspect the current branch and working tree.
- Review PR #21.
- Identify all completed v0.20 work.
- Identify uncommitted changes.
- Review current CI status.
- Review existing automated tests.
- Identify remaining acceptance criteria.
- Record the baseline.

### Task V020-02 — Animation Planner Verification

Verify:

- Natural-language instruction parsing.
- Relative directional movement.
- Fade-in and fade-out.
- Hold actions.
- Frame-based timing.
- Seconds-based timing.
- Invalid instruction handling.
- Frame boundaries.
- Transform validation.
- Layer ownership.
- Project isolation.
- Deterministic planner behavior.
- Model provider response validation.
- Provider timeout handling.
- Explicit fallback behavior.

### Task V020-03 — Preview and Execution Verification

Verify:

- Editable animation proposals.
- Preview playback.
- Pause and replay.
- Timeline scrubbing.
- Live proposal editing.
- Preview without database mutation.
- Explicit approval.
- Conflict detection.
- Atomic execution.
- Concurrent application safety.
- Undo and Redo.
- Existing animation workflows.

### Task V020-04 — Full Regression Testing

Run the complete existing backend test suite.

Run frontend type checks and production builds.

Verify:

- Existing v0.19 API contracts.
- Existing project data.
- Existing keyframes.
- Motion presets.
- Timeline playback.
- Character positioning.
- Undo/Redo.
- Existing video rendering.
- Real MP4 export and playback.

Investigate failures instead of weakening tests.

### Task V020-05 — Windows Release Verification

Build the latest Windows desktop package where the environment supports it.

Verify the latest implementation, not an older installer.

Provide exact manual testing steps for any checks that cannot be executed automatically.

Do not merge until the required verification is complete and the user approves.

### Task V020-06 — Milestone Completion

- Update development documentation.
- Verify CI.
- Complete PR #21.
- Obtain required manual approval.
- Merge safely into main.
- Record the final merge commit.
- Establish the baseline for v0.21.

## Remaining development roadmap

The following roadmap is the intended implementation sequence.

Inspect dependencies before each milestone. If a different order is technically necessary, document the reason before changing the roadmap.

### v0.21 — Director Agent

Branch: feature/director-agent-v021

Build an AI Director Agent responsible for converting story and scene instructions into structured cinematic shot plans.

Tasks:

- V021-01: Director Agent architecture and responsibility boundaries.
- V021-02: Structured scene and shot planning schemas (complete).
- V021-03: Agent provider integration (complete, fixture-backed).
- V021-04: Camera framing and movement recommendations (complete).
- V021-05: Shot duration and pacing recommendations (complete).
- V021-06: Character placement and action instructions (complete).
- V021-07: Dialogue and emotional direction (complete).
- V021-08: Director workspace UI (complete).
- V021-09: Editable shot proposals and human approval (complete).
- V021-10: Integration with existing scene, shot, and storyboard APIs (complete; native panel verification tracked in V021-11).
- V021-11: Regression tests and release verification.

Acceptance criteria:

The user can describe a scene, generate a structured cinematic shot plan, review it, edit it, and explicitly apply it to an existing project.

The Director Agent must not silently overwrite existing scenes or shots.

### v0.22 — Story and Continuity Agent

Branch: feature/story-continuity-v022

Build persistent narrative memory.

Tasks:

- V022-01: Story bible data model.
- V022-02: Character relationships and narrative facts.
- V022-03: World-building rules.
- V022-04: Episode and scene summaries.
- V022-05: Timeline and event tracking.
- V022-06: Context retrieval for AI agents.
- V022-07: Contradiction detection.
- V022-08: Story continuity workspace.
- V022-09: Versioned memory updates and user approval.
- V022-10: Integration with the Director Agent.
- V022-11: Tests and verification.

Use structured persistent memory and retrieval where appropriate.

Do not introduce a vector database unless it provides a demonstrated benefit over simpler local storage.

### v0.23 — Character Memory Agent

Branch: feature/character-memory-v023

Build persistent character identity and appearance consistency.

Tasks:

- V023-01: Character identity profiles.
- V023-02: Reference image management extensions.
- V023-03: Physical appearance attributes.
- V023-04: Personality and behavioral attributes.
- V023-05: Outfit and appearance variations.
- V023-06: Character expressions and poses.
- V023-07: Character state across scenes and shots.
- V023-08: Identity consistency validation.
- V023-09: Character Memory Agent.
- V023-10: Character memory workspace.
- V023-11: Director and story integration.
- V023-12: Tests and verification.

Preserve existing character records and reference images.

Do not treat storing character attributes as proof that generated images are visually consistent. Actual visual consistency must be evaluated when image generation is integrated.

### v0.24 — Background Continuity Agent

Branch: feature/background-continuity-v024

Build environment and location consistency.

Tasks:

- V024-01: Location and environment library.
- V024-02: Environment reference images.
- V024-03: Lighting and time-of-day state.
- V024-04: Weather and atmosphere.
- V024-05: Object placement and scene geography.
- V024-06: Camera-relative environment descriptions.
- V024-07: Environment state across shots.
- V024-08: Background Continuity Agent.
- V024-09: Environment workspace.
- V024-10: Integration with Director and Story Agents.
- V024-11: Tests and verification.

### v0.25 — AI Image Generation

Branch: feature/ai-image-generation-v025

Build a provider-independent image generation pipeline.

Tasks:

- V025-01: Image generation provider contracts.
- V025-02: Model capability discovery.
- V025-03: Prompt composition service.
- V025-04: Character and environment reference integration.
- V025-05: Visual style configuration.
- V025-06: Generation job queue.
- V025-07: Progress, cancellation, and error recovery.
- V025-08: Generated image storage and provenance.
- V025-09: Image generation workspace.
- V025-10: Image variants and regeneration.
- V025-11: Human approval workflow.
- V025-12: Asset Library and storyboard integration.
- V025-13: Integrate at least one genuinely functional provider when available.
- V025-14: Tests and verification.

Support optional local and remote providers.

Evaluate compatibility with available hardware before selecting models.

Mock providers may be used for automated tests but must never be presented as actual image generation.

### v0.26 — AI Video and Character Animation

Branch: feature/ai-video-animation-v026

Build the generative animation pipeline.

Tasks:

- V026-01: Video generation provider contracts.
- V026-02: Image-to-video generation.
- V026-03: Text-to-video support where available.
- V026-04: Character motion instructions.
- V026-05: Camera movement integration.
- V026-06: Shot duration and frame-rate management.
- V026-07: Character and background reference conditioning.
- V026-08: First-frame and last-frame continuity where supported.
- V026-09: Asynchronous generation jobs.
- V026-10: Video preview and playback.
- V026-11: Shot variants and regeneration.
- V026-12: Generated video asset management.
- V026-13: Integration with existing manual animation tools.
- V026-14: Integrate and verify a real video generation provider.
- V026-15: Tests and verification.

Do not replace the existing keyframe animation engine.

Manual animation and generated animation must coexist.

### v0.27 — Voice Agent

Branch: feature/voice-agent-v027

Build dialogue and character voice production.

Tasks:

- V027-01: Dialogue data model.
- V027-02: Voice provider abstraction.
- V027-03: Character voice profiles.
- V027-04: Voice identity consistency.
- V027-05: Emotion, pacing, and pronunciation controls.
- V027-06: Text-to-speech generation.
- V027-07: Dialogue audio preview.
- V027-08: Regeneration and approval.
- V027-09: Audio Asset Library integration.
- V027-10: Shot dialogue timing.
- V027-11: Voice Agent workspace.
- V027-12: Tests and verification.

Voice cloning must require appropriate authorization and consent.

### v0.28 — Lip Synchronization

Branch: feature/lip-sync-v028

Tasks:

- V028-01: Lip synchronization architecture.
- V028-02: Audio alignment.
- V028-03: Phoneme and viseme mapping where applicable.
- V028-04: Character mouth animation or video-based synchronization.
- V028-05: Dialogue timing integration.
- V028-06: Lip synchronization preview.
- V028-07: Manual correction controls.
- V028-08: Shot rendering integration.
- V028-09: Provider compatibility and fallback behavior.
- V028-10: Tests and verification.

### v0.29 — Sound Effects Agent

Branch: feature/sound-effects-agent-v029

Tasks:

- V029-01: Audio timeline foundation or extension.
- V029-02: Sound effect event model.
- V029-03: Shot action-to-sound mapping.
- V029-04: Sound effect library.
- V029-05: Optional sound generation provider.
- V029-06: Timing and synchronization.
- V029-07: Volume, fades, and mixing.
- V029-08: Sound Effects Agent.
- V029-09: Audio timeline editing.
- V029-10: Rendering and audio export integration.
- V029-11: Tests and verification.

### v0.30 — Music Agent

Branch: feature/music-agent-v030

Tasks:

- V030-01: Music asset and track management.
- V030-02: Scene mood analysis.
- V030-03: Music placement recommendations.
- V030-04: Optional music generation provider.
- V030-05: Track trimming and looping.
- V030-06: Volume automation.
- V030-07: Dialogue-aware audio ducking.
- V030-08: Crossfades and transitions.
- V030-09: Music Agent.
- V030-10: Multi-track audio mixing.
- V030-11: Audio/video synchronization.
- V030-12: Tests and verification.

Track asset provenance and licensing information where applicable.

### v0.31 — Shot Quality Assurance Agent

Branch: feature/shot-quality-agent-v031

Build automated production quality checks.

Tasks:

- V031-01: Quality assessment architecture.
- V031-02: Technical video validation.
- V031-03: Character identity consistency checks.
- V031-04: Background continuity checks.
- V031-05: Shot transition consistency.
- V031-06: Animation anomaly detection.
- V031-07: Dialogue and audio synchronization checks.
- V031-08: Missing asset detection.
- V031-09: Configurable quality criteria.
- V031-10: Structured quality reports.
- V031-11: Shot review workspace.
- V031-12: Regeneration recommendations.
- V031-13: Human approval integration.
- V031-14: Tests and verification.

Distinguish deterministic technical checks from subjective model-based assessments.

Do not present AI quality scores as guaranteed objective measurements.

### v0.32 — Multi-Agent Production Orchestration

Branch: feature/production-orchestration-v032

Build the Production Coordinator Agent.

Tasks:

- V032-01: Agent registry and capability contracts.
- V032-02: Persistent workflow state.
- V032-03: Dependency-aware task scheduling.
- V032-04: Structured inter-agent communication.
- V032-05: Shared project and production memory.
- V032-06: Human approval checkpoints.
- V032-07: Retry and recovery policies.
- V032-08: Idempotent job execution.
- V032-09: Cancellation and interruption.
- V032-10: Resource-aware scheduling.
- V032-11: Provider cost and usage tracking.
- V032-12: Agent execution logs.
- V032-13: Production workflow visualization.
- V032-14: Resume interrupted workflows.
- V032-15: End-to-end agent collaboration.
- V032-16: Tests and verification.

Agents must have clearly defined responsibilities.

Do not create uncontrolled autonomous agent loops.

Prevent agents from executing arbitrary system commands, accessing unrelated files, or modifying approved production work without authorization.

### v0.33 — Automated Episode Assembly

Branch: feature/episode-assembly-v033

Tasks:

- V033-01: Episode production timeline.
- V033-02: Approved shot sequencing.
- V033-03: Scene transitions.
- V033-04: Audio and dialogue synchronization.
- V033-05: Background music and sound effects.
- V033-06: Episode preview.
- V033-07: Shot replacement and regeneration.
- V033-08: Non-destructive episode editing.
- V033-09: Episode version management.
- V033-10: Opening and ending sequences.
- V033-11: Credits and subtitles.
- V033-12: Complete episode rendering.
- V033-13: Tests and verification.

The user must be able to reopen an episode and edit individual shots without rebuilding the entire project.

### v0.34 — Advanced Rendering and Export

Branch: feature/advanced-rendering-v034

Tasks:

- V034-01: Rendering job management.
- V034-02: Export progress reporting.
- V034-03: Cancellation and recovery.
- V034-04: Configurable resolution and frame rate.
- V034-05: Video codec configuration.
- V034-06: Audio mixing and muxing.
- V034-07: Subtitle export.
- V034-08: Preview-quality rendering.
- V034-09: Final-quality rendering.
- V034-10: Render caching.
- V034-11: Batch export.
- V034-12: Output validation.
- V034-13: Tests and verification.

Preserve all existing MP4 export functionality.

### v0.35 — Performance, Reliability, and Security

Branch: feature/production-hardening-v035

Tasks:

- V035-01: Application profiling.
- V035-02: Frontend rendering optimization.
- V035-03: Backend performance optimization.
- V035-04: Database query optimization.
- V035-05: Asset caching.
- V035-06: Memory usage optimization.
- V035-07: Background job resource management.
- V035-08: Large project testing.
- V035-09: Crash recovery.
- V035-10: Backup and restore.
- V035-11: Database integrity checks.
- V035-12: Credential storage hardening.
- V035-13: Dependency and vulnerability review.
- V035-14: Local API security review.
- V035-15: AI provider and agent security review.
- V035-16: Accessibility review.
- V035-17: Comprehensive regression testing.

Measure performance before and after optimization.

Do not claim improvements without supporting measurements.

### v0.36 — Production Packaging and Distribution

Branch: feature/production-packaging-v036

Tasks:

- V036-01: Windows installer improvements.
- V036-02: Backend packaging.
- V036-03: Managed backend startup and shutdown.
- V036-04: Dependency detection.
- V036-05: FFmpeg configuration.
- V036-06: First-launch setup.
- V036-07: Storage location configuration.
- V036-08: AI provider configuration wizard.
- V036-09: Application diagnostics.
- V036-10: Safe application updates.
- V036-11: Database migration during upgrades.
- V036-12: User documentation.
- V036-13: Clean installation testing.
- V036-14: Existing installation upgrade testing.
- V036-15: Release artifact verification.

### v1.0 — Complete Integrated Production Studio

Branch: release/v1.0

Final acceptance requirements:

- Create a new anime project.
- Define characters and visual styles.
- Establish story and world-building information.
- Generate structured scene and shot plans.
- Generate or import character and background artwork.
- Maintain character and environment consistency.
- Generate or manually create animations.
- Generate dialogue audio.
- Synchronize character dialogue.
- Add music and sound effects.
- Perform quality checks.
- Review and approve individual shots.
- Assemble approved shots into an episode.
- Render a complete playable episode.
- Reopen and edit the project.
- Preserve all project data across restarts.
- Recover safely from interrupted jobs.
- Install and upgrade the application successfully.
- Pass the complete regression test suite.

A v1.0 release must not be declared complete if essential generation capabilities remain mocked, unavailable, or unverified.
