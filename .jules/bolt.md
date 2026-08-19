## 2025-08-19 - Initial Journal Entry
**Learning:** Startup latency in CLI tools is often degraded by unused top-level imports and eagerly imported third-party libraries that are only needed in specific execution branches.
**Action:** Use lazy imports for branch-specific dependencies and prune unused imports.
