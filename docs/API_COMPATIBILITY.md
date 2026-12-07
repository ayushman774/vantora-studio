# API compatibility

Keep existing routes, schemas, status codes, and field meanings stable. Compare generated FastAPI OpenAPI paths and components against the previous release and use regression tests for runtime behavior and persistence.

The v0.20 planner extends the existing storyboard layer scope with POST routes ending in `/animation-plans` and `/animation-plans/apply`. Generation reads the scoped layer and returns a proposal. Apply checks the frame range, approval, expected saved keyframes, and replacement consent. A stale snapshot returns HTTP 409.

The prior v0.20 audit found all 33 v0.19 paths and 38 schemas identical against `d90a3ed`. Recheck when endpoint code changes. No v0.20 database migration is introduced by the planner.
