# TASK-008: 配当・株主還元 Tab

**Status**: todo
**Priority**: medium

## Description
Implement dividend/shareholder return tab. Uses 4 JSONP endpoints.

## Acceptance Criteria
- [ ] Fetch and parse zaimu_dps, zaimu_dps_table, stock_chart_dpsr, stock_chart_dpr
- [ ] DividendRow Pydantic models populated
- [ ] `scouter.dividends("7203")` → dividend history DataFrame
- [ ] `pymonex dividends 7203` — Rich table output
- [ ] Shareholder return data included

## Notes
- DPS tab uses direct URL-to-class pattern for some endpoints
- Separate JSON for chart vs table data
