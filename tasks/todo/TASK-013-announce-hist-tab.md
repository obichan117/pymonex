# TASK-013: 業績予想修正 Tab

**Status**: todo
**Priority**: low

## Description
Implement earnings revision history tab. Uses real-time endpoint.

## Acceptance Criteria
- [ ] Fetch and parse graph_rt/act_est_hist_n JSONP endpoint
- [ ] Earnings revision history models
- [ ] `scouter.revisions("7203")` → revision history DataFrame
- [ ] Table data from same JSON response

## Notes
- Only tab using graph_rt/ (real-time) base URL
- Single JSON contains all 4 metrics + table data
