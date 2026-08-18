## 2025-08-18 - Lazy module imports for voice assistant startup performance
**Learning:** Top-level imports of heavy third-party packages (like `wikipedia`, `requests`, `wolframalpha`, `ecapture`) and unused standard modules add significant startup latency during CLI invocation.
**Action:** Move feature-specific heavy imports lazily into their respective command branches and remove unused top-level modules.
