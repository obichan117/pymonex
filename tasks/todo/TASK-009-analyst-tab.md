# TASK-009: アナリスト予想 Tab

**Status**: todo
**Priority**: medium

## Description
Implement analyst consensus tab. Simplest tab — single JSONP endpoint.

## Acceptance Criteria
- [ ] Fetch and parse cons_chart JSONP endpoint
- [ ] AnalystConsensus Pydantic model populated
- [ ] `scouter.analyst("7203")` → analyst consensus DataFrame
- [ ] `pymonex analyst 7203` — Rich table output
- [ ] Operating profit, recurring profit, target price consensus shown

## Notes
- Single JSONP call, 3 chart data streams in one response
- Cleanest endpoint to implement
