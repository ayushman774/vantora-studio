# Architecture

The Windows desktop is a Tauri shell hosting React and Vite. It connects to the separate local FastAPI process on loopback port 8000. SQLAlchemy and Alembic manage SQLite under the configured data root. Imported assets and exports also live in the local data root.

Storyboard planning reads a selected layer's saved state and returns a proposal. Frontend review and playback use local draft state and the desktop interpolation helper. A separate apply endpoint checks ownership and expected keyframes under a SQLite write reservation. The selected range is committed atomically. Undo and redo use the same range operation.

The renderer composites registered visual assets and interpolated keyframes and runs FFmpeg for MP4 export. See [API compatibility](API_COMPATIBILITY.md) and [Provider architecture](AI_PROVIDER_ARCHITECTURE.md).

## Director Agent boundaries

The v0.21 Director turns a story or scene brief into an ordered shot proposal for an existing project, season, and episode. The user chooses whether to propose a new scene or append shots to an existing scene. The proposal can recommend framing, camera movement, duration in frames, character placement and action, and dialogue and emotion. It carries planning information for review. Animation keyframes, generated media, and final editing remain the responsibility of the existing workflows.

FastAPI resolves the project hierarchy and reads the relevant production context. A Director service calls the configured provider through an adapter and validates its result against a structured scene and shot schema. The provider receives the instructions and relevant context selected by the backend. Project ownership, database IDs, persistence choices, and production approval stay with the application. The desktop presents a draft with its source and validates edits again on the server before save. Generating, editing, or rejecting a proposal leaves production records unchanged.

Applying a reviewed plan is a separate, explicitly approved operation. The backend rechecks scope and destination under the SQLite write transaction, allocates scene or shot numbers within the selected parent, and commits all approved additions together. A stale destination snapshot or numbering conflict returns a conflict so the user can refresh and review. Repeating the same approved request must not create duplicates. Existing scenes, shots, storyboard frames, and their media or animation remain intact. The integration should reuse the existing scene and shot validation and persistence behavior and keep their API routes and response fields stable.

Director contracts keep provider output in the scene and shot content model. The application adds scope, destination, source, and a destination revision. The reviewed apply request carries the edited content, the destination revision, an explicit approval boolean, and a retry key. Proposals support up to 50 ordered shots. The Director defaults to local deterministic drafts. For an authorized Chat Completions model, set `STUDIO_DIRECTOR_PROVIDER=chat-completions`, `STUDIO_DIRECTOR_PROVIDER_URL` to the full HTTPS or loopback HTTP endpoint, `STUDIO_DIRECTOR_PROVIDER_MODEL` to the exact model identifier, and `STUDIO_DIRECTOR_PROVIDER_API_KEY` if the endpoint requires a bearer token. The model receives the brief and destination mode. It must support JSON-object responses. The timeout defaults to 15 seconds, redirects are disabled, and fallback to a local draft requires `STUDIO_DIRECTOR_PROVIDER_FALLBACK=true`. Live-model verification is deferred.

Each proposed shot can carry editable framing and camera movement. The local planner uses recognizable direction such as close-up, tracking shot, and slow push-in. Without a recognized cue, it uses a wide establishing shot for a new scene or a medium shot when appending, with a locked-off camera. The model adapter requires both recommendations for each generated shot. This direction stays in the proposal for review.

Director timing uses the existing 24 fps timebase. Local drafts recognize timing instructions such as `Shot duration: 48 frames` and `Hold for 1.5 seconds`. Explicit timing takes precedence over pacing cues. The local planner recommends 24 frames for a quick cut, 120 for a lingering shot, and 72 when it finds no timing or pacing cue. Proposals remain editable within the existing shot frame limits.

Service-level coverage will verify project isolation, read-only generation, revision checks, and atomic application before the workspace is exposed.
