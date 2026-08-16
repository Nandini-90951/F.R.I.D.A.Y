## 2025-08-16 - HTTP Connection Pooling with Requests Session

**Learning:** Re-using a cached `requests.Session()` instance for weather API calls eliminates the overhead of establishing a new TCP connection and performing SSL handshakes on each request.
**Action:** Always use connection pooling (e.g. `requests.Session()`) for repeated HTTP requests to external APIs.
