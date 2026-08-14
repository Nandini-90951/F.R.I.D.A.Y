# Bolt's Performance Journal

## 2026-08-13 - Eliminate Unused & Heavy Imports to Minimize Startup Latency
**Learning:** In command-line and personal assistant tools, startup latency is critical. Importing heavy, unused modules (like `openai` which takes ~1.2s to load) and other unused modules (`sys`, `os`, `time`, `subprocess`, `json`) severely impacts startup speed. Furthermore, third-party libraries like `wikipedia` (~0.13s), `ecapture` (~0.13s), and `requests` (~0.18s) are only used in specific branches of execution and do not need to be imported at module load time.
**Action:** Always identify unused imports and remove them completely. For third-party modules that are only needed in specific condition branches, lazily import them within those condition blocks to achieve near-instantaneous startup.

## 2026-08-13 - Platform-Aware pyttsx3 Initialization
**Learning:** Hardcoding Windows-specific text-to-speech engine drivers (like `'sapi5'`) in `pyttsx3.init` causes immediate import/initialization crashes on Linux and macOS, or in headless CI testing environments where audio drivers are absent.
**Action:** Implement platform-aware fallback initialization (`pyttsx3.init('sapi5')` falling back to `pyttsx3.init()` and eventually a text fallback if no voice driver is available) to ensure portability, testability, and robustness without sacrificing native speech capabilities.
