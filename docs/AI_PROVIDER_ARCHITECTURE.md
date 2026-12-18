# AI provider architecture

The built-in deterministic planner runs offline and is the default. Backend configuration can select a compatible Chat Completions endpoint on loopback HTTP or HTTPS. Requests send the user instruction, storyboard duration, and sampled transform. Project and layer identifiers, artwork, and asset paths are omitted. Credentials stay in the backend.

The adapter enforces timeout and response limits, blocks redirects, and validates every proposed keyframe against the server-owned context. Fallback to deterministic planning is opt-in. The desktop labels the source. All proposals require user review and explicit application.

Tests distinguish deterministic output, loopback protocol fixtures, and live model output. A live provider requires an authorized endpoint and any required credentials. See the [README](../README.md) for configuration.
