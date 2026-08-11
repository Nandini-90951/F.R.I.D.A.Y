# Bolt's Journal - Critical Learnings Only

This journal tracks critical performance lessons discovered during optimizations.

## 2025-02-18 - Heavy Import Overhead and Host-Specific Initialization Failures in Python CLI Assistant
**Learning:** Eagerly importing third-party libraries (such as `speech_recognition`, `pyttsx3`, `wikipedia`, `webbrowser`, `requests`, `wolframalpha`, and `ecapture`) at module import time incurs a severe startup latency penalty and causes immediate `ModuleNotFoundError` crashes in minimal or headless execution environments where these packages are not installed. Furthermore, initializing host-specific platform features (like `sapi5` for Windows) eagerly leads to cross-platform initialization failures on Linux or macOS.
**Action:** Implement lazy, on-demand imports inside command condition blocks and lazy init functions. This allows the core script and test suites to load instantaneously and fallback gracefully to alternative operation modes (e.g., text fallback) without crashing the runtime.
