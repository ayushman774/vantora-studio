# Vantora Studio
Private, local-first creative production studio.

## Backend development

```powershell
cd apps/backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -q
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Health: http://127.0.0.1:8000/api/v1/system/health

## Animation planning providers

The built-in deterministic planner is the default. It supports fades and holds with durations in frames and runs without network access.

For model-backed planning, configure these values in the backend environment or `apps/backend/.env` and restart the backend:

```dotenv
STUDIO_ANIMATION_PROVIDER=chat-completions
STUDIO_ANIMATION_PROVIDER_URL=http://127.0.0.1:11434/v1/chat/completions
STUDIO_ANIMATION_PROVIDER_MODEL=your-installed-model
```

Use the full URL of a Chat Completions-compatible endpoint that supports JSON object responses. Cloud endpoints require HTTPS. Set `STUDIO_ANIMATION_PROVIDER_API_KEY` in the backend environment if the endpoint requires bearer authentication. The selected endpoint receives the instruction, frame duration, and sampled layer transform. The request omits project and layer identifiers, artwork, and asset paths.

`STUDIO_ANIMATION_PROVIDER_TIMEOUT` defaults to 15 seconds. Set `STUDIO_ANIMATION_PROVIDER_FALLBACK=true` to try the built-in rules when the configured model fails or returns an invalid proposal. Model proposals and fallback proposals show their source in the desktop review. All proposals still require review and explicit application.

Milestone 0 foundation only. Database migrations and Tauri lifecycle integration are next; no domain tables have been created.
