# TASK-004: JSONP Endpoint Fetching & Parsing

**Status**: todo
**Priority**: high

## Description
Verify all 30+ JSONP endpoints work with httpx + Referer header. Map response structures to understand what data each endpoint returns. Save sample responses as test fixtures.

## Acceptance Criteria
- [ ] All graph/ endpoints return valid JSONP with proper Referer header
- [ ] graph_rt/ endpoint (act_est_hist_n) works
- [ ] JSONP wrapper stripped correctly for all callback patterns
- [ ] Sample responses saved to tests/fixtures/ for each endpoint
- [ ] Response structure documented (top-level keys, nested structure)
- [ ] Handle error responses gracefully (empty data, flag checks)

## Notes
- Endpoints use JSONP with hardcoded callback names (e.g., `stock_price7203`)
- CloudFront on img-sec.ifis.co.jp — needs Referer: https://monex.ifis.co.jp/
- Some endpoints may require cookies too — need to test
- Response structures vary per endpoint (graph, table, flag keys)
