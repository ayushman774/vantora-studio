# Architecture

The Windows desktop is a Tauri shell hosting React and Vite. It connects to the separate local FastAPI process on loopback port 8000. SQLAlchemy and Alembic manage SQLite under the configured data root. Imported assets and exports also live in the local data root.

Storyboard planning reads a selected layer's saved state and returns a proposal. Frontend review and playback use local draft state and the desktop interpolation helper. A separate apply endpoint checks ownership and expected keyframes under a SQLite write reservation. The selected range is committed atomically. Undo and redo use the same range operation.

The renderer composites registered visual assets and interpolated keyframes and runs FFmpeg for MP4 export. See [API compatibility](API_COMPATIBILITY.md) and [Provider architecture](AI_PROVIDER_ARCHITECTURE.md).
