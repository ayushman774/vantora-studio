# Known issues and verification gaps

- Live model quality and authenticated cloud integration are pending an authorized provider. The loopback fixture covers protocol and validation.
- The installer packages the desktop client. The FastAPI backend starts separately.
- Track current verified builds, upgrade and native UI coverage, and unresolved gates in [Development status](DEVELOPMENT_STATUS.md) and [QA bugs](qa/BUG_TRACKER.md).
- The legacy draggable layer inspector uses a fixed interaction scale and natural image size, while the planner preview uses a 16:9 contained image matching the render pipeline. The rendered previews are not equivalent at small image dimensions; unify coordinate/size mapping only with dedicated drag, playback, and export fidelity tests. No existing drag behavior was changed in this verification pass.
