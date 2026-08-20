# Bolt's Journal

## 2025-08-20 - HTTP Connection Pooling with requests.Session
**Learning:** Replacing standalone `requests.get()` calls with a persistent `requests.Session()` object enables HTTP keep-alive and connection pooling. This avoids repeated TCP handshakes and TLS negotiation overhead on repeated API requests, saving ~100-300ms per network call.
**Action:** Use a module-level or cached `requests.Session()` whenever performing multiple HTTP requests to the same external service/host.
