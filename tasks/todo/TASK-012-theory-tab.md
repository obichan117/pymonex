# TASK-012: 理論株価 Tab

**Status**: todo
**Priority**: low

## Description
Implement theory stock price tab. Most complex — 6 JSONP endpoints + massive inline JSON.

## Acceptance Criteria
- [ ] Fetch and parse all 6 theory JSONP endpoints
- [ ] Parse embedded inline JSON for StockChartTpClass data
- [ ] Theory stock price models
- [ ] `scouter.theory("7203")` → theory stock price DataFrame
- [ ] `pymonex theory 7203` — Rich table output

## Notes
- 7 API endpoints total (most of any tab)
- Embedded data includes PER/PBR statistics, EPS, stdev bands
- Response has `flag` property controlling graph vs error display
