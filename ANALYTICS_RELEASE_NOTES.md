# Aegis Enhanced v4 — Safety Analytics

- Added `GET /analytics` to aggregate recorded audit entries by outcome, severity, and policy ID.
- Added dashboard summary metrics, bar visualizations, and recent audit activity.
- Added malformed audit-row accounting and explicit analytics-source limitations.
- Extended Docker E2E checks to verify the analytics dashboard and endpoint.
- Added two unit tests for analytics aggregation and empty-log behavior.

Analytics are local audit-log summaries, not distributed, real-time production analytics.
