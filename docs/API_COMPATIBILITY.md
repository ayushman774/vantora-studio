# API compatibility

Keep existing routes, schemas, status codes, and field meanings stable. Compare generated FastAPI OpenAPI paths and components against the previous release and use regression tests for runtime behavior and persistence.

The v0.20 planner extends the existing storyboard layer scope with POST routes ending in `/animation-plans` and `/animation-plans/apply`. Generation reads the scoped layer and returns a proposal. Apply checks the frame range, approval, expected saved keyframes, and replacement consent. A stale snapshot returns HTTP 409.

The 2026-12-07 v0.20 audit compared `808a412` against `d90a3ed` and found all 33 v0.19 paths and 38 schemas identical. Recheck when endpoint code changes. No v0.20 database migration is introduced by the planner.

The Windows persistence check also compared 13 legacy reads against a copied, populated QA database. v0.19, v0.20 after `alembic upgrade head`, and a fresh v0.20 process returned identical project hierarchy, storyboard, layer, keyframe, and artwork results. The existing migration head was already current.
