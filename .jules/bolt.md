# Bolt's Journal

## 2026-08-10 - [Heavy Unused and Audio Imports at Module Level]
**Learning:** In Python CLI scripts, importing heavy third-party packages or system-dependent audio packages (like pyttsx3, speech_recognition) at the module level severely hurts startup performance (causing latency) and causes immediate crashes (ModuleNotFoundError) in headless or minimal execution environments where these packages or their underlying hardware/drivers are not present.
**Action:** Always lazy-load heavy or optional imports within their respective functions or command-conditional branches, and provide robust automatic text-mode fallbacks to ensure instantaneous and reliable startup.
