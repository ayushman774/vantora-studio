# AI provider architecture

The built-in deterministic planner runs offline and is the default. Backend configuration can select a compatible Chat Completions endpoint on loopback HTTP or HTTPS. Requests send the user instruction, storyboard duration, and sampled transform. Project and layer identifiers, artwork, and asset paths are omitted. Credentials stay in the backend.

The adapter enforces timeout and response limits, blocks redirects, and validates every proposed keyframe against the server-owned context. Fallback to deterministic planning is opt-in. The desktop labels the source. All proposals require user review and explicit application.

Tests distinguish deterministic output, loopback protocol fixtures, and live model output. A live provider requires an authorized endpoint and any required credentials. See the [README](../README.md) for configuration.

## v0.20 live-provider verification

Set the following backend environment variables before starting FastAPI. Use an authorized endpoint compatible with Chat Completions, preferably a preinstalled local model or an approved remote service. Supply the real model identifier and, if required, a key through the backend environment.

```dotenv
STUDIO_ANIMATION_PROVIDER=chat-completions
STUDIO_ANIMATION_PROVIDER_URL=http://127.0.0.1:11434/v1/chat/completions
STUDIO_ANIMATION_PROVIDER_MODEL=<authorized-model-id>
STUDIO_ANIMATION_PROVIDER_API_KEY=<only-if-required>
STUDIO_ANIMATION_PROVIDER_TIMEOUT=15
STUDIO_ANIMATION_PROVIDER_FALLBACK=false
```

The URL example is illustrative. Remote endpoints must use HTTPS. The timeout may be set to any positive value up to 60 seconds. The model must support a JSON-object result containing all required keyframe fields. With fallback disabled, a model failure cannot be confused with deterministic success. Verify a disposable instruction, check that the response identifies source `model`, confirm frame bounds and transform values, and verify that generation leaves saved data unchanged before approved apply.

The audited Windows environment had no provider variables, local model executable, or authorized endpoint configured. Live verification remains BLOCKED. The proposed release decision is to keep the deterministic planner as the default and explicitly defer live-model validation until an authorized provider is available. Owner approval is pending.
