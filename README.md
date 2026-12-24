# Vantora Studio
Private, local-first creative production studio.

## Run the Windows desktop app

The Windows installer installs the desktop client. Start the local FastAPI backend separately before opening Vantora Studio.

From the repository root, prepare the backend with Python 3.11 or newer:

```powershell
cd apps/backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

From `apps/backend`, apply pending migrations after setup or an update, then start the backend:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Leave that terminal running while you use Vantora Studio. The desktop app shows **Local backend ready** once it connects. The default data folder is `%USERPROFILE%\.vantora-studio`. If you already use a custom `STUDIO_DATA_ROOT`, keep the same setting for migrations and startup. MP4 export requires FFmpeg on the backend's PATH.

## Development checks

From `apps/backend`, run `.\.venv\Scripts\python.exe -m pytest -q`. From `apps/desktop`, run `npm.cmd ci` and `npm.cmd run build`.

## Animation planning providers

The built-in deterministic planner is the default and runs without network access. It supports fades, holds, and relative moves with durations in frames or seconds. For example, use `move right by 120 pixels for 12 frames, then hold for 0.5 seconds`. The planner rounds each seconds-based duration to the nearest frame at 24 fps, rounding ties up.

For model-backed planning, configure these values in the backend environment or `apps/backend/.env` and restart the backend:

```dotenv
STUDIO_ANIMATION_PROVIDER=chat-completions
STUDIO_ANIMATION_PROVIDER_URL=http://127.0.0.1:11434/v1/chat/completions
STUDIO_ANIMATION_PROVIDER_MODEL=your-installed-model
```

Use the full URL of a Chat Completions-compatible endpoint that supports JSON object responses. Cloud endpoints require HTTPS. Set `STUDIO_ANIMATION_PROVIDER_API_KEY` in the backend environment if the endpoint requires bearer authentication. The selected endpoint receives the instruction, frame duration, and sampled layer transform. The request omits project and layer identifiers, artwork, and asset paths.

`STUDIO_ANIMATION_PROVIDER_TIMEOUT` defaults to 15 seconds. Set `STUDIO_ANIMATION_PROVIDER_FALLBACK=true` to try the built-in rules when the configured model fails or returns an invalid proposal. Model proposals and fallback proposals show their source in the desktop review. All proposals still require review and explicit application.
